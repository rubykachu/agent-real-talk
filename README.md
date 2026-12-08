# agent-real-talk

**Hand your agent a script. Get back audio that sounds like real people talking.**

Text-to-speech engines read sentences; they do not hold a conversation. agent-real-talk is the
voice director and sound engineer on top of them: it gives each line its feeling, times the
turns like people who are listening to each other, and delivers a finished, publish-ready file.
It runs on your own machine.

## What you get

- **A conversation, not a machine reading lines.** Interjections, hesitation, quick comebacks,
  a reply that starts just before the other person finishes. Hear the difference below: same
  script, same voices, plain TTS against agent-real-talk.
- **A file you can publish as it is.** Music bed that steps back when people speak, loudness set
  for podcasts and social platforms, m4a and wav.
- **Private and free to run.** Everything is generated locally with open-source models: your
  script never leaves your machine, and there is no per-character bill.
- **Eleven languages.** English, Japanese, Vietnamese, German, Korean, Chinese, French, Spanish,
  Portuguese, Italian and Russian, with 9 multilingual speakers and 27 Vietnamese voices.
- **Your own voice.** Clone a new Vietnamese voice from a 5-10 second recording.
- **No wasted renders.** You approve the directed script and a 30-second sample before the full
  piece is made, and every finished file is checked against the script by speech recognition.
- **Ready for video.** A timing file with every line's start and end, for captions and editing.

Your words stay yours: the agent directs how the script is spoken and never rewrites what it says
without showing you.

## Listen

Click ▶ to play in the browser.

### What the skill adds

Two hosts, one short exchange. *Plain input* is the script as people usually write it, plain
sentences with no feeling, read as it is. *Directed* is the same exchange after agent-real-talk
prepared it: a few emotion words where a person would say them, emotion tags (Vietnamese) or a
delivery instruction per line (other languages), turn timing with quick replies and an overlap,
a music bed that steps back under speech, and loudness set for listening. Same engine, same voices.

| Language | Voices | Plain input | Directed | Scripts |
| :--- | :--- | :---: | :---: | :--- |
| English | `ryan` (HOST), `vivian` (GUEST) | [▶ 23 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.en.before.mp3) | [▶ 36 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.en.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.en.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.en.md) |
| Japanese | `ono_anna` (HOST), `ryan` (GUEST) | [▶ 26 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.ja.before.mp3) | [▶ 37 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.ja.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.ja.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.ja.md) |
| Vietnamese | `male-warm` (NAM), `female` (NỮ) | [▶ 17 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.vi.before.mp3) | [▶ 27 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.vi.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.vi.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.vi.md) |

### Formats

| Format | Voices | Music | Listen | Script |
| :--- | :--- | :---: | :---: | :--- |
| Presentation voice-over (English) | `ryan` | none | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/voiceover.en.mp3) | [voiceover.en.md](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/voiceover.en.md) |
| Storytelling (Vietnamese) | `male-warm` (narrator), `female` (child) | yes | [▶ 25 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/story.vi.mp3) | [story.vi.md](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/story.vi.md) |

