"""Cut a clean voice-clone reference (5-10 s of one speaker) from an audio/video file or URL.

Run with the VieNeu-TTS env (scripts/run.sh prepare_reference ...). Steps:
  1. URL -> audio with yt-dlp (only for material you are allowed to use)
  2. optional vocal separation with demucs (--separate) when the source has music
  3. slide a window over the vocals and score each by speech coverage, longest
     silence and vocals-to-residual ratio; check pitch so the window holds one
     speaker in the expected range (median: male ~100-160 Hz, female ~170-250 Hz)
  4. write the best window as 44.1 kHz mono wav and print a report of the top candidates

  run.sh prepare_reference talk.mp4 --out voices/host.wav --gender male
  run.sh prepare_reference "https://..." --separate --gender female --out voices/guest.wav --from 60 --to 600
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
import vslib  # noqa: E402

PITCH = {"male": (75, 185), "female": (150, 320), "any": (65, 400)}  # wide: expressive speech swings
FRAME = 0.04


def fetch(src: str, work: Path) -> Path:
    if not src.startswith(("http://", "https://")):
        return Path(src).expanduser()
    ytdlp = shutil.which("yt-dlp") or str(vslib.tools_dir() / "demucs-env" / "bin" / "yt-dlp")
    subprocess.run([ytdlp, "-x", "--audio-format", "wav", "-o", str(work / "download.%(ext)s"), src], check=True)
    return next(work.glob("download.*"))


def to_wav(src: Path, dst: Path, start: float | None, end: float | None, sr: int = 44100):
    cmd = ["ffmpeg", "-v", "error", "-y"]
    if start:
        cmd += ["-ss", str(start)]
    if end:
        cmd += ["-to", str(end)]
    cmd += ["-i", str(src), "-ac", "2", "-ar", str(sr), str(dst)]
    subprocess.run(cmd, check=True)


def separate(wav: Path, work: Path) -> tuple[Path, Path]:
    demucs = vslib.tools_dir() / "demucs-env" / "bin" / "demucs"
    subprocess.run([str(demucs), "--two-stems=vocals", "-o", str(work / "sep"), str(wav)], check=True)
    d = next((work / "sep").glob(f"*/{wav.stem}"))
    return d / "vocals.wav", d / "no_vocals.wav"


def frame_stats(v: np.ndarray, r: np.ndarray | None, sr: int):
    import librosa
    fr = int(FRAME * sr); n = len(v) // fr
    ve = np.sqrt(np.mean(v[: n * fr].reshape(n, fr) ** 2, axis=1))
    re_ = np.sqrt(np.mean(r[: n * fr].reshape(n, fr) ** 2, axis=1)) if r is not None else np.full(n, 1e-4)
    y16 = librosa.resample(v, orig_sr=sr, target_sr=16000)
    f0, _, _ = librosa.pyin(y16, fmin=65, fmax=400, sr=16000, hop_length=int(FRAME * 16000))
    f0 = np.nan_to_num(f0[:n], nan=0.0)
    if len(f0) < n:
        f0 = np.pad(f0, (0, n - len(f0)))
    return ve, re_, f0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="audio/video file or URL")
    ap.add_argument("--out", required=True)
    ap.add_argument("--gender", choices=list(PITCH), default="any")
    ap.add_argument("--separate", action="store_true", help="run demucs vocal separation first (source has music)")
    ap.add_argument("--from", dest="start", type=float, help="only look from this second")
    ap.add_argument("--to", dest="end", type=float, help="only look up to this second")
    ap.add_argument("--length", type=float, default=8.0, help="reference length in seconds (5-10 works best)")
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        wav = work / "source.wav"
        to_wav(fetch(args.source, work), wav, args.start, args.end)
        residual = None
        if args.separate:
            vpath, rpath = separate(wav, work)
            residual = sf.read(rpath, dtype="float32")[0].mean(1)
        else:
            vpath = wav
        v, sr = sf.read(vpath, dtype="float32"); v = v.mean(1) if v.ndim > 1 else v
        ve, re_, f0 = frame_stats(v, residual, sr)

        lo, hi = PITCH[args.gender]; W = int(args.length / FRAME); res = []
        thr = max(0.01, np.percentile(ve, 60) * 0.25)
        for s in range(0, len(ve) - W, 5):
            vw = ve[s: s + W]; fw = f0[s: s + W]; fw = fw[fw > 0]
            if len(fw) < W * 0.3:
                continue
            in_range = float(((fw >= lo) & (fw <= hi)).mean())
            speech = float((vw > thr).mean())
            run = longest = 0
            for q in vw < thr * 0.5:
                run = run + 1 if q else 0; longest = max(longest, run)
            snr = 20 * np.log10(vw.mean() / (re_[s: s + W].mean() + 1e-6))
            spread = float(np.percentile(fw, 90) / max(1.0, np.percentile(fw, 10)))
            if in_range < 0.6 or speech < 0.65 or longest * FRAME > 0.8:
                continue
            res.append((snr, s * FRAME, float(np.median(fw)), in_range, speech, spread))
        if not res:
            raise SystemExit("No clean single-speaker window found. Try --separate, another --from/--to range, "
                             "--gender any, or a shorter --length.")
        res.sort(key=lambda r: (-r[0], r[5]))
        print("candidates (best first): start_s  median_f0_Hz  in_range  speech  vocals/residual_dB  f0_spread")
        for snr, st, f, ir, sp, spr in res[:8]:
            print(f"  {st + (args.start or 0):8.1f}  {f:6.0f}  {ir:.2f}  {sp:.2f}  {snr:6.1f}  {spr:.2f}")
        best = res[0]; i = int(best[1] * sr)
        clip = v[i: i + int(args.length * sr)]
        clip = clip / max(1e-6, np.abs(clip).max()) * 0.89
        fade = int(0.02 * sr); clip[:fade] *= np.linspace(0, 1, fade); clip[-fade:] *= np.linspace(1, 0, fade)
        out = Path(args.out); out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(out, clip, sr, subtype="PCM_16")
        print(f"wrote {out} ({args.length:.1f}s from {best[1] + (args.start or 0):.1f}s, median pitch {best[2]:.0f} Hz). "
              "Listen to it before use: one speaker, no music, no laughter or crosstalk.")
        if os.environ.get("VOICE_AUDIO_KEEP_WORK"):
            shutil.copytree(work, out.parent / (out.stem + "-work"), dirs_exist_ok=True)


if __name__ == "__main__":
    main()
