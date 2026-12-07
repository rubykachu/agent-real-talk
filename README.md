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

Click ▶ to play in the browser, or open the [samples page](https://rubykachu.github.io/agent-real-talk/samples/) to play everything in place.

### What the skill adds

Two hosts, one short exchange, in every supported language. *Plain input* is the script as
people usually write it, plain sentences with no feeling, read as it is. *Directed* is the same
exchange after agent-real-talk prepared it: a few emotion words where a person would say them,
emotion tags (Vietnamese) or a delivery instruction per line (other languages), turn timing with
quick replies and an overlap, a music bed that steps back under speech, and loudness set for
listening. Same engine, same voices.

| Language | Voices | Plain input | Directed | Scripts |
| :--- | :--- | :---: | :---: | :--- |
| English | `ryan` (HOST), `vivian` (GUEST) | [▶ 23 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.en.before.mp3) | [▶ 36 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.en.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.en.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.en.md) |
| Japanese | `ono_anna` (HOST), `ryan` (GUEST) | [▶ 26 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.ja.before.mp3) | [▶ 37 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.ja.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.ja.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.ja.md) |
| Vietnamese | `male-warm` (NAM), `female` (NỮ) | [▶ 17 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.vi.before.mp3) | [▶ 27 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.vi.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.vi.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.vi.md) |
| German | `ryan` (HOST), `vivian` (GUEST) | [▶ 28 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.de.before.mp3) | [▶ 40 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.de.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.de.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.de.md) |
| Korean | `sohee` (HOST), `ryan` (GUEST) | [▶ 23 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.ko.before.mp3) | [▶ 37 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.ko.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.ko.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.ko.md) |
| Chinese | `vivian` (HOST), `dylan` (GUEST) | [▶ 17 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.zh.before.mp3) | [▶ 30 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.zh.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.zh.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.zh.md) |
| French | `ryan` (HOST), `vivian` (GUEST) | [▶ 32 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.fr.before.mp3) | [▶ 38 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.fr.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.fr.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.fr.md) |
| Spanish | `ryan` (HOST), `vivian` (GUEST) | [▶ 33 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.es.before.mp3) | [▶ 47 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.es.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.es.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.es.md) |
| Portuguese | `ryan` (HOST), `vivian` (GUEST) | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.pt.before.mp3) | [▶ 38 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.pt.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.pt.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.pt.md) |
| Italian | `ryan` (HOST), `vivian` (GUEST) | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.it.before.mp3) | [▶ 37 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.it.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.it.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.it.md) |
| Russian | `ryan` (HOST), `vivian` (GUEST) | [▶ 24 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.ru.before.mp3) | [▶ 37 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/podcast.ru.after.mp3) | [plain](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.ru.input.md) · [directed](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/podcast.ru.md) |

### Formats

