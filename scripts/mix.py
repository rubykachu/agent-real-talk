"""Assemble rendered clips into the final audio: voice track, optional music bed, loudness.

Run with the VieNeu-TTS env (scripts/run.sh mix ...). Reads <build>/timing.json from
render.py and writes:
  <out>.wav            48 kHz 16-bit, -16 LUFS integrated, true peak <= -1.5 dBTP (defaults)
  <out>.m4a            AAC 192 kb/s of the same mix, peak re-checked after encoding
  <out>.timing.json    per-line times on the delivered file's clock (for video/caption sync)
  <out>.stem-<LABEL>.wav   per-speaker voice stems, with --stems

Music bed (optional): the track is looped with an equal-power crossfade to cover the
episode, played full under a short intro and outro, and ducked under speech.

Examples:
  run.sh mix build --out out/episode --music music/track.mp3
  run.sh mix build --out out/episode --music music/track.mp3 --music-start 9 --music-end 168 --stems
  run.sh mix build --out out/narration                       # voice only
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
from scipy.ndimage import maximum_filter1d, uniform_filter1d  # noqa: E402
import vslib  # noqa: E402

SR = vslib.SR
XFADE_S = 4.0


def db(x: float) -> float:
    return 10 ** (x / 20)


def build_voice(build: Path, timing: dict, tail_s: float):
    n = int((timing["duration"] + tail_s) * SR)
    stems: dict[str, np.ndarray] = {}
    for ln in timing["lines"]:
        st = stems.setdefault(ln["spk"], np.zeros(n, dtype=np.float32))
        for p in ln["parts"]:
            a = sf.read(build / p["file"], dtype="float32")[0]
            i = int(p["start"] * SR); a = a[: max(0, n - i)]
            st[i: i + len(a)] += a
    return stems


def music_bed(path: str, length_s: float, start_s: float, end_s: float | None, tmp: Path) -> np.ndarray:
    wav = tmp / "music_src.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_f32le", str(wav)],
                   check=True)
    src = sf.read(wav, dtype="float32")[0]
    src = src[int(start_s * SR): int(end_s * SR) if end_s else None]
    x = int(XFADE_S * SR); w = np.linspace(0, np.pi / 2, x)[:, None]; m = src.copy()
    while len(m) < int(length_s * SR):
        m = np.concatenate([m[:-x], m[-x:] * np.cos(w) + src[:x] * np.sin(w), src[x:]])
    m = m[: int(length_s * SR)].copy()
    fo = min(int(3.0 * SR), len(m) // 4); m[-fo:] *= np.linspace(1, 0, fo)[:, None]
    fi = int(0.8 * SR); m[:fi] *= np.linspace(0, 1, fi)[:, None]
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build", help="render.py output dir (contains timing.json)")
    ap.add_argument("--out", required=True, help="output path prefix, e.g. out/episode")
    ap.add_argument("--music", help="music file (mp3/wav/...); omit for voice only")
    ap.add_argument("--music-start", type=float, default=0.0, help="skip the track's first N seconds (e.g. a quiet intro)")
    ap.add_argument("--music-end", type=float, help="use the track only up to this second (drop its ending)")
    ap.add_argument("--intro", type=float, help="seconds of music before the first word (default 5 with music, 0.3 without)")
    ap.add_argument("--outro", type=float, help="seconds after the last word (default 6 with music, 0.8 without)")
    ap.add_argument("--lufs", type=float, default=-16.0, help="integrated loudness target")
    ap.add_argument("--tp", type=float, default=-1.5, help="true-peak ceiling, dBTP")
    ap.add_argument("--bed-lufs", type=float, default=-20.0, help="music level when it plays alone")
    ap.add_argument("--duck-speech", type=float, default=-7.0, help="music reduction under speech, dB (bed -20 -> about -27)")
    ap.add_argument("--duck-gap", type=float, default=-1.5, help="music reduction in pauses longer than the 0.6 s hold, dB (about -21.5)")
    ap.add_argument("--stems", action="store_true", help="also write per-speaker voice stems")
    args = ap.parse_args()

    build = Path(args.build); timing = json.loads((build / "timing.json").read_text())
    has_music = bool(args.music)
    intro = args.intro if args.intro is not None else (5.0 if has_music else 0.3)
    outro = args.outro if args.outro is not None else (6.0 if has_music else 0.8)
    out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in (".wav", ".m4a"):  # --out out/episode.wav means out/episode
        out = out.with_suffix("")
    def named(ext: str) -> Path:  # out/a.b + ".wav" -> out/a.b.wav (with_suffix would drop ".b")
        return out.parent / (out.name + ext)
    tmp = build / "mixwork"; tmp.mkdir(exist_ok=True)

    stems = build_voice(build, timing, 0.0)
    voice = sum(stems.values())
    # measured as dual mono, the way it sits in the stereo mix (a mono file reads 3 dB lower)
    vpath = tmp / "voice.wav"; sf.write(vpath, np.stack([voice, voice], axis=1), SR, subtype="FLOAT")
    gv = db(args.lufs - vslib.ffmpeg_loudness(vpath)["lufs"])
    total = intro + len(voice) / SR + outro; N = int(total * SR); o = int(intro * SR)
    vt = np.zeros(N, dtype=np.float32); vt[o: o + len(voice)] = voice * gv

    if has_music:
        m = music_bed(args.music, total, args.music_start, args.music_end, tmp)
        sf.write(tmp / "bed.wav", m, SR, subtype="FLOAT")
        m *= db(args.bed_lufs - vslib.ffmpeg_loudness(tmp / "bed.wav")["lufs"])
        # speech-active envelope: 0.6 s hold so the bed does not pump between words, 0.25 s smoothing
        e = np.sqrt(np.maximum(uniform_filter1d(vt ** 2, 480), 0))
        act = maximum_filter1d((e > 0.01).astype(np.float32), int(0.6 * SR))
        act = uniform_filter1d(act, int(0.25 * SR))
        duck = args.duck_speech * act + args.duck_gap * (1 - act)
        t = np.arange(N) / SR
        swell = np.clip(np.clip(1 - (t - intro + 0.5) / 1.5, 0, 1) + np.clip((t - (total - outro)) / 1.5, 0, 1), 0, 1)
        g = db(duck * (1 - swell))
        mix = m * g[:, None] + vt[:, None]
        sf.write(tmp / "bed_ducked.wav", m * g[:, None], SR, subtype="FLOAT")  # for level checks
    else:
        mix = np.stack([vt, vt], axis=1)

    raw = tmp / "mix_raw.wav"; sf.write(raw, mix, SR, subtype="FLOAT")
    j = vslib.ffmpeg_loudness(raw)
    af = (f"loudnorm=I={args.lufs}:TP={args.tp}:LRA=11:measured_I={j['lufs']}:measured_TP={j['true_peak']}:"
          f"measured_LRA={j['lra']}:measured_thresh={j['thresh']}:offset={j['offset']}:linear=true")
    wav = named(".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), "-c:a", "pcm_s16le", str(wav)],
                   check=True)

    m4a = named(".m4a")
    enc_gain = 0.0
    for _ in range(3):  # AAC can lift true peak; lower the encode gain until it fits
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"volume={enc_gain}dB",
                        "-c:a", "aac", "-b:a", "192k", str(m4a)], check=True)
        mm = vslib.ffmpeg_loudness(m4a)
        if mm["true_peak"] <= args.tp:
            break
        enc_gain -= mm["true_peak"] - args.tp + 0.1

    final = sf.read(wav, dtype="float32")[0]
    clipped = int(np.sum(np.abs(final) >= 0.999))
    lw = vslib.ffmpeg_loudness(wav)
    shift = lambda x: round(x + intro, 3)  # noqa: E731
    lines = [dict({k: v for k, v in ln.items() if k != "parts"}, start=shift(ln["start"]), main_start=shift(ln["main_start"]),
                  end=shift(ln["end"])) for ln in timing["lines"]]
    report = dict(file=wav.name, duration=round(len(final) / SR, 3), voice_offset=intro,
                  sections=[dict(s, start=shift(s["start"])) for s in timing["sections"]], lines=lines,
                  loudness=dict(wav=lw, m4a=mm, m4a_encode_gain_db=round(enc_gain, 2), clipped_samples=clipped),
                  music=args.music and Path(args.music).name)
    named(".timing.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))

    if args.stems:
        gfinal = db(args.lufs - j["lufs"])  # the linear loudnorm gain, so stems line up with the mix
        for label, st in stems.items():
            s = np.zeros(N, dtype=np.float32); s[o: o + len(st)] = st * gv * gfinal
            sf.write(out.parent / f"{out.name}.stem-{label}.wav", s, SR, subtype="PCM_16")

    print(f"{wav}: {report['duration']:.1f}s  {lw['lufs']:.1f} LUFS  TP {lw['true_peak']:.1f} dBTP  clipped {clipped}")
    print(f"{m4a}: {mm['lufs']:.1f} LUFS  TP {mm['true_peak']:.1f} dBTP  (encode gain {enc_gain:.2f} dB)")


if __name__ == "__main__":
    main()
