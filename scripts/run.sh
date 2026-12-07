#!/usr/bin/env bash
# Run one agent-real-talk script with the interpreter of the env it needs.
#   run.sh render|render_qwen|mix|prepare_reference|asr_check [args...]
# `render` takes a script in any language: it renders Vietnamese with VieNeu and hands
# other languages to render_qwen (Qwen env) itself.
# Tool envs live in $REAL_TALK_HOME (default ~/.cache/agent-real-talk); see setup.sh.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
home="${REAL_TALK_HOME:-$HOME/.cache/agent-real-talk}"
name="${1:?usage: run.sh render|render_qwen|mix|prepare_reference|asr_check [args...]}"; shift
case "$name" in
  render|mix)
    # the VieNeu env runs Vietnamese and the mix; without it (a Qwen-only install) the Qwen env
    # can run the mix and hand non-Vietnamese scripts to render_qwen
    py="$home/VieNeu-TTS/.venv/bin/python"; [ -x "$py" ] || py="$home/qwen-env/bin/python" ;;
  prepare_reference) py="$home/VieNeu-TTS/.venv/bin/python" ;;
  render_qwen)                  py="$home/qwen-env/bin/python" ;;
  asr_check)                    py="$home/asr-env/bin/python" ;;
  *) echo "unknown script: $name" >&2; exit 2 ;;
esac
[ -x "$py" ] || { echo "missing $py - run $here/setup.sh first" >&2; exit 1; }
# no .pyc next to the skill's scripts
export PYTHONDONTWRITEBYTECODE=1
exec "$py" "$here/$name.py" "$@"
