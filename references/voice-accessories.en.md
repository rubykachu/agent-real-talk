# Voice Accessories Dictionary (American English)

Discourse markers, interjections and tag words that give English TTS lines a natural tone.
American English leans on line-opening discourse markers; it has almost no sentence-final
particles, so the "suffix" column holds tag questions and short tail phrases instead.

Shared rules (formality, punctuation, density): see `voice-accessories-languages.md`.

## Emotion Lookup

| Cảm xúc / Ngữ khí | Prefix | Suffix | TTS Delivery |
| :--- | :--- | :--- | :--- |
| **Ngạc nhiên / Vỡ lẽ** | Oh, Whoa, Wait, Hold on, No way, Huh, Aha, Get out, Seriously?, Oh my gosh | right?, seriously?, huh?, no way | Pitch jumps on the first word, short pause after it. |
| **Đồng tình / Xác nhận** | Yeah, Yep, Sure, Exactly, Totally, Fair enough, Spot on, You bet | right?, you know?, for sure, indeed | Confident, natural pace, decisive. |
| **Do dự / Suy nghĩ** | Um..., Uh..., Well..., Let's see..., You know..., I mean..., Like..., Sort of... | you know?, I guess, kind of, or something | Stretch the vowel (0.3-0.6 s), ellipsis to break the rhythm. |
| **Chuyển ý / Đệm** | Anyway, By the way, So, Actually, Honestly, Truth be told, Look, Listen | though, anyway, actually | Light stress on the connector, then a slightly faster pace. |
| **Buồn / Tiếc nuối** | Ugh, Sigh, Oh man, Darn, Shoot, Alas, What a shame, Oh well | I guess, unfortunately, man | Lower pitch, soft breath before the line. |
| **Bực bội / Mỉa mai** | Ugh, Come on, Seriously?, Whatever, Give me a break, Pfft, Jeez, Goodness | seriously, whatever, right | Heavy stress, sharp or drawn-out sarcastic tone. |
| **Đau đớn / Hoảng hốt** | Ow, Ouch, Whoops, Yikes, Oh no, Watch out, Darn it | my god, no | Quick burst, sudden rise in volume. |
| **Gọi đáp / Chú ý** | Hey, Yo, Excuse me, Listen up, Look, Guess what | hey, man, guys | Rising pitch at the end of the calling word. |

## Notes

- "Sigh" is a written stand-in that the voice reads aloud as the word. For an actual sigh,
  leave it out of the text and put it in the line's instruction (`{a tired sigh before speaking}`).
- Casual markers (Yo, Like..., Jeez, Pfft, man, guys) stay out of `polite` scripts.
