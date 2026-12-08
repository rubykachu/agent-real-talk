# Voice accessories across languages

One dictionary per language, same nine-emotion layout, so a script written in any of them
follows the same rules:

| Language | Dictionary |
| :--- | :--- |
| Vietnamese | `voice-accessories.vi.md` |
| American English | `voice-accessories.en.md` |
| German | `voice-accessories.de.md` |
| Japanese | `voice-accessories.ja.md` |
| Korean | `voice-accessories.ko.md` |

The emotion column keeps the same Vietnamese row names in every file, so the rows line up
across languages. A language without its own file (Chinese, French, Spanish…) follows the same
rules with the interjections and particles a native speaker would use.

## Words in the text, feeling in the instruction

Vietnamese is rendered by VieNeu, which takes its delivery from the words alone: there the
prefix is split off and timed by emotion row (`voice-accessories.vi.md`). Every other language is
rendered by Qwen3-TTS, which reads the whole line in one take and follows a free-form delivery
instruction (`{...}`, see `script-format.md`). For those scripts:

- **The dictionary word goes in the text**, where the speaker would say it: `Wait, seriously?`,
  `えっ、本当？`, `Na ja, ...`. It is part of what is said and carries the rhythm.
- **The feeling goes in the instruction**, described the way a director talks to an actor:
  what the speaker feels, how it moves through the line, pace, breath, laugh, volume. The
  row's *TTS Delivery* hint is a starting point, not a template: `{caught off guard, the
  "wait" jumps up, then a laugh breaks through}` says more than `{surprised}`.
- **Match them.** A sad prefix with a cheerful instruction, or an instruction asking for a
  sigh the text then also spells out, sounds confused. Sounds that are not words (sighs,
  laughs, a sharp breath) belong only in the instruction.
- **Cue tags from other tools** (`[gasp]`, `[sigh]`, `[whisper]`, `[laughs]`… as other TTS
  services use them) are not read by Qwen. Treat each cue as a point where the delivery
  changes: start a new line there, keep the words as they are, and turn the cue into that
  line's instruction. Show the user how the cues were mapped.
- **Breath and other non-word sounds** come out only when the instruction says what happens and
  where: `{a quick inhale through the mouth before speaking}`, `{a long shaky exhale on "あぁ"}`,
  not just `{breathless}`. A `style` line that puts the voice close to the microphone helps.
  They are still hit or miss and often faint; if one matters, render a few voices and let the
  user pick by ear.
- The VieNeu emotion tags (`[buồn]`, `[do dự]`…), `[cười]` and the prefix splitting do nothing
  for these languages; the renderer warns when it sees them.

## Shared rules

1. **Position.** At most one prefix at the start of a line, the main content, at most one suffix
   at the end. German modal particles are the exception: they sit inside the clause (see its file).
2. **Punctuation after the prefix.** Always a comma or an ellipsis right after the prefix so the
   voice takes a breath: `,` / `...` in Latin-script languages, `、` / `…` in Japanese, `,` / `...`
   in Korean. Use `...` after hesitation words and `?` after surprise tags (`right?`, `oder?`,
   `の？`, `진짜?`); multilingual voices read these as a pause and a rising pitch.
3. **Formality flag.** Decide `casual | polite` for each speaker in the brief and note it in a
   comment at the top of the script (`# tone HOST: casual`). In `polite` lines never use the words each dictionary's Notes mark
   as casual (rough calls, slang, plain-form endings). This matters most in Japanese (です/ます vs
   plain), Korean (`-요` vs plain) and German (`Sie` vs `du`); Vietnamese uses its Lịch sự /
   Thân mật rows. For Qwen voices the register can also go in the speaker's `style` line
   (`polite, attentive to a customer`), so the delivery matches the wording.
4. **Density.** At most one line in three or four carries an accessory, counting those already
   in the script. A word that does not match the
   line's feeling, the speaker's gender or age, or the relationship sounds worse than none.
5. **Spoken text only.** Romanisation, translations and notes stay in the dictionary; the
   script line holds only what the voice should say.
6. **Native review.** Accessories are where a non-native script sounds wrong first: when the
   script is not written by a native speaker, have the user or a native speaker read the
   accessory choices before the full render.
