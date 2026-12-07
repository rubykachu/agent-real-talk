#!/usr/bin/env bash
# Run one voice-audio script with the interpreter of the env it needs.
#   run.sh render|render_qwen|mix|prepare_reference|asr_check [args...]
# `render` takes a script in any language: it renders Vietnamese with VieNeu and hands
# other languages to render_qwen (Qwen env) itself.
# Tool envs live in $VOICE_AUDIO_HOME (default ~/.cache/voice-audio); see setup.sh.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
home="${VOICE_AUDIO_HOME:-$HOME/.cache/voice-audio}"
name="${1:?usage: run.sh render|render_qwen|mix|prepare_reference|asr_check [args...]}"; shift
case "$name" in
  render|mix|prepare_reference) py="$home/VieNeu-TTS/.venv/bin/python" ;;
  render_qwen)                  py="$home/qwen-env/bin/python" ;;
  asr_check)                    py="$home/asr-env/bin/python" ;;
  *) echo "unknown script: $name" >&2; exit 2 ;;
esac
[ -x "$py" ] || { echo "missing $py - run $here/setup.sh first" >&2; exit 1; }
# no .pyc next to the skill's scripts
export PYTHONDONTWRITEBYTECODE=1
exec "$py" "$here/$name.py" "$@"