Background music in these samples: "Lofi Background" by BLESKSOUND
([Pixabay](https://pixabay.com/music/lofi-lofi-background-643152/), Pixabay Content License).

### More

**[Open the samples page](https://rubykachu.github.io/agent-real-talk/samples/)** for the same exchange in German, Korean, Chinese, French, Spanish, Portuguese, Italian
and Russian, an emotional monologue with breaths in Japanese, Chinese and Korean (the prompt it was made from included), and for every voice (9 Qwen speakers, 27 Vietnamese voices) reading
a nine-emotion passage.

## Install

Paste this into your coding agent (Claude Code, Cursor, Codex…):

```text
Install the agent-real-talk skill by following
https://raw.githubusercontent.com/rubykachu/agent-real-talk/main/llm_install.md
```

The agent checks your machine, then asks one question at a time which parts you want: Vietnamese
voices (VieNeu-TTS, about 1.5 GB), other languages (Qwen3-TTS, Apple Silicon, about 4.6 GB), the
automatic audio check, and voice cloning from recordings with music. Nothing is downloaded
without your yes.

<details><summary>Manual install</summary>

Needs [`uv`](https://docs.astral.sh/uv/), `ffmpeg` and `git`; the other languages need macOS on
Apple Silicon.

```bash
git clone https://github.com/rubykachu/agent-real-talk.git ~/.claude/skills/agent-real-talk
~/.claude/skills/agent-real-talk/scripts/setup.sh --only vieneu,qwen,asr,clone   # pick parts
~/.claude/skills/agent-real-talk/scripts/setup.sh --check
```

Installs into `~/.cache/agent-real-talk` (`REAL_TALK_HOME` to change); re-running keeps what is
done.

</details>

## Use

Ask your agent in plain words and give it the script:

- "Làm podcast 2 người từ kịch bản này, có nhạc nền nhẹ."
- "Đọc truyện này thành audio, giọng nữ."
- "Make an English voice-over for these slides, no music."
- "Narrate this in Japanese with a calm female voice."

The agent asks only what is missing, shows you the directed script, plays you a 30-second sample,
then renders, mixes and checks the full piece. Script syntax: `references/script-format.md`.

### Run it yourself

Write a script file. One line per turn, `LABEL: text`; labels are names you choose.

Other languages (Qwen): a `language:` line, an optional `style` line per speaker, and a delivery
instruction in `{...}` at the start of each line.

```text
language: ja
style ANNA: young woman, shy and flustered, close to the microphone
ANNA: {sharp audible gasp, a quick inhale before speaking} えっ…ちょっと待って！
ANNA: [quick] {flustered, voice rising} 急にそんなこと言われても、困るよ…！
```

Vietnamese (VieNeu): no `language:` line; emotion tags in square brackets such as `[buồn]`, `[cười]`.

```text
NỮ: Sáng nay bạn dậy lúc mấy giờ thế?
NAM: [nhanh] Năm giờ. Tôi đang tập dậy sớm.
```

Timing tags work in both: `[quick]` / `[nhanh]` comes in right after the previous line, `[overlap]` / `[chồng]`
talks over its end. Then render, mix and, optionally, check:

```bash
RT=~/.claude/skills/agent-real-talk/scripts/run.sh   # where you installed the skill; run from your own folder

# 1. one clip per line plus a timing plan
$RT render my-script.md --voices ANNA=ono_anna --out build
#    Vietnamese: --voices NAM=male-warm,NỮ=female   or   --voices GIỌNG=preset:"Thiện Minh"
#    --max-seconds 30 renders only the first 30 s, for a quick listen

# 2. the finished file: out/episode.wav and .m4a at -16 LUFS (drop --music for voice only)
$RT mix build --out out/episode --music my-music.mp3

# 3. speech recognition compares the audio with the script and lists the lines to listen to
$RT asr_check out/episode.wav --script my-script.md --labels ANNA

# a line you don't like: change its {...} or tag and render again; only that line is re-made, then mix again
# or make 3 takes of line 2, listen to build/clips/0002_main.take1.wav ... take3.wav, and keep one
$RT render my-script.md --voices ANNA=ono_anna --out build --redo 2 --takes 3
$RT render my-script.md --voices ANNA=ono_anna --out build --pick 2=3
```

Every voice name is on the [samples page](https://rubykachu.github.io/agent-real-talk/samples/);
each command explains its options with `--help`.

## Under the hood

| Language | Engine | Voices |
| :--- | :--- | :--- |
| English, Japanese, German, Korean, Chinese, French, Spanish, Portuguese, Italian, Russian | [Qwen3-TTS CustomVoice 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice) via mlx (Apple Silicon) | 9 speakers, each line directed by a free-form emotion instruction |
| Vietnamese | [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) (CPU) | 2 bundled clones, 25 presets, or your own clone |

Both engines are Apache-2.0. Check the terms of any voice you clone and any music you use before
publishing the result.