| Format | Voices | Music | Listen | Script |
| :--- | :--- | :---: | :---: | :--- |
| Presentation voice-over (English) | `ryan` | none | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/voiceover.en.mp3) | [voiceover.en.md](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/voiceover.en.md) |
| Storytelling (Vietnamese) | `male-warm` (narrator), `female` (child) | yes | [▶ 25 s](https://rubykachu.github.io/agent-real-talk/samples/showcase/story.vi.mp3) | [story.vi.md](https://github.com/rubykachu/agent-real-talk/blob/main/samples/showcase/story.vi.md) |

Background music in these samples: "Lofi Background" by BLESKSOUND
([Pixabay](https://pixabay.com/music/lofi-lofi-background-643152/), Pixabay Content License).

### Every voice

Each voice reads the same passage (21-32 s): nine lines, each with a different emotion, so you can
judge both the emotions and how steady the voice stays. The Qwen speakers read
it in English with a delivery instruction per line ([script.en.md](https://github.com/rubykachu/agent-real-talk/blob/main/samples/script.en.md)); the
Vietnamese voices read it in Vietnamese ([script.vi.md](https://github.com/rubykachu/agent-real-talk/blob/main/samples/script.vi.md)).

<details><summary>Lines read</summary>

1. *Surprise*: Oh, the weather's this nice today?
2. *Agree*: Yeah, it really is a lovely day, isn't it.
3. *Polite*: Yes, I think it's a beautiful day too.
4. *Hesitant*: Um... maybe we could go for a walk?
5. *Topic shift*: By the way, are you free this afternoon?
6. *Sad*: What a shame, I have to work late again.
7. *Annoyed*: Ugh, another last-minute meeting, seriously.
8. *Alarm*: Oh no! I forgot my keys!
9. *Calling*: Hey, wait for me!

1. *Surprise*: Ơ, hôm nay trời đẹp thế cơ à?
2. *Agree*: Ừ, đúng là một ngày đẹp trời nhỉ.
3. *Polite*: Dạ, cháu cũng thấy hôm nay trời đẹp lắm ạ.
4. *Hesitant*: Ừm... hay là mình ra ngoài đi dạo nhỉ?
5. *Topic shift*: Mà này, chiều nay bạn có rảnh không?
6. *Sad*: Tiếc quá, chiều nay mình lại phải làm thêm rồi.
7. *Annoyed*: Hừ, lại họp đột xuất nữa cơ đấy.
8. *Alarm*: Chết rồi! Mình quên mang chìa khóa mất thôi.
9. *Calling*: Này, đợi mình với nhé!

</details>

#### English, Japanese, German and 7 more languages (Qwen3-TTS CustomVoice)

| Voice | Description | Sample |
| :--- | :--- | :---: |
| `ryan` | male · English · dynamic | [▶ 32 s](https://rubykachu.github.io/agent-real-talk/samples/en/ryan.mp3) |
| `aiden` | male · American English · sunny | [▶ 25 s](https://rubykachu.github.io/agent-real-talk/samples/en/aiden.mp3) |
| `ono_anna` | female · Japanese · playful, light | [▶ 27 s](https://rubykachu.github.io/agent-real-talk/samples/en/ono-anna.mp3) |
| `vivian` | female · Chinese · bright, young | [▶ 31 s](https://rubykachu.github.io/agent-real-talk/samples/en/vivian.mp3) |
| `sohee` | female · Korean · warm | [▶ 32 s](https://rubykachu.github.io/agent-real-talk/samples/en/sohee.mp3) |
| `serena` | female · Chinese · warm, gentle | [▶ 29 s](https://rubykachu.github.io/agent-real-talk/samples/en/serena.mp3) |
| `uncle_fu` | male · Chinese · low, mellow | [▶ 31 s](https://rubykachu.github.io/agent-real-talk/samples/en/uncle-fu.mp3) |
| `dylan` | male · Beijing Chinese · youthful | [▶ 29 s](https://rubykachu.github.io/agent-real-talk/samples/en/dylan.mp3) |
| `eric` | male · Sichuan Chinese · lively, husky | [▶ 32 s](https://rubykachu.github.io/agent-real-talk/samples/en/eric.mp3) |

#### Vietnamese (VieNeu-TTS)

| Voice | Description | Sample |
| :--- | :--- | :---: |
| `male-warm` | bundled clone · male · warm, deep | [▶ 21 s](https://rubykachu.github.io/agent-real-talk/samples/vi/male-warm.mp3) |
| `female` | bundled clone · female · clear, lively | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/vi/female.mp3) |
| `preset:Adam bựa` | preset · male · Northern · natural | [▶ 24 s](https://rubykachu.github.io/agent-real-talk/samples/vi/adam-bua.mp3) |
| `preset:Trúc Ly` | preset · female · Northern · natural | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/vi/truc-ly.mp3) |
| `preset:Thiện Minh` | preset · male · Northern · storytelling | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/vi/thien-minh.mp3) |
| `preset:Mai Anh` | preset · female · Northern · news | [▶ 24 s](https://rubykachu.github.io/agent-real-talk/samples/vi/mai-anh.mp3) |
| `preset:Hải Đăng` | preset · male · Northern · natural | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/vi/hai-dang.mp3) |
| `preset:Thùy Dung` | preset · female · Southern · news | [▶ 21 s](https://rubykachu.github.io/agent-real-talk/samples/vi/thuy-dung.mp3) |
| `preset:Thiền Tâm Đức` | preset · male · Northern · storytelling | [▶ 26 s](https://rubykachu.github.io/agent-real-talk/samples/vi/thien-tam-duc.mp3) |
| `preset:Ngọc Huyền` | preset · female · Northern · natural | [▶ 21 s](https://rubykachu.github.io/agent-real-talk/samples/vi/ngoc-huyen.mp3) |
| `preset:Quang Sơn` | preset · male · Central · natural | [▶ 23 s](https://rubykachu.github.io/agent-real-talk/samples/vi/quang-son.mp3) |
| `preset:Ngọc Trân` | preset · female · Central · natural | [▶ 25 s](https://rubykachu.github.io/agent-real-talk/samples/vi/ngoc-tran.mp3) |
| `preset:Minh Đức` | preset · male · Northern · news | [▶ 25 s](https://rubykachu.github.io/agent-real-talk/samples/vi/minh-duc.mp3) |
| `preset:Phạm Tuyên` | preset · male · Northern · natural | [▶ 23 s](https://rubykachu.github.io/agent-real-talk/samples/vi/pham-tuyen.mp3) |
| `preset:Thái Sơn` | preset · male · Southern · storytelling | [▶ 24 s](https://rubykachu.github.io/agent-real-talk/samples/vi/thai-son.mp3) |
| `preset:Xuân Vĩnh` | preset · male · Northern · natural | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/vi/xuan-vinh.mp3) |
| `preset:Thanh Bình` | preset · male · Northern · storytelling | [▶ 24 s](https://rubykachu.github.io/agent-real-talk/samples/vi/thanh-binh.mp3) |
| `preset:Ngọc Linh` | preset · female · Northern · storytelling | [▶ 24 s](https://rubykachu.github.io/agent-real-talk/samples/vi/ngoc-linh.mp3) |
| `preset:Đoan Trang` | preset · female · Northern · natural | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/vi/doan-trang.mp3) |
| `preset:Thục Đoan` | preset · female · Southern · storytelling | [▶ 23 s](https://rubykachu.github.io/agent-real-talk/samples/vi/thuc-doan.mp3) |
| `preset:Minh Triết` | preset · male · Southern · news | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/vi/minh-triet.mp3) |
| `preset:Mỹ Duyên` | preset · female · Southern · story reading | [▶ 29 s](https://rubykachu.github.io/agent-real-talk/samples/vi/my-duyen.mp3) |
| `preset:Quỳnh Anh` | preset · female · Northern · story reading | [▶ 24 s](https://rubykachu.github.io/agent-real-talk/samples/vi/quynh-anh.mp3) |
| `preset:Đức Trí` | preset · male · Southern · story reading | [▶ 28 s](https://rubykachu.github.io/agent-real-talk/samples/vi/duc-tri.mp3) |
| `preset:Kim Thanh` | preset · female · Southern · story reading | [▶ 29 s](https://rubykachu.github.io/agent-real-talk/samples/vi/kim-thanh.mp3) |
| `preset:Adam` | preset · male · Southern · natural | [▶ 23 s](https://rubykachu.github.io/agent-real-talk/samples/vi/adam.mp3) |
| `preset:Quốc Tuấn` | preset · male · Northern · natural | [▶ 22 s](https://rubykachu.github.io/agent-real-talk/samples/vi/quoc-tuan.mp3) |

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

## Under the hood

| Language | Engine | Voices |
| :--- | :--- | :--- |
| English, Japanese, German, Korean, Chinese, French, Spanish, Portuguese, Italian, Russian | [Qwen3-TTS CustomVoice 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice) via mlx (Apple Silicon) | 9 speakers, each line directed by a free-form emotion instruction |
| Vietnamese | [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) (CPU) | 2 bundled clones, 25 presets, or your own clone |

Both engines are Apache-2.0. Check the terms of any voice you clone and any music you use before
publishing the result.
