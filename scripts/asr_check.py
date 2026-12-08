"""Transcribe a rendered file with faster-whisper and diff it against the script.

Run with the ASR env (scripts/run.sh asr_check ...). Prints a word-level similarity
score and every span where the transcript differs from the script, so numbers and
terms can be checked by ear at those spots. Whisper is weak on Vietnamese
loanwords and phonetic acronyms; a mismatch there means "listen to it", not
"it is wrong".

The language comes from the script ("language:" lines, same parser as the renderers) or
--language. Japanese and Chinese are compared character by character. Lines in a language
other than the script's main one are silenced in the main pass and transcribed one by one
in their own language, using the line times of <out>.timing.json.

  run.sh asr_check out/episode.wav --script script.md --labels NAM,NỮ
  run.sh asr_check out/episode.wav --script story.md --narrator GIỌNG --pron notes/pronunciation.md
  run.sh asr_check out/episode-en.wav --script episode-en.md --labels HOST,COHOST
  run.sh asr_check out/episode.wav --language en   # transcript only
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import vslib  # noqa: E402


# Whisper writes small numbers as digits ("một tuần" -> "1 tuần"); compare them as words
SMALL_NUMBERS = dict(enumerate("không một hai ba bốn năm sáu bảy tám chín mười".split()))


CHAR_LANGS = {"ja", "zh"}  # written without spaces: compare characters

# Whisper often writes Chinese in traditional characters (会 -> 會), which would count as
# misses against a simplified script; a simplified-Chinese prompt steers it to simplified
PROMPTS = {"zh": "以下是普通话的句子。"}


def words(s: str, lang: str = "vi") -> list[str]:
    s = vslib.nfc(s).lower()
    s = re.sub(r"\[[^\]]*\]", " ", s)
    s = re.sub(r"(?<=\d)[.,](?=\d)", "", s)         # 1.401 -> 1401 on both sides
    s = re.sub(r"[^\w\s]", " ", s)
    if lang in CHAR_LANGS:
        return [c for c in s if not c.isspace()]
    if lang != "vi":
        return s.split()
    return [SMALL_NUMBERS.get(int(w), w) if w.isdigit() and int(w) <= 10 else w for w in s.split()]


def diff(ref: list[str], hyp: list[str], lang: str, indent: str = "") -> float:
    sep = "" if lang in CHAR_LANGS else " "
    sm = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        ctx = sep.join(ref[max(0, i1 - 3):i1])
        print(f"{indent}  {op:7s} …{ctx} | script: {sep.join(ref[i1:i2]) or '-'}  ->  heard: {sep.join(hyp[j1:j2]) or '-'}")
    return sm.ratio()


def prefix_report(items: list[dict], segs: list[tuple[float, float, str]], timing: dict | None) -> None:
    """Was each split-off prefix heard? Whisper often drops bare interjections, so 'not heard' means: listen there."""
    if not any(it["kind"] == "line" and it["opener"] for it in items):
        return
    when = {ln["n"]: ln["start"] for ln in (timing or {}).get("lines", [])}
    print("\nline-opening prefixes:")
    for it in items:
        if it["kind"] != "line" or not it["opener"]:
            continue
        w = words(it["opener"])
        line_t = when.get(it["n"])
        near = [txt for a, b, txt in segs if line_t is None or (a - 1.0 <= line_t <= b + 0.5)]
        heard = any(f" {' '.join(w)} " in f" {' '.join(words(x))} " for x in near)  # whole words only
        at = f" at {line_t:.1f}s" if line_t is not None else ""
        print(f"  line {it['n']:3d} {it['opener']:<14s} {it['emotion'] or '-':<10s} {'heard' if heard else 'NOT heard, listen' + at}")


def pron_table(path: Path) -> list[tuple[str, str]]:
    """Rows '| ORIGINAL | spoken form |' of a markdown pronunciation table -> (spoken, original)."""
    rows = []
    for line in path.read_text().splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        if set(cells[0]) <= set("-: "):   # separator row: the row before it was a header
            if rows:
                rows.pop()
            continue
        if cells[0] and cells[1]:
            rows.append((cells[1], re.sub(r"\s*\(.*\)$", "", cells[0])))
    return sorted(rows, key=lambda r: -len(r[0]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("--script")
    ap.add_argument("--labels", default="", help="comma-separated speaker labels used in the script")
    ap.add_argument("--narrator")
    ap.add_argument("--language", help="main language (code or name); default: the script's, else vi")
    ap.add_argument("--pron", help="pronunciation table (markdown); phonetic spellings are mapped back before diffing")
    ap.add_argument("--model", default="small", help="faster-whisper model: small (fast) or medium (better)")
    ap.add_argument("--timing", help="<out>.timing.json from mix.py (default: next to the audio) to locate lines")
    args = ap.parse_args()

    items, lines = [], []
    if args.script:
        labels = [l for l in args.labels.split(",") if l] + ([args.narrator] if args.narrator else [])
        items = vslib.parse_script(Path(args.script).read_text(), labels, args.narrator, language=args.language)
        lines = [it for it in items if it["kind"] == "line"]
    if args.language:
        lang = vslib.norm_language(args.language)
    else:  # the language most lines are in
        langs = [ln["lang"] for ln in lines] or [vslib.DEFAULT_LANGUAGE]
        lang = max(set(langs), key=langs.count)
    tpath = Path(args.timing) if args.timing else Path(args.audio).with_suffix(".timing.json")
    timing = json.loads(tpath.read_text()) if tpath.exists() else None
    when = {ln["n"]: (ln["start"], ln["end"]) for ln in (timing or {}).get("lines", [])}
    other = [ln for ln in lines if ln["lang"] != lang]

    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", args.audio, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    span = lambda n: (int(max(0.0, when[n][0] - 0.15) * 16000), int((when[n][1] + 0.25) * 16000))  # noqa: E731
    main_audio = audio.copy()
    for ln in other:
        if ln["n"] in when:
            i, j = span(ln["n"]); main_audio[i:j] = 0
    segs, _ = model.transcribe(main_audio, language=lang, beam_size=5, initial_prompt=PROMPTS.get(lang))
    segs = [(s.start, s.end, s.text.strip()) for s in segs]
    for a, b, txt in segs:
        print(f"[{a:6.1f}-{b:6.1f}] {txt}")
    hyp_text = [txt for _, _, txt in segs]
    if not args.script:
        return

    ref_text = " ".join(it["display"] for it in lines if it["lang"] == lang)
    if args.pron:
        for spoken, orig in pron_table(Path(args.pron)):
            ref_text = re.sub(rf"(?<!\w){re.escape(spoken)}(?!\w)", orig, ref_text, flags=re.IGNORECASE)
    ref, hyp = words(ref_text, lang), words(" ".join(hyp_text), lang)
    unit = "characters" if lang in CHAR_LANGS else "words"
    ratio = difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False).ratio()
    print(f"\nword match ({lang}) {ratio * 100:.1f}%  (script {len(ref)} {unit}, transcript {len(hyp)} {unit})")
    diff(ref, hyp, lang)

    if other:
        print(f"\nlines in another language than {lang}, checked one by one:")
    for ln in other:
        if ln["n"] not in when:
            print(f"  line {ln['n']:3d} ({ln['lang']}): no timing JSON with its time, not checked")
            continue
        i, j = span(ln["n"])
        s2, _ = model.transcribe(audio[i:j], language=ln["lang"], beam_size=5, initial_prompt=PROMPTS.get(ln["lang"]))
        heard = " ".join(x.text.strip() for x in s2)
        r, h = words(ln["display"], ln["lang"]), words(heard, ln["lang"])
        ratio = difflib.SequenceMatcher(a=r, b=h, autojunk=False).ratio()
        print(f"  line {ln['n']:3d} ({ln['lang']}, {when[ln['n']][0]:.1f}s) match {ratio * 100:.1f}%  heard: {heard}")
        diff(r, h, ln["lang"], indent="  ")
    prefix_report(items, segs, timing)


if __name__ == "__main__":
    main()
