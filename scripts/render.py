"""Render a voice script into per-line clips plus a timing plan.

Entry point for every language: Vietnamese scripts render here with VieNeu-TTS; a script
whose lines are in another language (its "language:" line or --language) is handed over to
render_qwen.py in the Qwen env with the same arguments. Run with scripts/run.sh render ...

Output layout in --out (same for both engines):
  clips/0001_main.wav, 0001_opener.wav, 0001_laugh.wav   per-line clips, level-matched
  manifest.json                                           text/voice hash per clip (re-render cache)
  timing.json                                             placement of every clip on the voice track

Placement (gaps, overlaps, section pauses) is decided at render time (vslib.place), seeded, so mix.py only
assembles. A clip is re-synthesised only when its text or voice changed, or when
its line number is listed in --redo; placement is recomputed every run.

Line-opening prefixes and emotion tags follow references/voice-accessories.vi.md: the prefix
is split off, levelled and followed by a pause per emotion row (vslib.DELIVERY), and a
[buồn] line is slowed slightly. Lint warnings (two prefixes, missing comma, overuse) are
printed before rendering.

Examples:
  run.sh render script.md --voices NAM=male-warm,NỮ=female --out build
  run.sh render script.md --voices NAM=male-warm,NỮ=female --out build --max-seconds 30
  run.sh render story.md --voices GIỌNG=preset:Thiện\\ Minh --narrator GIỌNG --out build
  run.sh render script.md --voices NAM=male-warm,NỮ=female --out build --redo 4,9
  run.sh render script.md --voices NAM=male-warm,NỮ=female --out build --redo 4 --takes 3   # then --pick 4=2
  run.sh render episode-en.md --voices HOST=ryan,COHOST=vivian --out build   # "language: en" -> Qwen
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import vslib  # noqa: E402

SR = vslib.SR
LINE_RMS = vslib.LINE_RMS
PREFIX_SHARE_WARN = 0.5      # warn when more than this share of lines opens with a prefix
trim = vslib.trim


def bundled_voices() -> dict:
    return {v["id"]: v for v in json.loads((vslib.VOICES_DIR / "voices.json").read_text())["voices"]}


def resolve_voice(spec: str, tts, bundled: dict) -> tuple[str, str]:
    """Return (vieneu voice name, description of the source). Order: bundled id, wav path, preset."""
    if spec in bundled:
        path = vslib.VOICES_DIR / bundled[spec]["file"]
        return _enroll(tts, spec, path), f"bundled clone {spec}"
    p = Path(spec).expanduser()
    if p.suffix.lower() in (".wav", ".flac", ".mp3", ".m4a") and p.exists():
        return _enroll(tts, p.stem, p), f"clone from {p.name}"
    name = spec.removeprefix("preset:")
    resolved = tts.resolve_voice_name(name)
    if resolved:
        return resolved, f"preset {resolved}"
    presets = ", ".join(n for _, n in tts.list_preset_voices())
    raise SystemExit(f"Unknown voice '{spec}'. Bundled: {', '.join(bundled)}. Presets: {presets}")


ENROLL_SECONDS: dict[str, float] = {}


def _enroll(tts, name: str, path: Path) -> str:
    t = time.time()
    tts.add_voice(name, str(path))
    ENROLL_SECONDS[name] = round(time.time() - t, 1)
    return name


def trim_soft(a):
    # short opener/laugh clips: lower threshold and 30 ms pre-roll keep soft onsets ("kh", breathy laughs)
    return trim(a, 0.006, 1440)


def syllables(s: str) -> int:
    return max(1, len([w for w in s.replace(",", " ").split() if w.strip(".!?…")]))


class Synth:
    def __init__(self, tts):
        self.tts = tts
        self.audio_s = 0.0
        self.compute_s = 0.0

    def __call__(self, text: str, voice: str):
        t = time.time()
        a = self.tts.infer(text, voice=voice).astype(np.float32)
        self.compute_s += time.time() - t
        self.audio_s += len(a) / SR
        return a

    def short(self, text: str, voice: str, tries: int = 4):
        """Short interjection: retry when the model babbles past a plausible length."""
        limit = 0.5 * syllables(text) + 0.4 + (0.5 if text.endswith(vslib.ELLIPSIS) else 0)
        best = None
        for _ in range(tries):
            a = trim_soft(self(text, voice))
            d = len(a) / SR
            if d <= limit:
                return a
            if best is None or d < len(best) / SR:
                best = a
        return best


def main():
    ap = vslib.render_args(__doc__, "LABEL=voice,... or a .json map. Vietnamese: bundled id, path to a clean wav, "
                                    "or preset:<name>. Other languages: a Qwen speaker name (see references/voices.md)")
    ap.add_argument("--laugh-db", type=float, default=-10.0, help="level of a split-off opening laugh vs its line")
    ap.add_argument("--accessories", default=str(vslib.ACCESSORIES_MD),
                    help="prefix dictionary (markdown table, same shape as references/voice-accessories.vi.md)")
    args = ap.parse_args()

    voices = vslib.parse_voices(args.voices)
    acc = vslib.Accessories(Path(args.accessories))
    items = vslib.parse_script(Path(args.script).read_text(), list(voices), args.narrator, acc, args.language)
    lines = [it for it in items if it["kind"] == "line"]
    if not lines:
        raise SystemExit("No speakable lines found. Check the labels against --voices.")
    vslib.route(lines, "vieneu")
    lint(lines)

    out = Path(args.out)
    cache = vslib.ClipCache(out, args.redo, args.takes, args.pick)

    from vieneu import Vieneu
    tts = Vieneu()
    bundled = bundled_voices()
    vmap, vdesc = {}, {}
    for label in sorted({l["spk"] for l in lines}):
        vmap[label], vdesc[label] = resolve_voice(voices[label], tts, bundled)
    synth = Synth(tts)

    def clip(name: str, text: str, label: str, n: int, make) -> np.ndarray:
        return cache.get(name, f"{voices[label]}|{text}|{LINE_RMS}|{args.laugh_db}", n, make)

    rendered_s = 0.0
    done = []
    for ln in lines:
        if args.max_seconds and rendered_s >= args.max_seconds:
            break
        v = vmap[ln["spk"]]; n = ln["n"]; parts = []
        if ln["laugh"]:
            a = clip(f"{n:04d}_laugh.wav", "[cười]", ln["spk"], n, lambda: _level(synth.short("[cười]", v), args.laugh_db))
            parts.append(("laugh", a))
        d = vslib.DELIVERY.get(ln["emotion"] or "", {})
        if ln["opener"]:
            a = clip(f"{n:04d}_opener.wav", f"{ln['opener']}|{d}", ln["spk"], n,
                     lambda: _level(synth.short(ln["opener"], v), d.get("opener_db", -2)))
            parts.append(("opener", a))
        a = clip(f"{n:04d}_main.wav", f"{ln['text']}|{d}", ln["spk"], n,
                 lambda: _post(_level(trim(synth(ln["text"], v)), 0.0), d.get("tempo", 1.0), d.get("gain_db", 0)))
        parts.append(("main", a))
        ln["_parts"] = parts
        rendered_s += sum(len(p) for _, p in parts) / SR + 0.35
        done.append(n)
        print(f"line {n:3d} {ln['spk']}: {ln['display'][:60]}", flush=True)
    cache.save()

    timing = vslib.write_timing(out, items, set(done), args.seed, args.script, vdesc, dict(
        synthesised_audio_s=round(synth.audio_s, 1), compute_s=round(synth.compute_s, 1),
        rtf=round(synth.compute_s / synth.audio_s, 3) if synth.audio_s else None,
        enroll_s=ENROLL_SECONDS, lines_rendered=len(done), lines_total=len(lines)))
    st = timing["render_stats"]
    print(f"voice track {timing['duration']:.1f}s, lines {len(done)}/{len(lines)}, "
          f"new audio {st['synthesised_audio_s']}s in {st['compute_s']}s (RTF {st['rtf']}), enroll {ENROLL_SECONDS}")


_level = vslib.level


def _post(a: np.ndarray, tempo: float, gain_db: float) -> np.ndarray:
    """Tempo change with pitch kept (ffmpeg atempo, WSOLA) and a gain offset."""
    if tempo != 1.0:
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            src, dst = Path(td) / "in.wav", Path(td) / "out.wav"
            sf.write(src, a, SR, subtype="FLOAT")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"atempo={tempo}",
                            "-c:a", "pcm_f32le", str(dst)], check=True)
            a = sf.read(dst, dtype="float32")[0]
    return a * 10 ** (gain_db / 20)


def lint(lines: list[dict]) -> None:
    vslib.print_warnings(lines)
    share = sum(1 for ln in lines if ln["opener"]) / len(lines)
    if len(lines) >= 4 and share > PREFIX_SHARE_WARN:
        print(f"warning: {share:.0%} of lines open with a prefix; one in three or four sounds natural, "
              "more sounds like a tic", file=sys.stderr)


if __name__ == "__main__":
    main()
