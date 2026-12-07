#!/usr/bin/env bash
# Install the local voice toolchain for agent-real-talk. Idempotent: finished parts are kept.
#
#   setup.sh                 install into $REAL_TALK_HOME (default ~/.cache/agent-real-talk)
#   setup.sh --reuse DIR     link an existing toolchain dir that already has
#                            VieNeu-TTS/.venv, qwen-env, demucs-env and/or asr-env (no download)
#   setup.sh --check         only report what is installed and working
#   setup.sh --only LIST     install only these parts, comma-separated (default: all of them):
#                              vieneu  Vietnamese voices (VieNeu-TTS)
#                              qwen    other languages (Qwen3-TTS CustomVoice, Apple Silicon, ~4.6 GB)
#                              asr     speech-recognition check of finished audio
#                              clone   vocal separation for cloning a voice from a recording with music
#                            at least one of vieneu / qwen is needed; mixing runs in whichever is present.
#
# Layout (scripts/run.sh and vslib.py expect exactly this):
#   $REAL_TALK_HOME/VieNeu-TTS/.venv   VieNeu-TTS (open source, ONNX on CPU) - render (Vietnamese), mix, prepare_reference
#   $REAL_TALK_HOME/qwen-env           mlx-audio for Qwen3-TTS CustomVoice   - render_qwen (other languages)
#   $REAL_TALK_HOME/demucs-env         demucs vocal separation + yt-dlp       - prepare_reference
#   $REAL_TALK_HOME/asr-env            faster-whisper                         - asr_check
#
# On Apple Silicon every env must be a native arm64 Python: an x86 (Rosetta) Python
# finds no matching onnxruntime or mlx wheel. uv-managed CPython is used for that reason.
# qwen-env needs Apple Silicon (mlx); elsewhere it is reported as skipped. Its model
# (vslib.QWEN_MODEL, about 4.2 GB) is downloaded here; the other models (VieNeu, MOSS
# tokenizer, HTDemucs, Whisper) download to ~/.cache/huggingface on first use, 1-2 GB.
set -euo pipefail

HOME_DIR="${REAL_TALK_HOME:-$HOME/.cache/agent-real-talk}"
VIENEU_REPO="${VIENEU_REPO:-https://github.com/pnnbao97/VieNeu-TTS}"
VIENEU_REF="${VIENEU_REF:-e5013a1cadc2c754e292edc89bc7da0abfb42c96}"   # full SHA known to work with these scripts; override to upgrade
PYVER="${REAL_TALK_PYTHON:-3.12}"
REUSE=""; CHECK_ONLY=0; ONLY="vieneu,qwen,asr,clone"

while [ $# -gt 0 ]; do
  case "$1" in
    --reuse) REUSE="${2:?--reuse needs a directory}"; shift 2 ;;
    --check) CHECK_ONLY=1; shift ;;
    --only) ONLY="${2:?--only needs a list, e.g. vieneu,asr}"; shift 2 ;;
    -h|--help) sed -n '2,26p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

for part in ${ONLY//,/ }; do
  case "$part" in vieneu|qwen|asr|clone) ;; *) echo "unknown part in --only: $part (vieneu, qwen, asr, clone)" >&2; exit 2 ;; esac
done
want() { case ",$ONLY," in *",$1,"*) return 0 ;; *) return 1 ;; esac; }

