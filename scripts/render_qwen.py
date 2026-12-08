"""Render a script in a language other than Vietnamese with Qwen3-TTS CustomVoice (mlx-audio).

Usually reached through `run.sh render`, which hands a non-Vietnamese script over to this file
with the same arguments; `run.sh render_qwen` calls it directly. Output layout in --out is the
same as render.py (clips/NNNN_main.wav at 48 kHz, manifest.json, timing.json), so mix.py and
asr_check.py work unchanged.

Voices are the model's preset speakers (--voices HOST=ryan,COHOST=vivian), validated against
the loaded model. Delivery comes from the text plus a free-form instruction: a speaker's
"style LABEL: ..." line and the line's own "{...}", joined in that order. No prefix
splitting, tempo or gain changes are applied: the model shapes the delivery itself. Each
clip is trimmed and levelled to the same speech RMS as VieNeu clips, and the shared gap
rules place it.

Sampling is random: --redo N gives line N a new take. A clip is re-synthesised only when its
text, speaker, language or instruction changed.

Examples:
  run.sh render episode.md --voices HOST=ryan,COHOST=vivian --out build
  run.sh render episode.md --voices HOST=ryan,COHOST=vivian --out build --max-seconds 30
  run.sh render story.md --voices N=ono_anna --narrator N --language ja --out build
  run.sh render episode.md --voices HOST=ryan,COHOST=vivian --out build --redo 4,9
  run.sh render episode.md --voices HOST=ryan,COHOST=vivian --out build --redo 4 --takes 3   # then --pick 4=2
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import vslib  # noqa: E402

SR = vslib.SR
CJK = {"zh", "ja"}  # no spaces between words: length is estimated per character
TRIM_THRESHOLD = 0.004  # the model's output has a near-silent floor; a lower edge keeps whispered tails


def expected_seconds(text: str, lang: str) -> float:
    """Rough spoken length, only to catch a take that ran on or stopped early."""
    if lang in CJK:
        return max(0.6, len([c for c in text if c.isalnum()]) / 6.5)
    if lang == "ko":
        return max(0.6, len([c for c in text if c.isalnum()]) / 6.0)
    return max(0.6, len(text.split()) / 2.5)


class Synth:
    def __init__(self, model):
        self.model = model
        self.audio_s = 0.0
        self.compute_s = 0.0
        g = math.gcd(SR, model.sample_rate)
        self.up, self.down = SR // g, model.sample_rate // g

    def once(self, text: str, speaker: str, lang: str, instruct: str | None) -> np.ndarray:
        from scipy.signal import resample_poly
        t = time.time()
        chunks = [np.asarray(r.audio, dtype=np.float32) for r in self.model.generate(
            text=text, voice=speaker, instruct=instruct, lang_code=vslib.LANGUAGE_NAMES.get(lang, lang))]
        a = np.concatenate(chunks)
        self.compute_s += time.time() - t
        self.audio_s += len(a) / self.model.sample_rate
        return resample_poly(a, self.up, self.down).astype(np.float32)

    def __call__(self, text: str, speaker: str, lang: str, instruct: str | None, tries: int = 3) -> np.ndarray:
        """A take whose length is plausible for the text; otherwise the closest of a few tries."""
        want = expected_seconds(text, lang)
        best, best_err = None, None
        for _ in range(tries):
            a = vslib.trim(self.once(text, speaker, lang, instruct), TRIM_THRESHOLD)
            d = len(a) / SR
            err = abs(math.log(max(d, 0.05) / want))
            if want / 3 <= d <= 2.5 * want + 2:
                return a
            if best is None or err < best_err:
                best, best_err = a, err
        print(f"  note: length {len(best) / SR:.1f}s looks off for the text (expected ~{want:.1f}s); listen to it",
              file=sys.stderr)
        return best


def load(model_id: str):
    from huggingface_hub import snapshot_download
    try:
        path = snapshot_download(model_id, local_files_only=True)
    except Exception:
        raise SystemExit(f"Model {model_id} is not downloaded; run scripts/setup.sh")
    from mlx_audio.tts.utils import load_model
    return load_model(path)


def main():
    ap = vslib.render_args(__doc__, "LABEL=speaker,... or a .json map; speaker = a preset of the model "
                                    "(ryan, vivian, ono_anna...; case-insensitive)")
    ap.add_argument("--model", default=vslib.QWEN_MODEL, help="Hugging Face id of a Qwen3-TTS CustomVoice model")
    args = ap.parse_args()

    voices = vslib.parse_voices(args.voices)
    items = vslib.parse_script(Path(args.script).read_text(), list(voices), args.narrator, language=args.language)
    lines = [it for it in items if it["kind"] == "line"]
    if not lines:
        raise SystemExit("No speakable lines found. Check the labels against --voices.")
    vslib.route(lines, "qwen")
    vslib.print_warnings(lines)

    t = time.time()
    model = load(args.model)
    load_s = round(time.time() - t, 1)
    speakers = {s.lower(): s for s in model.get_supported_speakers()}
    languages = set(model.get_supported_languages())
    spk = {}
    for label in sorted({ln["spk"] for ln in lines}):
        name = voices[label].removeprefix("preset:").lower()
        if name not in speakers:
            raise SystemExit(f"Unknown speaker '{voices[label]}' for {label}. This model offers: {', '.join(speakers)}")
        spk[label] = speakers[name]
    for lang in sorted({ln["lang"] for ln in lines}):
        if vslib.LANGUAGE_NAMES.get(lang, lang) not in languages:
            raise SystemExit(f"Language '{lang}' is not supported by {args.model}. "
                             f"Supported: {', '.join(sorted(languages - {'auto'}))}")

    out = Path(args.out)
    cache = vslib.ClipCache(out, args.redo, args.takes, args.pick)
    synth = Synth(model)
    rendered_s = 0.0
    done = []
    for ln in lines:
        if args.max_seconds and rendered_s >= args.max_seconds:
            break
        n, s = ln["n"], spk[ln["spk"]]
        key = f"qwen|{args.model}|{s}|{ln['lang']}|{ln['instruct']}|{ln['text']}|{vslib.LINE_RMS}|{TRIM_THRESHOLD}"
        a = cache.get(f"{n:04d}_main.wav", key, n,
                      lambda: vslib.level(synth(ln["text"], s, ln["lang"], ln["instruct"]), 0.0))
        ln["_parts"] = [("main", a)]
        rendered_s += len(a) / SR + 0.35
        done.append(n)
        print(f"line {n:3d} {ln['spk']} ({s}, {ln['lang']}): {ln['display'][:60]}", flush=True)
    cache.save()

    timing = vslib.write_timing(
        out, items, set(done), args.seed, args.script,
        {label: f"qwen speaker {s}" for label, s in spk.items()},
        dict(engine="qwen", model=args.model, model_load_s=load_s,
             synthesised_audio_s=round(synth.audio_s, 1), compute_s=round(synth.compute_s, 1),
             rtf=round(synth.compute_s / synth.audio_s, 3) if synth.audio_s else None,
             lines_rendered=len(done), lines_total=len(lines)))
    st = timing["render_stats"]
    print(f"voice track {timing['duration']:.1f}s, lines {len(done)}/{len(lines)}, "
          f"new audio {st['synthesised_audio_s']}s in {st['compute_s']}s (RTF {st['rtf']}), model load {load_s}s")


if __name__ == "__main__":
    main()
