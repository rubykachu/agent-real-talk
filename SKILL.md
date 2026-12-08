---
name: agent-real-talk
description: Turn a script into audio that sounds like real people talking - podcasts (solo or two hosts), storytelling, voice-over, narration, audio lessons - with local open-source TTS. Vietnamese via VieNeu-TTS (bundled cloned voices or presets); English, Chinese, Japanese, Korean, German, French, Spanish, Portuguese, Italian, Russian via Qwen3-TTS CustomVoice (preset speakers directed by free-form emotion instructions). Natural turn-taking, music bed, loudness-normalised m4a/wav, per-line timing JSON. Confirm-first: brief, script, 30 s sample, render, mix, QA. Use whenever the user wants spoken audio from a text or script in one of these languages (a podcast, a story read aloud, a voice-over, narration, a cloned voice), even without naming a tool - e.g. "làm podcast 2 người", "đọc bài này thành audio", "narrate this in Japanese". Voice only; for video or captions hand the timing JSON to a video skill.
---

# Agent Real Talk

Turn a script the user provides into finished audio: directed for delivery (who speaks, feeling,
pace, pauses, pronunciation), rendered locally, level-matched, mixed with optional music, and
checked by speech recognition. The content of the script is the user's; this skill does not
write or rewrite it. Output is audio plus a timing JSON; no video, images or captions.

| Script language | Engine | Voices | Delivery comes from |
| :--- | :--- | :--- | :--- |
| Vietnamese (default) | VieNeu-TTS, ONNX on CPU | bundled clones, presets, new clones | words, punctuation, prefix splitting by emotion row |
| English, Chinese, Japanese, Korean, German, French, Spanish, Portuguese, Italian, Russian | Qwen3-TTS CustomVoice 1.7B, mlx on Apple Silicon | 9 preset speakers, default `ryan` + `vivian` | words plus a free-form instruction per line and per speaker |

The script's `language:` line (or `--language`) picks the engine; `scripts/run.sh render`
routes it. Both engines write the same build layout, so mixing, QA and the timing JSON are the
same. Vietnamese is not supported by Qwen, and one script uses one engine.

Scripts live in `scripts/` and run through `scripts/run.sh <name>`, which picks the right Python
env. Paths below are relative to this skill's folder. Installing the engines is the user's
step: if `run.sh` reports a missing env, tell the user which part is missing and point them to
the README's Install section, rather than running `setup.sh` yourself (it downloads gigabytes).

## Workflow (confirm at each gate)

Do not run ahead: each gate costs the user a listen, and a wrong voice or tone found after a full
render wastes the whole render.

1. **Brief.** Read the script first and propose what kind of piece it is (what it does for the
   listener, its topic and register) and the pace and feeling that suit it, with a short reason
   (`references/directing-delivery.md`, *Reading the piece first*); the user confirms or
   corrects this, since every line is directed from it. Then ask, in the same message, only what
   is missing: purpose and audience; format (solo narration, two-host dialogue, storytelling, presentation voice-over);
   target length; tone; relationship between speakers and listener (decides polite vs casual
   delivery and accessory words, see step 3); language (decides the engine); background music:
   propose what fits the use (a soft bed for a podcast or a story, usually none for voice-over
   that a video or slides will carry, or for a lesson where words must stay clear) and let the
   user decide, along with the track (theirs, or a free source chosen for this piece's content,
   `references/mixing-and-music.md`).
   If `~/.config/agent-real-talk/taste.md` exists, read it and ask whether the piece is for one
   of the channels saved there.
2. **Voices.** For a channel saved in the taste file, propose its voices, `style` lines and
   delivery as the starting point and say they come from there; the user can change them.
   Otherwise: Vietnamese: default to the bundled clones (`male-warm`, `female`); offer the
   VieNeu presets or a new clone (`scripts/prepare_reference.py`) when the user wants another
   voice. Other languages: default to `ryan` and `vivian`, and offer the other speakers when a character calls for it or a native accent matters
   (`references/voices.md` lists all of them with gender and native language).
