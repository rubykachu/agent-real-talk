# Installing agent-real-talk: instructions for the AI agent

You are an AI coding agent. Your user asked you to install the agent-real-talk skill from
https://github.com/rubykachu/agent-real-talk. Follow these steps in order. Talk to the user in
their own language. Ask one question at a time and wait for the answer; never download or install
anything the user has not agreed to.

## 1. Explain, then check the machine

Tell the user in two or three sentences what they are installing: a skill that turns a script
into audio that sounds like real people talking, running locally with open-source voice models.
Then check, without installing anything:

- operating system and CPU: on macOS, `sysctl -n hw.optional.arm64` prints `1` on Apple Silicon;
- free disk space on the home volume (`df -h ~`);
- whether `git`, `uv` and `ffmpeg` are on the PATH.

If `uv` or `ffmpeg` is missing, say which, and offer the install command (on macOS:
`brew install uv ffmpeg`). Run it only if the user agrees. Without them, stop and explain.

## 2. Get the skill

Find where your agent loads skills from. For Claude Code that is `~/.claude/skills/`; for another
agent, use its documented skills folder, and ask the user if you are not sure. Then:

```bash
git clone https://github.com/rubykachu/agent-real-talk.git <skills-folder>/agent-real-talk
```

If the folder already exists and is this repository, offer `git -C <folder> pull` instead.

## 3. Ask which parts to install, one question at a time

Sizes are approximate and include models downloaded on first use.

1. **Vietnamese voices (VieNeu-TTS)?** 27 Vietnamese voices including two bundled cloned voices;
   runs on the CPU of any recent computer. About 1.5 GB. Part name: `vieneu`.
2. **Other languages (Qwen3-TTS)?** English, Chinese, Japanese, Korean, German, French, Spanish,
   Portuguese, Italian and Russian, 9 speakers directed by emotion instructions. Needs macOS on
   Apple Silicon; about 4.6 GB, most of it a single model download. Part name: `qwen`.
   On any other machine, do not ask: tell the user this part is not available there.

   At least one of the two is needed. If the user declines both, explain that and ask again.
3. **Automatic check of finished audio?** Speech recognition compares the audio with the script
   and points at lines that were misread. Recommended. About 0.7 GB. Part name: `asr`.
4. Only if the user chose Vietnamese: **cloning voices from recordings that have background
   music?** Separates the voice from the music before cloning. Not needed to clone from a clean
   recording or to use the bundled voices. About 0.6 GB. Part name: `clone`.

Sum up the choice and the total size, and confirm before going on.

## 4. Install

Run, with the chosen parts joined by commas:

```bash
<skills-folder>/agent-real-talk/scripts/setup.sh --only <parts>
```

For example `--only vieneu,asr` or `--only vieneu,qwen,asr,clone`. It installs into
`~/.cache/agent-real-talk` (set `REAL_TALK_HOME` to choose another folder) and is safe to re-run:
finished parts are kept. The Qwen model download can take a while; tell the user it is in
progress rather than going silent. If a step fails, show the user the last lines of the output
and the command, and do not work around it by changing system settings.

## 5. Verify

```bash
<skills-folder>/agent-real-talk/scripts/setup.sh --check
```

Every chosen part must say `ok`; parts the user did not choose say `missing`, which is expected.
Offer a 5-second test: write a one-line script and render it with
`scripts/run.sh render <file> --voices NAM=male-warm --out <tmp dir>` (Vietnamese) or with a
`language: en` line and `--voices HOST=ryan` (other languages). Delete the test files afterwards.

## 6. Hand over

Tell the user it is ready and how to use it: give the agent a script and say what they want, for
example "make a two-host podcast from this script with soft background music" or "read this story
as audio with a female voice". Point them to the samples in the README to hear what it does.

## Removing it later

Delete `<skills-folder>/agent-real-talk` and `~/.cache/agent-real-talk`. The models live in
`~/.cache/huggingface/hub` (folders named after `pnnbao-ump/VieNeu-TTS`, `OpenMOSS-Team/MOSS-Audio-Tokenizer`,
`Qwen/Qwen3-TTS`, `Systran/faster-whisper`) and `~/.cache/torch/hub/checkpoints` (demucs);
delete those only if nothing else uses them.
