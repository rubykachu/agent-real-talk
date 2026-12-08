# Mixing, music and QA

## Loudness targets (what mix.py does by default)

| Element | Target |
| :--- | :--- |
| Each voice line | levelled to the same speech RMS, so both voices match line to line |
| Split-off prefix | -2 dB under its line (0 dB for alarm and calling prefixes); laugh -10 dB |
| Voice track | -16 LUFS before music |
| Music alone (intro/outro) | -20 LUFS (`--bed-lufs`), short swell of 3-6 s |
| Music under speech | about -27 LUFS (`--duck-speech -7`) |
| Music in pauses longer than ~0.6 s (section changes, `[nghỉ]`) | about -21 to -22 LUFS (`--duck-gap -1.5`); ordinary turn gaps stay ducked |
| Final file | -16 LUFS integrated, true peak ≤ -1.5 dBTP (two-pass linear loudnorm) |
| m4a | AAC 192 kb/s; true peak re-measured after encoding and the gain lowered if AAC pushed it over |

Ducking follows speech activity with a 0.6 s hold (no pumping between words) and 0.25 s smoothing.
For short pieces (under a minute) use `--intro 3 --outro 4`; for episodes the defaults (5 s / 6 s).
Without `--music` the output is voice only with short silent head and tail.

Tracks often start with a quiet intro or end with a long fade: skip them with `--music-start` and
`--music-end` (find the spots with `ffmpeg -ss S -to E -i track.mp3 -af ebur128 -f null -`).
The bed is looped with a 4 s crossfade to cover any length.

## Music sources

Only use:
- music the user provides and has the right to use, or
- tracks under a licence that allows use in a new work, for example
  - **Pixabay Music** - Pixabay Content License: free, no attribution required, may be edited and
    included in a new work; may not be resold or redistributed as a standalone file. Avoid tracks
    marked "Content ID registered" if the audio may go to YouTube (automatic claims).
  - **Free Music Archive** - pick CC0 or CC BY tracks (CC BY needs attribution; avoid NC/ND for
    anything commercial or edited).
  - **YouTube Audio Library** - check each track's attribution requirement.
- Never commercial or copyrighted music without a licence.

Record title, author, page URL, licence and download date in the project's music notes
(`assets/templates/music-notes.md`). Check that the track has no vocals (or that vocals are
wanted). If a site blocks automated downloads, give the user 2-3 candidate links with their
licence and let them download manually.

Choose the music for this piece, not a default: read its mood and how it changes, its setting,
pace, audience and culture, and propose two or three candidates that fit, each with a line on why
(a tense story wants something different from a warm late-night talk or a children's tale). Do
not reuse one track for every piece; a channel's saved taste gives the kind of music, and the
track is still picked for the content. Whatever fits, keep it instrumental (or vocals only when
wanted) and avoid strong melodies that compete with speech.

## QA before delivery

1. **Loudness and peak**: read the two lines `mix.py` prints (wav and m4a: LUFS, true peak,
   clipped samples) or the `loudness` block of `<out>.timing.json`. Expect -16 ± 0.5 LUFS, true
   peak ≤ -1.5 dBTP, 0 clipped samples.
2. **Transcript diff**: `scripts/run.sh asr_check out/<name>.wav --script script.md --labels A,B
   --model medium [--pron pronunciation.md]`. Look at every mismatch involving numbers, names and
   terms. Whisper is weak on Vietnamese loanwords, phonetic acronyms and bare interjections
   ("Ơ", "Ừm"), so a mismatch there means: listen at that time, not necessarily a bad render. The
   prefix report lists each split-off prefix as heard or not, with its time. The language comes
   from the script; lines in a second language (a per-speaker `language` line) are silenced in
   the main pass and checked one by one in their own language. Over a music-only intro or outro
   Whisper sometimes invents a stock phrase ("Thanks for watching!"); an insert there is not
   in the audio.
3. **Listen** to the 30-second sample before the full render, and spot-check the full file at
   the section changes, every overlap (`[chồng]`) and every line flagged above.
4. **Timing JSON**: the last line's `end` plus the outro equals the file duration; a video skill
   reads `lines[].start/end`, `display` and `spk` from it.
5. Re-render a bad line by editing it (or `--redo N`, with `--takes K` to choose among takes) and
   re-run `mix.py`; nothing else is re-synthesised.