3. **Prepare the script for reading.** Keep its words; put it in the format of
   `references/script-format.md` and direct it following `references/directing-delivery.md`:
   speaker labels, emotion and rhythm tags, pauses, length estimate. Accessory words come from
   `references/voice-accessories.vi.md` by the line's emotion and the relationship (*Lịch sự* for
   elders and customers, *Thân mật* for peers): at most one prefix, followed by `,` or `...`,
   and at most one suffix per line, on a minority of lines; any you add are shown to the user.
   For another language, start the script with `language: <code>`, use that language's
   dictionary and the shared rules in `references/voice-accessories-languages.md` (the word goes
   in the text, the feeling in the line's `{instruction}`), and give each speaker a `style`.
   Apply `references/pronunciation.md` and keep a per-project pronunciation table. Write to the
   criteria in `references/script-review.md`, then have the directed script reviewed against the
   original as that file describes (a separate subagent where possible) and apply what holds up.
   Show the prepared script with the review and wait for approval.
4. **30-second sample.** Render the first ~30 s and mix it (with the chosen music, if any):
   ```bash
   scripts/run.sh render script.md --voices "NAM=male-warm,NỮ=female" --out build --max-seconds 30
   scripts/run.sh render episode-en.md --voices "HOST=ryan,COHOST=vivian" --out build --max-seconds 30
   scripts/run.sh mix build --out out/sample-30s --music music/track.mp3
   ```
   Check its pace against the one agreed in the brief (rate from `build/timing.json`), fix
   the direction if it drags or rushes, then send `out/sample-30s.m4a` and wait for approval
   of voice, pace, music level. With Qwen,
   breaths and other small sounds differ from voice to voice, so with the sample offer to
   render the same excerpt with two or three other fitting voices (native speakers of the
   language first, then the character's gender and age) and let the user choose by ear. Render
   each into its own `--out` folder, asking about parallel runs as below.
5. **Full render.** Same command without `--max-seconds`; clips already rendered are reused,
   so a later fix touches only its own lines (step 8).
6. **Mix.** `scripts/run.sh mix build --out out/<name> --music <file> [--music-start S] [--stems]`.
   Targets and music sourcing: `references/mixing-and-music.md`.
7. **QA.** `scripts/run.sh asr_check out/<name>.wav --script script.md --labels NAM,NỮ --model medium`
   (language taken from the script; lines in a second language are checked one by one) and read
   `references/mixing-and-music.md` (QA section). Check the loudness line `mix.py` prints.
8. **Fix single lines.** After the user listens, ask which lines to change. For each, change only
   that line's tags, instruction or phonetic spelling, show the change, and re-render: changed
   lines re-render, every other clip is reused. When the delivery missed rather than the words
   (a breath that did not come out, a flat line), make a few takes and let the user pick:
   ```bash
   scripts/run.sh render script.md --voices ANNA=ono_anna --out build --redo 3 --takes 3
   # play build/clips/0003_main.take1.wav ... take3.wav; take 1 is in use (a Vietnamese line
   # that opens with an accessory word also has 0003_opener.takeN.wav: take N picks both)
   scripts/run.sh render script.md --voices ANNA=ono_anna --out build --pick 3=2
   ```
   `--redo 4,9` alone forces a new take of a garbled line. Then mix again (step 6) and, when
   words or spellings changed, re-run the QA check (step 7); repeat until the user is happy.
9. **Deliver.** `out/<name>.m4a` and `.wav`, the prepared script, the pronunciation table, music
   licence notes (`assets/templates/music-notes.md`), and `out/<name>.timing.json` if a video will follow.
10. **Save the taste.** Once the user has approved the finished piece, ask whether they want this
    style kept for next time and for which channel or series (audio channels usually keep one
    tone). If yes, add or update that channel's entry in `~/.config/agent-real-talk/taste.md`
    (layout in `assets/templates/taste.md`; create the folder if needed): voices per language,
    `style` lines, two or three instructions that worked (breaths especially), pace and timing
    habits, the kind of music and its level (not one track to reuse for every piece), and what
    the user turned down. Show the entry before writing;
    one file for all channels, edited in place, never overwritten.

## Render time

VieNeu: the first voice enrolment of a session
can take a minute; synthesis runs at about 0.2-0.3x real time on CPU (a 10-minute episode in
2-3 minutes). Qwen: the model loads in several seconds to half a minute and synthesis takes roughly
1.3-3 s per second of audio depending on the machine and its load (a 10-minute episode in
roughly 15-30 minutes), so render the 30-second sample first.
When there is more than one render to run (several scripts, or a Vietnamese and a
foreign-language part), ask the user whether to run them in parallel, recommending parallel
because it is faster; the choice is theirs. If lines then come out stumbling or distorted
(QA or the user's ear catches it), suggest one render at a time instead: how much a machine can
take depends on the machine.

## Scripts

| Script | Env | Does |
| :--- | :--- | :--- |
| `render.py` | VieNeu | script -> per-line clips (`build/clips/`), seeded placement (`build/timing.json`), cache by text+voice; hands non-Vietnamese scripts to `render_qwen.py` |
| `render_qwen.py` | Qwen | same output for other languages: Qwen3-TTS speakers, per-line instructions, no post-processing |
| `mix.py` | VieNeu | clips -> voice track, music bed with ducking and intro/outro, -16 LUFS / -1.5 dBTP wav + m4a, final timing JSON, optional per-speaker stems |
| `asr_check.py` | ASR | faster-whisper transcript in the script's language, word diff against the script, per-line check of second-language lines, which prefixes were heard |
| `prepare_reference.py` | VieNeu (+demucs) | file or URL -> optional vocal separation -> cleanest single-speaker 5-10 s window -> wav |
| `run.sh` | - | runs a script with its env |

Each script has `--help` with examples.

## Rules that matter most

- **Natural conversation.** Emotion and hesitation words that belong to the speaker's own line
  ("à", "ừ", "ừm", "ờ", "à há", "khoan đã", "đúng rồi", "thế à", a soft `[cười]`; "Wait,",
  "Um...", "えっ、") are kept: they make it sound human. In Vietnamese a prefix that opens a line
  is rendered as its own clip, barely softer (about -2 dB) with a short pause, except
  alarm and calling prefixes, which stay at full level. Other languages are read in one take
  and the model shapes the prefix from the instruction. Never add backchannel interjections
  from the listener on top of the other speaker's line; they sound staged. The parser rejects
  `[X chen: ...]` markers for that reason.
- **Direct, don't template (Qwen).** The instruction is free-form: write what this speaker feels
  in this moment and how it sounds, varied across the piece, from the line's meaning. Choose
  speakers per character. The model takes it from there; no tempo or gain is added afterwards.
- **Turn timing** (both engines). Gaps vary: quick replies 60-120 ms (`[nhanh]` / `[quick]`),
  normal 250-450 ms, section change +0.6 s, and an occasional overlap of 100-300 ms only at a turn
  boundary (`[chồng]` / `[overlap]`, the next speaker starting a beat early). Use overlaps and
  quick replies sparingly, a few per episode.
- **The words are the user's.** Delivery, rhythm and pronunciation are this skill's job; a
  change to what is said (an added accessory word, a spoken form for a table) is shown to the
  user, never made silently.
- **Music.** Only user-provided tracks or tracks under a licence that allows this use, with title,
  author, URL and licence recorded. Never copyrighted commercial music.
- **Captions** (in a later video step) use normal spelling, never the phonetic spelling written
  for the TTS: take the `display` field of the timing JSON (tags and instructions removed,
  prefix kept) and map phonetic forms back with the project's pronunciation table
  ("ây pi ai" -> "API").
