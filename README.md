# voice-audio

An agent skill that turns a script into finished spoken audio: podcasts (solo or two hosts),
storytelling, presentation voice-over, narration, audio lessons. Everything runs locally with
open-source text-to-speech; nothing is sent to a cloud voice service.

You bring the script. The agent directs how it is spoken (who says each line, feeling, pace,
pauses, pronunciation), renders it, mixes it with optional background music, levels it for
listening, and checks it with speech recognition. It does not write or rewrite your content.

| Language | Engine | Voices |
| :--- | :--- | :--- |
| Vietnamese | [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) (CPU) | two bundled cloned voices (male, female), VieNeu presets, or a new clone from a 5-10 s recording |
| English, Chinese, Japanese, Korean, German, French, Spanish, Portuguese, Italian, Russian | [Qwen3-TTS CustomVoice 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice) via mlx (Apple Silicon) | 9 preset speakers, default Ryan (male) and Vivian (female), directed by a free-form emotion instruction per line |

## Requirements

- macOS on Apple Silicon for the non-Vietnamese voices (Vietnamese also runs on other platforms).
- [`uv`](https://docs.astral.sh/uv/), `ffmpeg`, `git`.
- About 6-8 GB of disk: about 1.9 GB of Python environments, the Qwen model (about 4.2 GB), and
  1-2 GB of other models downloaded on first use.

## Install

Clone into your agent's skills folder, then install the toolchain:

```bash
git clone https://github.com/rubykachu/voice-audio.git ~/.claude/skills/voice-audio
~/.claude/skills/voice-audio/scripts/setup.sh           # installs into ~/.cache/voice-audio
~/.claude/skills/voice-audio/scripts/setup.sh --check   # verify
```

Set `VOICE_AUDIO_HOME` to install the toolchain elsewhere. `setup.sh` is safe to re-run; finished
parts are kept.

## Use

Ask your agent in plain words and hand it the script, for example:

- "Làm podcast 2 người từ kịch bản này, khoảng 5 phút, có nhạc nền nhẹ."
- "Đọc truyện này thành audio, giọng nữ."
- "Make an English voice-over for these slides, no music."
- "Narrate this in Japanese with a calm female voice."

The agent works in gates and waits for you at each one:

1. **Brief**: asks only what is missing (format, length, tone, relationship between speakers and
   listener, language, and whether you want background music and which track).
2. **Voices**: proposes the defaults; you can pick others.
3. **Prepared script**: your words with speaker labels, emotion and rhythm tags, pauses and
   phonetic spellings added. Any word it suggests adding (such as an interjection) is listed for
   you to accept or drop.
4. **30-second sample** to approve voice, pace and music level.
5. **Full render, mix, check**, then delivery.

## Output

- `out/<name>.m4a` and `.wav`, normalised to -16 LUFS (true peak -1.5 dBTP).
- The prepared script and its pronunciation table.
- `out/<name>.timing.json`: start and end of every line, for captions or a video edit.
- Music licence notes when a track is used.

Audio only: no video, images or captions.

## Script format at a glance

```text
## Opening
NỮ: Bạn có hay thức khuya không?
NAM: [chồng] Ừm, tuần nào cũng vài đêm.
NỮ: [nhanh] Thế à? Vậy mình nói chuyện này.
```

```text
language: en
style HOST: warm, relaxed late-night host
HOST: {tired, a soft sigh before the first word} I read every single one of them.
COHOST: [quick] {laughing, can't quite believe it} You did not.
```

Full syntax: `references/script-format.md`. Emotion words per language:
`references/voice-accessories.<lang>.md` (vi, en, de, ja, ko).

## Music

Background music is optional and decided per piece. Use your own track or one under a licence
that allows reuse (for example Pixabay Music); the agent records title, author, URL and licence.
See `references/mixing-and-music.md`.

## Layout

```text
SKILL.md            instructions the agent follows
references/         script format, delivery, voices, pronunciation, mixing, emotion dictionaries
scripts/            setup.sh, run.sh, render.py (VieNeu), render_qwen.py, mix.py, asr_check.py, prepare_reference.py
assets/voices/      bundled Vietnamese voice references
assets/templates/   example script, pronunciation table, music notes
```

## Licences of the engines

VieNeu-TTS and Qwen3-TTS are Apache-2.0. Check the terms of any voice you clone and any music
you use before publishing the result.
