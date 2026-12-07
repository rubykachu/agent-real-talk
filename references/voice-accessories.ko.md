# Voice Accessories Dictionary (Korean)

Interjections (감탄사, gamtansa) at the start and sentence endings (어미, eomi) give Korean TTS
lines their tone. The ending also carries the speech level (honorific `-요` vs plain), so it
decides formality as much as the word choice.

Write the script in Hangul; the romanisation in parentheses is only a reading aid for people
editing the table and must not appear in the spoken text. The "suffix" column lists endings
attached to the verb, not separate words.

Shared rules (formality, punctuation, density): see `voice-accessories-languages.md`.

## Emotion Lookup

| Cảm xúc / Ngữ khí | Prefix | Suffix | TTS Delivery |
| :--- | :--- | :--- | :--- |
| **Ngạc nhiên / Vỡ lẽ** | 어? (Eo?), 오 (O), 헐 (Heol), 대박 (Daebak), 진짜? (Jinjja?), 세상에 (Sesange), 아하 (Aha), 잠깐만 (Jamkkanman) | ~군요 (~gunyo), ~네 (~ne), ~다니 (~dani), ~잖아 (~janha) | Pitch jump on 어? or 헐, quick break. |
| **Đồng tình / Xác nhận** | 응 (Eung), 네 (Ne), 예 (Ye), 맞아 (Maja), 그렇죠 (Geureojyo), 당연하지 (Dangyeonhaji) | ~죠 (~jyo), ~지 (~ji), ~네요 (~neyo), ~거든 (~geodeun) | Warm, light stress on ~죠 or ~지. |
| **Do dự / Suy nghĩ** | 음... (Eum...), 어... (Eo...), 그... (Geu...), 글쎄... (Geulsse...), 뭐랄까... (Mworalkka...) | ~나? (~na?), ~을까? (~eulkka?), ~인 것 같아 (~in geot gata) | Stretch 음..., slow pace as if searching for words. |
| **Chuyển ý / Đệm** | 근데 (Geunde), 그런데 (Geureonde), 아무튼 (Amuteun), 사실은 (Sasireun), 솔직히 (Soljikhi) | ~는데 (~neunde), ~지만 (~jiman), ~말이야 (~mariya) | Skim the connector, stress the main point after it. |
| **Buồn / Tiếc nuối** | 휴 (Hyu), 아이고 (Aigo), 아휴 (Ahyu), 어떡해 (Eotteokhae), 아쉽다 (Aswipda), 큰일났네 (Keunillanne) | ~구나 (~guna), ~네 (~ne), ~을 텐데 (~eul tende) | Sigh on 휴, low pitch. |
| **Bực bội / Mỉa mai** | 흥 (Heung), 칫 (Chit), 야 (Ya), 참 나 (Cham na), 어이없네 (Eoieomne), 미치겠네 (Michigenne) | ~거든 (~geodeun), ~라고 (~rago), ~냐? (~nya?) | Harsh, stress on the initial consonant. |
| **Đau đớn / Hoảng hốt** | 악 (Ak), 앗 (At), 아야 (Aya), 으악 (Euak), 어머 (Eomeo), 깜짝이야 (Kkamjjagiya) | ~야! (~ya!), ~어! (~eo!) | Short, decisive, strong aspiration. |
| **Gọi đáp / Chú ý** | 저기요 (Jeogiyo), 야 (Ya), 이봐요 (Ibwayo), 저기 (Jeogi), 봐봐 (Bwabwa) | ~요 (~yo), ~야 (~ya), ~아/어 (~a/eo) | Slight rise at the end of the calling word. |

## Notes

- `polite` scripts end verbs with `-요` / `-습니다` and use 네, 저기요, 그렇죠; keep out 야, 헐,
  대박, 칫, 흥, 미치겠네, ~냐? and plain endings (~야, ~아/어, ~지).
- 어머 reads as feminine; 아이고 as older or homely.
