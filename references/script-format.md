# Script format

Plain text or Markdown, UTF-8. `render.py`, `render_qwen.py` and `asr_check.py` parse it with
the same code (`scripts/vslib.py`), so what you see is what gets read.

```text
# Lines starting with one "#" are comments: notes for humans, never read.

## Mở đầu                       <- section marker: never read, adds ~0.6 s pause before the next line

NỮ: Bạn có hay thức khuya không?
NAM: [chồng] Ừm, tuần nào cũng vài đêm.      <- starts 100-300 ms before NỮ finishes
NỮ: [nhanh] Thế à? Vậy mình nói chuyện này.  <- answers after only 60-120 ms
NAM: [cười] Được thôi.                        <- soft laugh split off before the line
NAM: [buồn] Tiếc quá, đành vậy.               <- emotion tag: see voice-accessories.vi.md
[nghỉ 1.5]                                    <- explicit 1.5 s pause
NỮ: Nghe hay quá đi [cười]. Tiếp nhé [hắng giọng].   <- inline cues go to the model as they are
```

## Language and engine

```text
language: en                    <- the lines that follow are English (default: vi)
language ANNA: ja               <- this speaker's lines are Japanese
```

Vietnamese lines render with VieNeu; any other language with Qwen3-TTS CustomVoice
(English, Chinese, Japanese, Korean, German, French, Russian, Portuguese, Spanish, Italian; the
loaded model is the authority). Codes or English names both work (`ja`, `japanese`).
`--language` on the command line overrides the script's `language:` line. `scripts/run.sh
render` picks the engine from the script; one script uses one engine, so Vietnamese and
foreign-language lines cannot share a script (the renderer stops with a message). Several
foreign languages can: per-speaker `language` lines handle a guest speaking another language.

## Delivery instructions (Qwen only)

```text
style HOST: warm, relaxed late-night host, close to the microphone
style COHOST: bright and curious, teases him a little

HOST: {tired, slow, a soft sigh before the first word} I read every single one of them.
COHOST: [nhanh] {laughing, can't quite believe it} You did not.
```

- `{...}` at the start of a line (with the other leading tags, any order) is that line's
  instruction: free-form natural language, never read aloud.
- `style LABEL: ...` sets the speaker's default instruction for the lines that follow; a
  later `style` line for the same label replaces it (`style LABEL:` with nothing clears it).
  The model receives the style and the line instruction joined, style first, so write the
  persona in the style and the moment in the line.
- English instructions work for a line in any language (the model also understands Chinese
  ones). VieNeu ignores instructions and styles, with a warning.

## Speakers

- `LABEL: text`, one turn per line. Labels are free (`NAM`, `NỮ`, `HOST`, `KHÁCH`...) and are mapped
  to voices on the command line: `--voices "NAM=male-warm,NỮ=female"` or a JSON file
  `{"NAM": "male-warm", "NỮ": "preset:Ngọc Huyền"}`. For Vietnamese a voice is a bundled id
  (`assets/voices/voices.json`), a path to a clean reference wav, or `preset:<VieNeu preset name>`;
  for other languages it is a Qwen speaker name (`--voices "HOST=ryan,COHOST=vivian"`). See
  `voices.md`.
- Solo narration or storytelling: write plain paragraphs and pass `--narrator LABEL` with
  `--voices LABEL=...`. Each paragraph becomes one line (blank line = new paragraph). Labelled
  lines still work, so a story can have a narrator plus character voices.
- Long lines are fine; the engine chunks them internally. For a presentation, one slide or one
  idea per line keeps the timing JSON useful.

## Leading tags (any order, never read)

| Tag | Effect |
| :--- | :--- |
| `[nhanh]` or `[quick]` | quick reply, 60-120 ms gap |
| `[chồng]` or `[overlap]` | starts 100-300 ms before the previous turn ends (turn boundary only) |
| `{...}` | delivery instruction (Qwen only, see above) |
| `[cười]` | Vietnamese: soft laugh before the line, rendered separately about 10 dB under the line |
| `[ngạc nhiên]` `[đồng tình]` `[lịch sự]` `[do dự]` `[chuyển ý]` `[buồn]` `[bực]` `[hoảng]` `[gọi]` | Vietnamese: emotion row of `voice-accessories.vi.md`; overrides the row guessed from the prefix |

`[nghỉ 1.5]` and `[pause 1.5]` on a line of their own are the same explicit pause.

On Vietnamese lines, a recognised prefix at the start of a line (from `voice-accessories.vi.md`) followed by `,` `...` `…`
`!` or `?` is split off automatically. `render.py` prints warnings for two prefixes in a row, a
prefix without punctuation, and prefixes on more than half the lines.

## Not supported, on purpose

- `[X chen: ...]` listener interjections overlaid on another speaker's line: rejected with an
  error, because they sound staged. Put the reaction in the listener's next turn instead.
- Pitch, emphasis or per-word speed markup: neither engine has such control. With Qwen, say
  it in the instruction ("stress *never*", "speed up toward the end").
- Bracketed cues inside a foreign-language line: Qwen reads them aloud. Put them in `{...}`.

## Output of the renderers (`--out build`, same for both engines)

- `build/clips/0007_main.wav`, `0007_opener.wav`, `0007_laugh.wav`: 48 kHz float clips, level-matched
  (Qwen lines have only `_main`).
- `build/manifest.json`: cache key per clip; a clip is re-made only when its text, voice, language
  or instruction changed, or its line number is in `--redo`. Line numbers count spoken lines
  from 1; `language:`, `style`, comment, section and pause lines are not counted.
- `build/timing.json`: `lines[]` with `n, spk, start, main_start, end, mode, opener, emotion, laugh,
  text` (as spoken, prefix removed), `display` (line without tags, prefix kept), `lang`,
  `instruct` (as sent to the model) and `parts[]`; `sections[]`; `duration`; `render_stats`.
- `mix.py` writes `<out>.timing.json` with the same lines shifted to the delivered file's clock
  (intro included) plus loudness measurements: that is the file a video skill should read.
