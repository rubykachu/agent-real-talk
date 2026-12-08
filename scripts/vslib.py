"""Shared helpers for the agent-real-talk scripts: tool paths, script parsing, engine routing,
clip cache, turn placement, loudness.

Kept dependency-light (stdlib + numpy) so every script can import it, whichever
virtualenv runs that script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
VOICES_DIR = SKILL_DIR / "assets" / "voices"
SR = 48000  # rate of every clip and intermediate file; engines with another native rate are resampled


def tools_dir() -> Path:
    """Directory holding VieNeu-TTS/, qwen-env/, demucs-env/ and asr-env/ (see setup.sh)."""
    return Path(os.environ.get("REAL_TALK_HOME", Path.home() / ".cache" / "agent-real-talk")).expanduser()


def tool_python(env: str) -> Path:
    """Python interpreter of one tool env: 'tts' (VieNeu), 'qwen', 'demucs' or 'asr'."""
    sub = {"tts": "VieNeu-TTS/.venv", "qwen": "qwen-env", "demucs": "demucs-env", "asr": "asr-env"}[env]
    return tools_dir() / sub / "bin" / "python"


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


# ---------------------------------------------------------------- languages and engines
#
# Vietnamese is rendered by VieNeu-TTS (render.py); every other language by Qwen3-TTS
# CustomVoice (render_qwen.py). Which languages Qwen accepts is checked against the loaded
# model at render time; this table only maps ISO codes to the names the model uses.

DEFAULT_LANGUAGE = "vi"
LANGUAGE_NAMES = {
    "vi": "vietnamese", "en": "english", "zh": "chinese", "ja": "japanese", "ko": "korean",
    "de": "german", "fr": "french", "ru": "russian", "pt": "portuguese", "es": "spanish", "it": "italian",
}
ENGINE_SCRIPTS = {"vieneu": ("tts", "render.py"), "qwen": ("qwen", "render_qwen.py")}
QWEN_MODEL = "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice"  # default model of render_qwen.py; setup.sh downloads it


def norm_language(s: str) -> str:
    """ISO code for a language given as a code or an English name ('ja', 'Japanese' -> 'ja').
    Anything else is returned lower-cased, for the engine to accept or reject."""
    s = s.strip().lower()
    return next((c for c, n in LANGUAGE_NAMES.items() if s in (c, n)), s)


def engine_of(lang: str) -> str:
    return "vieneu" if lang == "vi" else "qwen"


def route(lines: list[dict], here: str) -> None:
    """Hand the run to the renderer of the script's engine when this is not it.

    One script renders with one engine: Vietnamese and other languages go in separate scripts.
    """
    engines = {engine_of(ln["lang"]) for ln in lines}
    if len(engines) > 1:
        by = {e: sorted({ln["lang"] for ln in lines if engine_of(ln["lang"]) == e}) for e in engines}
        raise SystemExit(f"This script mixes Vietnamese (VieNeu) and other languages (Qwen): {by}. "
                         "Split it into one script per engine, render each, and mix the builds separately.")
    engine = engines.pop()
    if engine == here:
        return
    env, script = ENGINE_SCRIPTS[engine]
    py = tool_python(env)
    if not py.exists():
        raise SystemExit(f"{engine} env missing ({py}); run scripts/setup.sh")
    os.execv(str(py), [str(py), str(Path(__file__).resolve().parent / script), *sys.argv[1:]])


# ---------------------------------------------------------------- script format
#
#   # comment                      ignored
#   ## Section title               section marker, never read aloud; adds a longer pause
#   language: en                   language of the lines that follow (default vi); picks the engine
#   language LABEL: ja             language of that speaker's following lines
#   style LABEL: warm, unhurried   default delivery instruction for that speaker's following lines
#                                  (Qwen only; "style LABEL:" with nothing after it clears it)
#   LABEL: text                    one turn; LABEL must be a key of the voices map
#   LABEL: {tired, slow} text      delivery instruction for this line (Qwen only), added after the style
#   LABEL: [nhanh] text            quick reply (60-120 ms gap)
#   LABEL: [chồng] text            starts 100-300 ms before the previous turn ends
#   LABEL: [cười] text             soft laugh before the line (split off, played quieter)
#   LABEL: [buồn] text             emotion tag (see DELIVERY); never read aloud
#   [nghỉ 1.5] / [pause 1.5]       explicit pause in seconds
#   plain paragraph                only with --narrator LABEL: read by that voice
#
# Tags and the {instruction} may be combined in any order at the start of a line:
# "NỮ: [nhanh] [ngạc nhiên] Ơ, thật á?". [quick] and [overlap] are aliases of [nhanh] and [chồng].
# Inline VieNeu cues ([cười], [thở dài], [hắng giọng]) elsewhere in a line are
# passed to the model as they are. Prefix splitting and emotion rows apply to Vietnamese
# lines only; on other languages the model takes delivery from the text and the instruction.

GAP_HINTS = {"[nhanh]": "quick", "[chồng]": "overlap", "[quick]": "quick", "[overlap]": "overlap"}
HEADER = re.compile(r"^(language|style)(?:\s+([^\s:]{1,24}))?\s*:\s*(.*)$")
PAUSE = re.compile(r"\[(?:nghỉ|pause)\s+([0-9]+(?:[.,][0-9]+)?)\s*s?\]")
LISTENER_OVERLAY = re.compile(r"\[[^\]]+\s+chen:[^\]]*\]")
ACCESSORIES_MD = SKILL_DIR / "references" / "voice-accessories.vi.md"

# How each emotion row of references/voice-accessories.vi.md is rendered. The word lists live in
# that file; this table only says what the engine can do with them:
#   opener_db   level of a split-off prefix relative to its line (0 = not softened)
#   gap         pause after the prefix, seconds (min, max)
#   tempo/gain  post-processing of the whole line (1.0 / 0 dB = untouched)
DELIVERY = {
    "surprise":   dict(row="Ngạc nhiên", tag="ngạc nhiên", opener_db=-2, gap=(0.06, 0.12), tempo=1.0, gain_db=0),
    "agree":      dict(row="Đồng tình", tag="đồng tình", opener_db=-2, gap=(0.12, 0.22), tempo=1.0, gain_db=0),
    "polite":     dict(row="Đồng tình (Lịch sự)", tag="lịch sự", opener_db=-2, gap=(0.12, 0.22), tempo=1.0, gain_db=0),
    "hesitate":   dict(row="Do dự", tag="do dự", opener_db=-2, gap=(0.45, 0.70), tempo=1.0, gain_db=0),
    "transition": dict(row="Chuyển ý", tag="chuyển ý", opener_db=-2, gap=(0.08, 0.15), tempo=1.0, gain_db=0),
    "sad":        dict(row="Buồn", tag="buồn", opener_db=-2, gap=(0.30, 0.50), tempo=0.93, gain_db=-1.5),
    "annoyed":    dict(row="Bực bội", tag="bực", opener_db=-2, gap=(0.10, 0.18), tempo=1.0, gain_db=0),
    "alarm":      dict(row="Đau đớn", tag="hoảng", opener_db=0, gap=(0.04, 0.09), tempo=1.0, gain_db=0),
    "call":       dict(row="Gọi đáp", tag="gọi", opener_db=0, gap=(0.10, 0.18), tempo=1.0, gain_db=0),
}
TAG_TO_EMOTION = {f"[{d['tag']}]": k for k, d in DELIVERY.items()}
ELLIPSIS = ("...", "…")


def load_accessories(path: Path = ACCESSORIES_MD) -> list[tuple[str, str]]:
    """(prefix, emotion) pairs from the Emotion Lookup table, in table order."""
    pairs = []
    for line in path.read_text().splitlines():
        if not line.startswith("| **"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        label = cells[0].strip("* ")
        # longest row name first, so "Đồng tình (Lịch sự)" wins over plain "Đồng tình"
        emo = next((k for k, d in sorted(DELIVERY.items(), key=lambda kv: -len(kv[1]["row"]))
                    if label.startswith(d["row"])), None)
        if emo is None:
            raise SystemExit(f"{path.name}: row '{label}' has no entry in vslib.DELIVERY")
        words = re.sub(r"[()]", ",", cells[1].replace("Đáp:", ","))
        for w in words.split(","):
            w = nfc(w.strip().rstrip(".…").strip())
            if w:
                pairs.append((w, emo))
    return pairs


class Accessories:
    def __init__(self, path: Path = ACCESSORIES_MD):
        self.pairs = load_accessories(path)
        words = sorted({w for w, _ in self.pairs}, key=len, reverse=True)  # "À há" before "À"
        alts = "|".join(re.escape(w) for w in words)
        self.rx_split = re.compile(rf"^({alts})(\.\.\.|…|[,!?、，？！]+)\s*(\S.*)$", re.IGNORECASE)
        self.rx_bare = re.compile(rf"^({alts})\s+\S", re.IGNORECASE)   # prefix with no punctuation after it

    def emotion_of(self, word: str, punct: str) -> str:
        w = word.lower()
        if punct in ELLIPSIS and any(x.lower() == w and e == "hesitate" for x, e in self.pairs):
            return "hesitate"
        if ("!" in punct or "！" in punct) and any(x.lower() == w and e == "alarm" for x, e in self.pairs):
            return "alarm"
        return next(e for x, e in self.pairs if x.lower() == w)


def parse_script(text: str, labels: list[str], narrator: str | None = None,
                 accessories: Accessories | None = None, language: str | None = None) -> list[dict]:
    """Return a list of items: {kind: 'section'|'pause'|'line', ...}.

    language: overrides the script's own "language:" lines (per-speaker ones still apply).
    """
    labels_n = {nfc(l).upper(): nfc(l) for l in labels}
    acc = [accessories]  # loaded on the first Vietnamese line
    cur = dict(lang=norm_language(language) if language else DEFAULT_LANGUAGE, spk_lang={}, style={})
    items: list[dict] = []
    para: list[str] = []

    def label_of(raw_label: str, line: str) -> str:
        if raw_label.upper() not in labels_n:
            raise SystemExit(f"Unknown speaker label '{raw_label}' (not in the voices map): {line[:80]}")
        return labels_n[raw_label.upper()]

    def mk(spk: str, txt: str) -> dict:
        lang = cur["spk_lang"].get(spk, cur["lang"])
        if lang == "vi" and acc[0] is None:
            acc[0] = Accessories()
        return _line(spk, txt, acc[0], lang, cur["style"].get(spk))

    def flush_para():
        if para and narrator:
            items.append(mk(narrator, " ".join(para)))
        para.clear()

    for raw in nfc(text).splitlines():
        line = raw.strip()
        if not line:
            flush_para(); continue
        if line.startswith("## "):
            flush_para(); items.append(dict(kind="section", name=line[3:].strip())); continue
        if line.startswith("#"):
            flush_para(); continue
        m = HEADER.fullmatch(line)
        if m:
            flush_para()
            key, who, val = m.group(1), m.group(2), m.group(3).strip()
            if key == "language":
                if not val:
                    raise SystemExit(f"'language:' needs a value: {line}")
                if who:
                    cur["spk_lang"][label_of(who, line)] = norm_language(val)
                elif not language:
                    cur["lang"] = norm_language(val)
            else:
                if not who:
                    raise SystemExit(f"'style' needs a speaker label, e.g. 'style HOST: warm, unhurried': {line}")
                cur["style"][label_of(who, line)] = val or None
            continue
        m = PAUSE.fullmatch(line)
        if m:
            flush_para(); items.append(dict(kind="pause", seconds=float(m.group(1).replace(",", ".")))); continue
        m = re.match(r"^([^\s:]{1,24}):\s*(.+)$", line)
        if m and m.group(1).upper() in labels_n:
            flush_para()
            items.append(mk(labels_n[m.group(1).upper()], m.group(2)))
            continue
        if narrator:
            para.append(line)
        else:
            raise SystemExit(f"Line not understood (no known speaker label, and no --narrator): {line[:80]}")
    flush_para()
    for i, it in enumerate([x for x in items if x["kind"] == "line"]):
        it["n"] = i + 1
    return items


def _line(spk: str, txt: str, acc: Accessories | None, lang: str, style: str | None) -> dict:
    if LISTENER_OVERLAY.search(txt):
        raise SystemExit(
            "Listener interjection overlays like '[X chen: ...]' are not supported: they sound staged. "
            "Keep emotion words inside the speaker's own line instead. Offending line: " + txt[:80])
    vi = lang == "vi"
    mode, laugh, emotion, warnings, instr = "normal", False, None, [], None
    while True:  # leading tags and instruction, any order
        m = re.match(r"^\{([^}]*)\}\s*", txt)
        if m:
            instr = m.group(1).strip() or None
            txt = txt[m.end():]
            continue
        m = re.match(r"^(\[[^\]]+\])\s*", txt)
        if not m:
            break
        tag = m.group(1).lower()
        if tag in GAP_HINTS:
            mode = GAP_HINTS[tag]
        elif tag == "[cười]":
            laugh = True
        elif tag in TAG_TO_EMOTION:
            emotion = TAG_TO_EMOTION[tag]
        else:
            break  # an inline VieNeu cue such as [thở dài]: leave it in the text
        txt = txt[m.end():]
    display = re.sub(r"\[(cười|thở dài|hắng giọng)\]", "", txt)
    display = re.sub(r"\s+", " ", display).strip()
    opener = None
    if vi:
        if instr or style:
            warnings.append("delivery instructions ({...} and style lines) are ignored by VieNeu")
            instr = style = None
        m = acc.rx_split.match(txt)
        if m:
            opener = m.group(1) + m.group(2)
            emotion = emotion or acc.emotion_of(m.group(1), m.group(2))
            rest = m.group(3)
            txt = rest[0].upper() + rest[1:]
            if acc.rx_split.match(txt):
                warnings.append(f"two prefixes in a row ('{opener} {txt.split()[0]}'): keep at most one")
        elif acc.rx_bare.match(txt):
            warnings.append(f"note: starts with '{txt.split()[0]}' without ',' or '...'; fine if it belongs to the "
                            "sentence, otherwise add the punctuation so it is rendered as a prefix")
    else:
        if laugh or emotion:
            warnings.append("[cười] and emotion tags do nothing outside Vietnamese; "
                            "put the laugh or the feeling in the {instruction}")
        if "[" in txt:
            warnings.append("bracketed text is read aloud outside Vietnamese; move cues into the {instruction}")
    instruct = ". ".join(x.rstrip(". ") for x in (style, instr) if x) or None
    return dict(kind="line", spk=spk, text=txt, opener=opener, emotion=emotion, laugh=laugh, mode=mode,
                display=display, warnings=warnings, lang=lang, instruct=instruct)


def print_warnings(lines: list[dict]) -> None:
    for ln in lines:
        for w in ln["warnings"]:
            print(f"warning line {ln['n']}: {w}", file=sys.stderr)


# ---------------------------------------------------------------- render: shared CLI, clips, placement

LINE_RMS = 0.07          # every main clip is scaled to this speech RMS so voices match line to line
PLACEMENT = dict(        # seconds
    normal=(0.25, 0.45),     # ordinary turn change / sentence pause
    quick=(0.06, 0.12),      # [nhanh]
    overlap=(0.10, 0.30),    # [chồng]: how early the next turn starts
    section_extra=0.6,       # added on top of a normal gap at a "## " section marker
    laugh_gap=(0.12, 0.20),  # after a split-off opening laugh
    opener_gap=(0.12, 0.22), # after a prefix whose emotion is unknown (DELIVERY gives the rest)
)


def render_args(doc: str, voices_help: str) -> argparse.ArgumentParser:
    """Arguments every renderer accepts; render.py hands its argv over unchanged when it routes."""
    ap = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("--voices", required=True, help=voices_help)
    ap.add_argument("--narrator", help="label that reads plain paragraphs (solo narration / storytelling)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--language", help="language of the script (code or name: vi, en, ja, english...); "
                                       "overrides its 'language:' line. Default: the script's, else vi")
    ap.add_argument("--seed", type=int, default=7, help="seed for gap variation")
    ap.add_argument("--max-seconds", type=float, help="stop after roughly this much audio (approval excerpt)")
    ap.add_argument("--redo", default="", help="comma-separated line numbers to re-synthesise")
    ap.add_argument("--takes", type=int, default=1,
                    help="with --redo: make this many takes of each redone line to listen to; the first is used until --pick")
    ap.add_argument("--pick", default="",
                    help="use a take made with --takes, e.g. 4=2,9=3 (line=take); nothing is synthesised for those lines")
    return ap


def parse_voices(spec: str) -> dict[str, str]:
    p = Path(spec)
    if p.suffix == ".json" and p.exists():
        return {nfc(k): v for k, v in json.loads(p.read_text()).items()}
    out = {}
    for pair in spec.split(","):
        k, _, v = pair.partition("=")
        if not v:
            raise SystemExit(f"--voices entry must be LABEL=voice, got: {pair}")
        out[nfc(k.strip())] = v.strip()
    return out


def trim(a, thr=0.015, pre=240, post=1440):
    import numpy as np
    idx = np.where(np.abs(a) > thr)[0]
    return a[max(0, idx[0] - pre): idx[-1] + post] if len(idx) else a


def level(a, db: float):
    """Scale a clip so its speech RMS sits db relative to LINE_RMS."""
    return a * (LINE_RMS * 10 ** (db / 20) / speech_rms(a))


class ClipCache:
    """clips/ plus manifest.json: a clip is re-made only when its key changed or its line is in --redo.

    With --takes K, each redone clip is made K times as <clip>.take1.wav ... takeK.wav and take 1
    is used; --pick N=k later copies take k of line N into place without synthesising."""

    def __init__(self, out: Path, redo: str, takes: int = 1, pick: str = ""):
        import soundfile as sf
        self.sf = sf
        self.clips = out / "clips"; self.clips.mkdir(parents=True, exist_ok=True)
        self.path = out / "manifest.json"
        self.manifest = json.loads(self.path.read_text()) if self.path.exists() else {}
        self.redo = {int(x) for x in redo.split(",") if x.strip()}
        self.takes = max(1, takes)
        if self.takes > 1 and not self.redo:
            raise SystemExit("--takes needs --redo with the lines to make takes of, e.g. --redo 4 --takes 3")
        self.pick = {}
        for x in pick.split(","):
            if x.strip():
                n, _, k = x.partition("=")
                if not (n.strip().isdigit() and k.strip().isdigit()):
                    raise SystemExit(f"--pick expects line=take, e.g. 4=2; got '{x}'")
                self.pick[int(n)] = int(k)
        self.made_takes: list[Path] = []

    def get(self, name: str, key_src: str, n: int, make):
        key = hashlib.sha1(key_src.encode()).hexdigest()[:16]
        f = self.clips / name
        if n in self.pick:
            take = f.with_name(f"{f.stem}.take{self.pick[n]}.wav")
            if not take.exists():
                raise SystemExit(f"line {n}: no take {self.pick[n]} ({take.name}); make takes with --redo {n} --takes K")
            if self.manifest.get(take.name) != key:
                raise SystemExit(f"line {n}: take {self.pick[n]} was made from different text or instructions; "
                                 f"make new takes with --redo {n} --takes K")
            shutil.copyfile(take, f)
            self.manifest[name] = key
            return self.sf.read(f, dtype="float32")[0]
        if f.exists() and self.manifest.get(name) == key and n not in self.redo:
            return self.sf.read(f, dtype="float32")[0]
        if n in self.redo and self.takes > 1:
            for k in range(1, self.takes + 1):
                take = f.with_name(f"{f.stem}.take{k}.wav")
                self.sf.write(take, make(), SR, subtype="FLOAT")
                self.manifest[take.name] = key
                self.made_takes.append(take)
            shutil.copyfile(f.with_name(f"{f.stem}.take1.wav"), f)
            self.manifest[name] = key
            return self.sf.read(f, dtype="float32")[0]
        a = make()
        self.sf.write(f, a, SR, subtype="FLOAT")
        self.manifest[name] = key
        return a

    def save(self) -> None:
        self.path.write_text(json.dumps(self.manifest, indent=1))
        if self.made_takes:
            print("takes to listen to (take 1 is in use; choose another with --pick LINE=TAKE):")
            for t in self.made_takes:
                print(f"  {t}")


def write_timing(out: Path, items: list[dict], done: set[int], seed: int, script: str,
                 voices: dict, render_stats: dict) -> dict:
    timing = place(items, done, seed)
    timing.update(sample_rate=SR, script=str(Path(script).resolve()), voices=voices, render_stats=render_stats)
    (out / "timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=1))
    return timing


def place(items: list[dict], done: set[int], seed: int) -> dict:
    """Lay rendered clips on one voice-track clock. Single source of the gap rules."""
    import numpy as np
    rng = np.random.default_rng(seed)
    t_end = 0.0; first = True; pending_extra = 0.0
    sections, out_lines = [], []
    for it in items:
        if it["kind"] == "section":
            if not first:
                pending_extra += PLACEMENT["section_extra"]
            sections.append(dict(name=it["name"], start=None))
            continue
        if it["kind"] == "pause":
            pending_extra += it["seconds"]; continue
        if it["n"] not in done:
            continue
        mode = it["mode"]
        if first:
            start = 0.0
        elif pending_extra:
            start = t_end + rng.uniform(*PLACEMENT["normal"]) + pending_extra
        elif mode == "overlap":
            start = t_end - rng.uniform(*PLACEMENT["overlap"])
        elif mode == "quick":
            start = t_end + rng.uniform(*PLACEMENT["quick"])
        else:
            start = t_end + rng.uniform(*PLACEMENT["normal"])
        start = max(0.0, start); pending_extra = 0.0
        for s in sections:
            if s["start"] is None:
                s["start"] = round(start, 3)
        parts, t = [], start
        for kind, a in it["_parts"]:
            d = len(a) / SR
            parts.append(dict(kind=kind, file=f"clips/{it['n']:04d}_{kind}.wav", start=round(t, 3), end=round(t + d, 3)))
            t += d
            if kind == "opener" and it["emotion"]:
                t += rng.uniform(*DELIVERY[it["emotion"]]["gap"])
            elif kind != "main":
                t += rng.uniform(*PLACEMENT[f"{kind}_gap"])
        main = parts[-1]
        out_lines.append(dict(n=it["n"], spk=it["spk"], start=parts[0]["start"], main_start=main["start"],
                              end=main["end"], mode=mode, opener=it["opener"], emotion=it["emotion"], laugh=it["laugh"],
                              text=it["text"], display=it["display"], lang=it["lang"], instruct=it["instruct"],
                              parts=parts))
        t_end = max(t_end, main["end"]); first = False
    sections = [s for s in sections if s["start"] is not None]
    return dict(duration=round(t_end, 3), sections=sections, lines=out_lines)


# ---------------------------------------------------------------- loudness

def ffmpeg_loudness(path: str | Path, extra_af: str = "") -> dict:
    """Integrated loudness, true peak, LRA as measured by ffmpeg loudnorm (EBU R128)."""
    af = (extra_af + "," if extra_af else "") + "loudnorm=print_format=json"
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", af, "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(o[o.rindex("{"):o.rindex("}") + 1])
    return dict(lufs=float(j["input_i"]), true_peak=float(j["input_tp"]), lra=float(j["input_lra"]),
                thresh=float(j["input_thresh"]), offset=float(j["target_offset"]))


def speech_rms(a, window_db: float = 30.0) -> float:
    """RMS over the 20 ms frames within window_db of the loudest frame.

    Scale-invariant (unlike a fixed amplitude floor), so levelling a clip and measuring
    it afterwards agree, and pauses inside the clip do not drag the level down.
    """
    import numpy as np
    fr = 960  # 20 ms at 48 kHz
    n = len(a) // fr
    if n == 0:
        return float(np.sqrt(np.mean(a ** 2))) if len(a) else 1e-3
    e = np.mean(a[: n * fr].reshape(n, fr) ** 2, axis=1)
    keep = e >= e.max() * 10 ** (-window_db / 10)
    return float(np.sqrt(np.mean(e[keep]))) or 1e-3