mkdir -p "$HOME_DIR"
# Apple Silicon is detected from the hardware, not from `uname -m`: a shell, or a uv
# binary, running under Rosetta reports x86_64 and would pull x86 Pythons.
if [ "$(uname -s)" = Darwin ] && [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" = 1 ]; then
  want_arch=arm64; UV_PY_REQ="cpython-${PYVER}-macos-aarch64-none"
else
  want_arch="$(uname -m)"; UV_PY_REQ="$PYVER"
fi

py_ok() {  # $1 = python, $2 = import line
  [ -x "$1" ] || return 1
  "$1" - <<EOF >/dev/null 2>&1 || return 1
import platform, sys
assert platform.machine() == "$want_arch", platform.machine()
$2
EOF
}

TTS_PY="$HOME_DIR/VieNeu-TTS/.venv/bin/python"
QWEN_PY="$HOME_DIR/qwen-env/bin/python"
DEM_PY="$HOME_DIR/demucs-env/bin/python"
ASR_PY="$HOME_DIR/asr-env/bin/python"
TTS_IMPORT="import vieneu, soundfile, scipy, librosa"
QWEN_IMPORT="import mlx_audio.tts.utils, soundfile, scipy, huggingface_hub"
DEM_IMPORT="import demucs, torch, soundfile"
ASR_IMPORT="import faster_whisper"
MLX_AUDIO_SPEC="${REAL_TALK_MLX_AUDIO:-mlx-audio==0.6.9}"   # version known to work with render_qwen.py; override to upgrade
SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QWEN_MODEL="$(python3 -B -c "import sys; sys.path.insert(0, '$SCRIPTS'); import vslib; print(vslib.QWEN_MODEL)" 2>/dev/null \
  || sed -n 's/^QWEN_MODEL = "\([^"]*\)".*/\1/p' "$SCRIPTS/vslib.py")"
[ "$want_arch" = arm64 ] && [ "$(uname -s)" = Darwin ] && QWEN_SUPPORTED=1 || QWEN_SUPPORTED=0
if want qwen && [ "$QWEN_SUPPORTED" = 0 ]; then
  echo "note: qwen needs macOS on Apple Silicon; skipped on this machine"
  ONLY="$(echo ",$ONLY," | sed 's/,qwen,/,/; s/^,//; s/,$//')"
fi
if ! want vieneu && ! want qwen && [ "$CHECK_ONLY" = 0 ]; then
  echo "nothing to render with: choose vieneu and/or qwen in --only" >&2; exit 2
fi

qwen_model_ok() {  # model files present in the Hugging Face cache (no network)
  py_ok "$QWEN_PY" "$QWEN_IMPORT
import os
from huggingface_hub import snapshot_download
assert os.path.exists(os.path.join(snapshot_download('$QWEN_MODEL', local_files_only=True), 'model.safetensors'))"
}

qwen_ok() { [ "$QWEN_SUPPORTED" = 0 ] || { py_ok "$QWEN_PY" "$QWEN_IMPORT" && qwen_model_ok; }; }

report() {
  for n in "VieNeu-TTS:$TTS_PY:$TTS_IMPORT" "qwen (mlx-audio):$QWEN_PY:$QWEN_IMPORT" "demucs:$DEM_PY:$DEM_IMPORT" "faster-whisper:$ASR_PY:$ASR_IMPORT"; do
    IFS=: read -r name py imp <<<"$n"
    if [ "$py" = "$QWEN_PY" ] && [ "$QWEN_SUPPORTED" = 0 ]; then echo "  skipped  $name (needs Apple Silicon)"; continue; fi
    if py_ok "$py" "$imp"; then echo "  ok       $name ($py)"; else echo "  missing  $name"; fi
  done
  if [ "$QWEN_SUPPORTED" = 1 ]; then
    if ! py_ok "$QWEN_PY" "$QWEN_IMPORT"; then echo "  unknown  model $QWEN_MODEL (checked once the qwen env exists)"
    elif qwen_model_ok; then echo "  ok       model $QWEN_MODEL"; else echo "  missing  model $QWEN_MODEL (~4.2 GB)"; fi
  fi
  command -v ffmpeg >/dev/null && echo "  ok       ffmpeg" || echo "  missing  ffmpeg (brew install ffmpeg)"
  { command -v yt-dlp >/dev/null || [ -x "$HOME_DIR/demucs-env/bin/yt-dlp" ]; } \
    && echo "  ok       yt-dlp" || echo "  missing  yt-dlp (only needed to fetch URLs)"
}

if [ "$CHECK_ONLY" = 1 ]; then echo "agent-real-talk toolchain in $HOME_DIR:"; report; exit 0; fi

# --reuse: link components of an existing toolchain that pass the import check
if [ -n "$REUSE" ]; then
  REUSE="$(cd "$REUSE" && pwd)"
  for comp in "VieNeu-TTS:VieNeu-TTS/.venv/bin/python:$TTS_IMPORT" "qwen-env:qwen-env/bin/python:$QWEN_IMPORT" "demucs-env:demucs-env/bin/python:$DEM_IMPORT" "asr-env:asr-env/bin/python:$ASR_IMPORT"; do
    IFS=: read -r dir rel imp <<<"$comp"
    if [ -e "$HOME_DIR/$dir" ]; then echo "keep     $HOME_DIR/$dir"; continue; fi
    if py_ok "$REUSE/$rel" "$imp"; then ln -s "$REUSE/$dir" "$HOME_DIR/$dir"; echo "linked   $HOME_DIR/$dir -> $REUSE/$dir"
    else echo "skip     $REUSE/$dir (absent or not working; will install)"; fi
  done
fi

all_ok() {
  { ! want vieneu || py_ok "$TTS_PY" "$TTS_IMPORT"; } && { ! want qwen || qwen_ok; } \
    && { ! want clone || py_ok "$DEM_PY" "$DEM_IMPORT"; } && { ! want asr || py_ok "$ASR_PY" "$ASR_IMPORT"; }
}
if all_ok; then
  echo "agent-real-talk toolchain in $HOME_DIR:"; report; exit 0
fi

command -v uv >/dev/null || { echo "uv is required: https://docs.astral.sh/uv/ (brew install uv)" >&2; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg is required (brew install ffmpeg)" >&2; exit 1; }
command -v git >/dev/null || { echo "git is required" >&2; exit 1; }

# a uv-managed CPython of the host architecture
uv python install "$UV_PY_REQ" >/dev/null
# an x86 uv binary does not "find" arm64 Pythons it installed, so fall back to the install dir
UVPY="$(uv python find --python-preference only-managed "$UV_PY_REQ" 2>/dev/null || true)"
if [ -z "$UVPY" ]; then
  UVPY="$(ls -d "$(uv python dir)"/cpython-"$PYVER".*-*"$( [ "$want_arch" = arm64 ] && echo aarch64 || echo "$want_arch")"-*/bin/python"$PYVER" 2>/dev/null | sort -V | tail -1)"
fi
[ -n "$UVPY" ] || { echo "could not locate a uv-managed Python $PYVER for $want_arch" >&2; exit 1; }
"$UVPY" -c "import platform,sys; sys.exit(platform.machine()!='$want_arch')" \
  || { echo "uv python $UVPY is not $want_arch" >&2; exit 1; }

if want vieneu && ! py_ok "$TTS_PY" "$TTS_IMPORT"; then
  echo "installing VieNeu-TTS ($VIENEU_REF)..."
  # shallow fetch of the pinned commit only, retried: the full history is not needed
  mkdir -p "$HOME_DIR/VieNeu-TTS"
  git -C "$HOME_DIR/VieNeu-TTS" init --quiet
  git -C "$HOME_DIR/VieNeu-TTS" remote get-url origin >/dev/null 2>&1 \
    || git -C "$HOME_DIR/VieNeu-TTS" remote add origin "$VIENEU_REPO"
  for i in 1 2 3; do
    git -C "$HOME_DIR/VieNeu-TTS" fetch --quiet --depth 1 origin "$VIENEU_REF" && break
    [ "$i" = 3 ] && { echo "git fetch failed 3 times" >&2; exit 1; }; sleep 5
  done
  git -C "$HOME_DIR/VieNeu-TTS" checkout --quiet --force FETCH_HEAD
  (cd "$HOME_DIR/VieNeu-TTS" && UV_PYTHON="$UVPY" uv sync)
  # librosa (pitch tracking) and scipy (mixing) are used by the skill's scripts
  uv pip install --python "$TTS_PY" librosa scipy soundfile
  py_ok "$TTS_PY" "$TTS_IMPORT" || { echo "VieNeu-TTS env failed its import check" >&2; exit 1; }
fi

if want qwen && ! py_ok "$QWEN_PY" "$QWEN_IMPORT"; then
  echo "installing mlx-audio ($MLX_AUDIO_SPEC)..."
  uv venv --python "$UVPY" "$HOME_DIR/qwen-env"
  uv pip install --python "$QWEN_PY" "$MLX_AUDIO_SPEC" soundfile scipy huggingface_hub
  py_ok "$QWEN_PY" "$QWEN_IMPORT" || { echo "qwen env failed its import check" >&2; exit 1; }
fi

if want qwen && ! qwen_model_ok; then
  echo "downloading $QWEN_MODEL (~4.2 GB) into the Hugging Face cache..."
  "$QWEN_PY" -c "from huggingface_hub import snapshot_download; snapshot_download('$QWEN_MODEL')"
  qwen_model_ok || { echo "model $QWEN_MODEL is still incomplete" >&2; exit 1; }
fi

if want clone && ! py_ok "$DEM_PY" "$DEM_IMPORT"; then
  echo "installing demucs..."
  uv venv --python "$UVPY" "$HOME_DIR/demucs-env"
  # torchaudio 2.8 still saves wav through soundfile; newer releases need torchcodec
  uv pip install --python "$DEM_PY" "torch==2.8.0" "torchaudio==2.8.0" demucs soundfile yt-dlp
  py_ok "$DEM_PY" "$DEM_IMPORT" || { echo "demucs env failed its import check" >&2; exit 1; }
fi

if want asr && ! py_ok "$ASR_PY" "$ASR_IMPORT"; then
  echo "installing faster-whisper..."
  uv venv --python "$UVPY" "$HOME_DIR/asr-env"
  uv pip install --python "$ASR_PY" faster-whisper "av<16"  # faster-whisper passes metadata_errors, which av 16+ removed
  py_ok "$ASR_PY" "$ASR_IMPORT" || { echo "asr env failed its import check" >&2; exit 1; }
fi

echo "agent-real-talk toolchain in $HOME_DIR:"; report
