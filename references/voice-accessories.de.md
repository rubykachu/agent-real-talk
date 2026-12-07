# Voice Accessories Dictionary (German)

Interjections and modal particles (Modalpartikeln) that give German TTS lines a natural tone.
German expresses attitude mostly through modal particles placed **inside** the sentence, usually
right after the conjugated verb or the pronoun (`Das ist ja toll.`, `Komm doch mal her.`), not at
the end. So the third column is "modal/suffix": put these words mid-sentence unless the word is a
tag that naturally closes a sentence (`oder?`, `ne?`, `gell?`).

Shared rules (formality, punctuation, density): see `voice-accessories-languages.md`.

## Emotion Lookup

| Cảm xúc / Ngữ khí | Prefix | Modal / Suffix | TTS Delivery |
| :--- | :--- | :--- | :--- |
| **Ngạc nhiên / Vỡ lẽ** | Ach, Oh, Was, Echt?, Krass, Wahnsinn, Moment mal, Ach so, Aha | denn, etwa, eigentlich, oder? | Stress the first vowel, crisp pause after it. |
| **Đồng tình / Xác nhận** | Ja, Genau, Stimmt, Klar, Sicher, Absolut, Alles klar, In der Tat | ja, doch, schon, eben, halt | Low, decisive, precise. |
| **Do dự / Suy nghĩ** | Ähm..., Öh..., Tja..., Na ja..., Also..., Mal sehen..., Ich meine... | irgendwie, sozusagen, halt, mal | Stretch "Ähm..." or "Tja..." for a thinking delay. |
| **Chuyển ý / Đệm** | Übrigens, Na ja, Also, Ehrlich gesagt, Auf jeden Fall, Schau mal | jedenfalls, eigentlich, aber | Even pace, light stress at the start of the connector. |
| **Buồn / Tiếc nuối** | Ach, Oje, Schade, Mist, Tja, Leider, Mein Gott | leider, halt, eben, schon | Falling pitch at the end, slow pace. |
| **Bực bội / Mỉa mai** | Boah, Mann, Quatsch, Blödsinn, Ach komm, Na toll, Pff | doch, bloß, nur, schon | Strong burst, especially on "Boah" and "Quatsch". |
| **Đau đớn / Hoảng hốt** | Au, Aua, Autsch, Ups, Oh nein, Vorsicht, Verdammt | nein, Hilfe | Short, clipped, strong. |
| **Gọi đáp / Chú ý** | Hey, Hallo, Sag mal, Hör mal, Guck mal, Entschuldigung | mal, ne?, gell?, oder? | Slight rise on the tags "ne?" and "oder?". |

## Notes

- Formality follows `Sie` (polite) vs `du` (casual). In `polite` scripts avoid Krass, Boah,
  Mann, Quatsch, Blödsinn, Mist, Verdammt, Na toll, and the imperatives Guck mal / Hör mal /
  Sag mal addressed with `du`.
- One modal particle per clause is plenty; stacking (`ja doch mal`) sounds forced in TTS.
