# Voice Accessories Dictionary (Japanese)

Interjections (感動詞, kandōshi) at the start and sentence-final particles (終助詞, shūjoshi) at
the end give Japanese TTS lines their tone. Both also signal gender, age and closeness, so pick
them to match the speaker and the listener, not only the emotion.

Write the script in Japanese script; the romaji in parentheses is only a reading aid for people
editing the table and must not appear in the spoken text. Use the Japanese comma `、` or `…`
after a prefix (the shared punctuation rule, Japanese form).

Shared rules (formality, punctuation, density): see `voice-accessories-languages.md`.

## Emotion Lookup

| Cảm xúc / Ngữ khí | Prefix | Suffix | TTS Delivery |
| :--- | :--- | :--- | :--- |
| **Ngạc nhiên / Vỡ lẽ** | えっ (Eh), あっ (Ah), おっ (Oh), へえ (Hee), なるほど (Naruhodo), まさか (Masaka), ちょっと待って (Chotto matte) | の？ (no?), か？ (ka?), じゃん (jan), よね (yone) | Stretch へえ when realising; short, clipped えっ when shocked. |
| **Đồng tình / Xác nhận** | うん (Un), はい (Hai), ええ (Ee), そうだね (Sou da ne), 確かに (Tashika ni), もちろん (Mochiron) | よ (yo), ね (ne), よね (yone), さ (sa) | Gentle; soften on ね to show empathy. |
| **Do dự / Suy nghĩ** | えーと (Eeto), あのー (Anoo), うーん (Uun), まあ (Maa), なんていうか (Nante iu ka) | かな (kana), かしら (kashira), かも (kamo) | Stretch the first syllable (0.4-0.7 s) with a pause. |
| **Chuyển ý / Đệm** | ところで (Tokoro de), というか (To iu ka), 実は (Jitsu wa), さて (Sate), まあ (Maa) | けど (kedo), が (ga), ね (ne) | Clear pause after the connector before the new content. |
| **Buồn / Tiếc nuối** | はあ (Haa), ああ (Aa), 残念 (Zannen), 参ったな (Maitta na), しょうがない (Shouganai) | なあ (naa), よ (yo), わ (wa) | Soft sigh on はあ, slow and low. |
| **Bực bội / Mỉa mai** | ちっ (Tch), もう (Mou), ふん (Hun), ありえない (Arienai), いい加減にして (Iikagen ni shite) | よ (yo), ぞ (zo), ぜ (ze), ったら (ttara) | Heavy stress, hard and decisive. |
| **Đau đớn / Hoảng hốt** | 痛い (Itai), っ痛 (Ittai), うわっ (Uwa), きゃあ (Kyaa), やばい (Yabai), しまった (Shimatta) | っ！ (glottal stop), よ (yo) | Fast, sudden pitch jump. |
| **Gọi đáp / Chú ý** | ねえ (Nee), あの (Ano), おい (Oi), ちょっと (Chotto), もしもし (Moshi moshi) | ね (ne), よ (yo), な (na) | Slight stretch and rise on ねえ or あの. |

## Notes

- `polite` scripts use です/ます forms; keep out おい, ちっ, ふん, やばい, ぞ, ぜ, ったら and plain-form
  endings like じゃん.
- かしら and わ read as feminine in most contexts; ぞ and ぜ as masculine and rough.
