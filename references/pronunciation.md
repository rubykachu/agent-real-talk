# Writing text the TTS reads correctly

## Languages other than Vietnamese (Qwen)

Write the text the way a native reader expects to see it, in the language's own script
(kanji and kana, Hangul, Hanzi, accented Latin), with normal punctuation. None of the
Vietnamese tricks below apply: no phonetic respelling of acronyms or English words, no
lower-casing for fear of letter-by-letter reading. Qwen reads ordinary text well, including
digits, dates, units and acronyms. When a term still comes out wrong in the sample, respell it
the way the language would spell it out (for example a version number or a rare brand name
written in words), record it in the project's pronunciation table so captions map it back, and
keep romanisation out of the spoken text. `asr_check` shows where to listen.

## Vietnamese (VieNeu)

VieNeu normalises text before reading it. Most of it works; a few patterns go wrong. Write the
script for the ear, and keep a per-project table (`assets/templates/pronunciation.md`) so the
same term is always written the same way and captions can map it back.

### Numbers

- Digits are read correctly: "128" -> một trăm hai mươi tám, "1.401" -> một nghìn bốn trăm lẻ một,
  "25 độ", "30 phút", "2/2" are fine. Write digits rather than spelling numbers out.
- Version strings and dotted codes are not: "0.13.1" is read digit by digit with "chấm". Say
  "bản mới nhất" or "phiên bản không chấm mười ba" only if the version truly matters.
- Ranges: "7 đến 9 tiếng" reads better than "7-9 tiếng".

### Upper case

ALL-CAPS words are spelled letter by letter with Vietnamese letter names ("HIGH" -> hát i gờ hát).
Never write emphasis or labels in capitals; write "mức cao", "quan trọng".

### English words and acronyms

- **English words read as words** (agent, token, deadline, email, review, plugin, Markdown...):
  write them normally; the model reads them well.
- **Acronyms read as a word** (SaaS, SARIF, NASA, COVID): keep as is.
- **Acronyms spelled letter by letter** (not a word): write them the way Vietnamese speakers
  say them, in Vietnamese spelling. Most take English letter sounds (API -> ây pi ai); some are
  usually said with Vietnamese letter names (OTP -> ô tê pê), and some mix the two
  (XSS -> ít ếch ếch). When unsure, ask the user how their audience says it:

| Acronym | Write in the script |
| :--- | :--- |
| AI | ây ai |
| API | ây pi ai |
| OTP | ô tê pê |
| CSV | xi ét vi |
| CI | xi ai |
| HTML | ét ti em eo |
| XSS | ít ếch ếch |
| PDF | pi đi ép |
| USB | diu ét bi |
| CEO | xi i âu |

- **Prefer a natural Vietnamese term** when one exists and listeners use it: "tệp" for file,
  "mã nguồn" for code, "mô hình" for model, "mã xác thực một lần" the first time OTP appears.
- Interjections with an English feel ("Hmm") read better in Vietnamese spelling ("Hừm").

## Per-project table (both engines)

Copy `assets/templates/pronunciation.md` into the project, fill it while writing, and pass it to
`asr_check.py --pron` so phonetic spellings are mapped back before comparing with the transcript.
Captions and show notes use the left column (normal spelling), never the phonetic form.
