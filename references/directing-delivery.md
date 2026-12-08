# Directing delivery

The script comes from the user. This skill decides how it is spoken: who says each line, with
what feeling, at what pace, with which pauses and pronunciations. It does not decide what is said.

## Preparing a given script

- **Keep the words.** Do not add, drop, reorder or rephrase content. What may change: speaker
  labels, leading tags, `{instructions}`, `style` lines, section markers, punctuation that sets
  breath and pitch (`,` `...` `?` `!`), splitting a long line, and phonetic spelling from
  `pronunciation.md`.
- **Accessory words are wording, and fewer is better.** A prefix or particle from the
  dictionaries changes what is said. Add one only where a person in that moment would really
  say it, at most one line in three or four across the piece, counting the ones already in the
  script; an interjection in every turn sounds stuffed and staged. Most of the feeling should
  come from tags or instructions and timing, not from extra words. Make each added word visible
  when showing the prepared script (for example, list them under it) so the user can accept or
  drop it.
- **Plain text in, labelled lines out.** Prose for one voice becomes paragraphs with
  `--narrator`; a dialogue given as a transcript or with names becomes `LABEL: text` lines. When
  who speaks a line is unclear, ask rather than guess.
- **Show the prepared script** and wait for approval before the sample render.

## Length

Estimate before rendering so the user is not surprised. VieNeu reads Vietnamese at about 230
syllables (words) per minute with normal pauses (`wc -w` on the spoken lines); add intro/outro
music (~10 s). With Qwen the pace follows the instructions: English dialogue with expressive,
unhurried instructions lands around 90-120 words per minute, brisk ones faster; Japanese and
Chinese run roughly 250-300 characters per minute. Take the real rate from the 30-second sample.
If the script will not fit the length the user wants, say so; shortening it is the user's call.

## Reading the piece first

Before directing any line, read the whole script and name what kind of piece it is, because that
sets the pace and the feeling every line starts from:

- **What it does for the listener:** explain, argue, comfort, entertain, tell a story, sell,
  teach, help them sleep.
- **Topic and register:** commentary on society or psychology, news, how-to, a personal story,
  fiction, a meditation.
- **Format and where it is heard:** a short social clip, a podcast, a video voice-over, a lesson,
  a bedtime story.

From that, set a baseline for the piece and write it as a comment at the top of the script
(`# piece: social psychology commentary, explains and keeps the listener thinking; pace:
conversational, keeps moving; feeling: engaged, curious, occasionally pointed`):

- **Pace:** how fast speech moves and how often it stops. A piece that explains or argues keeps
  moving like someone thinking out loud with a friend, and pauses before a point that should
  land, not after every sentence. Slow, long pauses and a soft voice belong to pieces that are
  meant to calm, to grief, or to a story's quiet moments.
- **Energy and range:** how much the feeling may swing. Commentary and explainers stay engaged
  and vary within a middle band; drama and storytelling may go from a whisper to a shout.

Each line's feeling then rides on this baseline: a reflective line in a brisk piece eases off a
little, it does not drop to a crawl. For Qwen, put the baseline pace and energy in every
speaker's `style` line, and use words that slow the voice (`slow`, `unhurried`, `soft`,
`breathy`, `trailing off`, `long pause`) only on the moments that call for them; a run of them
drags the whole piece. After the 30-second sample, compare its real rate (spoken words or
characters against its length in `timing.json`) with the baseline and the rates under *Length*;
if it drags or rushes, fix the `style` and the instructions before the full render.

## Reading the feeling of a line

Read each line in context, on top of the piece's baseline: what the speaker feels, why, how it changes inside the line, and how
it answers the previous turn. Delivery follows from that, not from keywords.

- **Vietnamese (VieNeu).** The model takes delivery from the words alone. A prefix at the start of
  a line (`voice-accessories.vi.md`) is split off and timed by its emotion row; an emotion tag
  (`[buồn]`, `[do dự]`…) sets the row when the prefix alone would be read wrong or there is no
  prefix. `[cười]` adds a soft laugh before the line. Use tags where the mood turns, not on every
  line.
- **Other languages (Qwen).** The `{instruction}` is the strongest lever. Use it on every line
  that carries a feeling and let plain informational lines ride on the speaker's `style`.
  - Specific beats generic: `{relieved, the tension leaves her voice halfway through}` over
    `{happy}`.
  - Personas in the `style` (age, warmth, register, how they sit in the conversation); moments in
    the line instruction. A character can change style when the story changes them.
  - Vary energy across the piece: a run of lines with the same instruction sounds as flat as no
    instruction. Build to the key moment, ease off after it.
  - Instruction and text tell the same story; punctuation and a dictionary interjection
    (`voice-accessories.<lang>.md`) shape prosody too.
  - Retake rather than over-specify: if one line comes out wrong, a few takes
    (`--redo N --takes 3`, then `--pick N=k`) often fix it before a longer instruction does.

  A few shapes that work, as illustrations rather than a menu:
  `{deadpan, dry, one beat of silence before the punchline}` ·
  `{whispering, conspiratorial, leaning in}` ·
  `{starts calm, voice tightens with frustration by the end}` ·
  `{nostalgic, smiling while remembering, slower than usual}`.

## Rhythm

- **Dialogue.** `[nhanh]` / `[quick]` where a reply comes straight back (a short reaction, an
  answer the speaker was waiting to give); `[chồng]` / `[overlap]` where the next speaker
  jumps in at the end of a turn (excitement, interruption). A few of each per episode; most turns
  keep the normal gap. Never overlay a listener's reaction on another speaker's line.
- **Sections** (`## ...`) where the topic changes give a slightly longer pause.
- **Storytelling.** `[nghỉ 1]` for dramatic beats; dialogue inside the story can go to character
  voices with their own labels.
- **Presentation voice-over.** One slide or idea per line, in slide order, so the timing JSON maps
  to slides.
- **Narration of a written text.** Parentheses, bullet lists and tables do not read aloud well:
  point them out and suggest a spoken form rather than rewriting silently.
