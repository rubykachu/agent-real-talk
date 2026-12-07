# Writing scripts that sound spoken

## Duration budget

Vietnamese speech from VieNeu runs about 230 syllables (words) per minute including normal pauses.
Budget: 1 minute ≈ 230 words, 5 minutes ≈ 1,150, 10 minutes ≈ 2,300. Add intro/outro music
(~10 s) on top. Count with `wc -w` on the spoken lines, then confirm with the 30-second sample.

With Qwen the pace follows the instructions, and takes vary: English dialogue with expressive,
unhurried instructions lands around 90-120 words per minute, brisk ones faster. A pace word in
a speaker's `style` ("unhurried", "brisk") shapes every line of that speaker. Japanese and Chinese are
counted in characters (roughly 250-300 per minute). Take the real rate from the 30-second sample
and adjust the script, not the instructions, to hit the length.

## Two-host dialogue

- **Open with the listener's pain or question**, not with the hosts introducing themselves.
  "Bạn có hay ... không?" pulls the listener in; "Xin chào, tôi là ..." loses them.
- **Two distinct roles.** One host is the skeptic who asks what the listener would ask and pushes
  back; the other brings facts, examples and numbers. Swap now and then so neither is a prop.
- **Each step: viewpoint plus analysis.** At every point both hosts give a personal take ("tôi thấy",
  "với tôi thì") and reason about it, rather than reading out facts in turn.
- **Each turn picks up the previous one**: answer it, challenge it, or build on it. No choppy
  ping-pong of unrelated statements, no "Đúng vậy. + new topic" on every turn.
- **Turn length varies**: mostly 1-4 sentences, some one-word reactions, an occasional longer
  explanation. Uniform turn length is the clearest sign of a machine-written script.
- **Emotion words live inside the speaker's own line.** Pick prefixes and particles from
  `voice-accessories.md` (or the script language's dictionary) by feeling and relationship; at most one prefix and one suffix per line,
  on a minority of lines. The listener never chips in on top of the speaker's line.
- **Sections** (`## ...`) mark topic changes and give a slightly longer pause. Close with a short
  recap or a concrete next step for the listener, not a long goodbye.

## Delivery instructions (languages rendered by Qwen)

The instruction is the strongest lever this engine has; use it on every line that carries a
feeling, and let plain informational lines ride on the speaker's `style`.

- **Read the line, then direct it.** Ask what the speaker feels, why, and how it changes
  inside the line; write that, plus anything about pace, breath, volume or a laugh. Specific
  beats generic: `{relieved, the tension leaves her voice halfway through}` over `{happy}`.
- **Let delivery move.** Vary energy across the episode: a run of lines with the same
  instruction sounds as flat as no instruction. Build to the key moment, ease off after it.
- **Personas in the style, moments in the line.** The style holds who the speaker is (age,
  warmth, register, how they sit in the conversation); the line instruction holds what this
  moment does to them. A character can change style when the story changes them.
- **The text still matters.** The model takes prosody from punctuation and word choice too:
  `...`, `?`, `!`, a dictionary interjection from `voice-accessories.<lang>.md`, a short
  sentence after a long one. Instruction and text should tell the same story.
- **Retake rather than over-specify.** Sampling varies between takes; if one line comes out
  wrong, `--redo N` often fixes it before a longer instruction does.

A few shapes that work, as illustrations rather than a menu:
`{deadpan, dry, one beat of silence before the punchline}` ·
`{whispering, conspiratorial, leaning in}` ·
`{starts calm, voice tightens with frustration by the end}` ·
`{nostalgic, smiling while remembering, slower than usual}`.

## Solo formats

- **Storytelling:** short sentences, concrete images, dialogue inside the story in quotes. Use
  `[nghỉ 1]` for dramatic beats and `[buồn]` / `[do dự]` tags sparingly where the mood turns.
- **Presentation voice-over:** one idea per line, matching the slide order; say numbers the way a
  presenter would ("gần 1.400" rather than "1.401" when precision does not matter).
- **Narration / audio article:** keep the source's structure, shorten long sentences, replace
  parentheses and bullet lists with spoken connectors ("thứ nhất", "ngoài ra").

## Drafting with Gemini

Claude-drafted Vietnamese dialogue tends to sound written rather than spoken. When the Gemini MCP
tool is available (`mcp__gemini__gemini_chat`), use it to draft the prose:

1. Send only facts that are safe to share outside: anonymise first (no product, company,
   repository, path, feature or person names from confidential material).
2. Give it the roles, the structure rules above, the target word count and the script format.
3. If it hangs or errors, retry once; after that write the draft yourself.
4. Then edit: apply the format, prefixes, pronunciation rules, and fact-check every number and
   claim against the source. Gemini's draft is raw material, not a source of facts.

## Fact-checking and confidentiality

- Make a list of every number, date, name and claim in the script and tick each against the source.
  Totals must add up; durations and counts must not mix different definitions.
- For confidential sources, describe things generically ("một web API dạng SaaS") and drop details
  that identify the client, the product or unpatched issues.
- Keep the script the single source: captions, show notes and timing all derive from it.
