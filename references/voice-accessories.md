# Voice Accessories Dictionary (Vietnamese)

Bộ từ đệm, thán từ và tiểu từ tình thái giúp AI tạo ngữ khí tự nhiên khi chuyển văn bản thành giọng nói (TTS).

`scripts/vslib.py` reads the lookup table below (column 1 and the Prefix column) to recognise a
line-opening prefix and its emotion row. Edit the table here, not in code; keep its shape
(one row per emotion, words separated by ", ").

## Quy tắc ghép từ (Injection Rules)

1. **Vị trí:** Tối đa 1 `[Prefix]` đầu câu + Nội dung chính + tối đa 1 `[Suffix]` cuối câu.
2. **Ngắt nghỉ:** Luôn đặt dấu phẩy `,` hoặc dấu ba chấm `...` ngay sau `[Prefix]` để engine TTS tạo nhịp thở.
3. **Ngữ cảnh:** Dùng nhóm *Lịch sự* cho người lớn tuổi/khách hàng; dùng nhóm *Thân mật* cho bạn bè/ngang hàng.

Do not put an accessory on every line: one line in three or four is plenty. A prefix that does
not match the line's feeling sounds worse than none.

## Bảng tra cứu theo cảm xúc (Emotion Lookup)

| Cảm xúc / Ngữ khí | Từ đệm đầu câu (`Prefix`) | Tiểu từ cuối câu (`Suffix`) | Gợi ý ngữ điệu (TTS Delivery) |
| :--- | :--- | :--- | :--- |
| **Ngạc nhiên / Vỡ lẽ** | Ơ, Ô, Ồ, Ủa, Ối, Á, Ơ kìa, À, À há, Chà, Trời ơi, Khoan đã, Hóa ra là, Thảo nào | cơ à, vậy sao, thế cơ à, đấy à, thật á, đùa à, hả | Cao độ tăng nhẹ ở đầu, ngắt nghỉ nhanh sau từ đệm. |
| **Đồng tình (Thân mật)** | Ừ, Ừm, Ờ, Ờ ha, Đúng rồi, Phải rồi, Chuẩn, Chí lý | nhé, nha, nghen, đấy, rồi, mà | Giọng ấm, nhịp vừa phải, dứt khoát. |
| **Đồng tình (Lịch sự)** | Dạ, Vâng, Dạ vâng, Nhất trí | ạ, vâng ạ, nhé ạ | Nhẹ nhàng, hạ giọng cuối câu. |
| **Do dự / Suy nghĩ** | À..., Ờ..., Ừm..., À ừm..., Ơ..., Kiểu như..., Để xem nào..., Để coi... | nhỉ, ta, thế nhỉ, cơ mà | Kéo dài nguyên âm (0.3s - 0.5s), ngắt nghỉ lâu. |
| **Chuyển ý / Đệm** | Mà này, À mà, Nhân tiện, Nói thật thì, Thú thực là, Cơ mà, Nhưng mà | nhé, nha, đấy, cơ | Nhịp nhanh hơn một chút ở từ nối. |
| **Buồn / Tiếc nuối** | Ôi, Ôi dào, Chao ôi, Trời đất ơi, Tiếc quá, Haizz, Chậc, Thôi, Thôi kệ, Đành vậy | thôi, mà, quá đi, biết làm sao được | Hạ tông, tốc độ chậm, kèm tiếng thở nhẹ. |
| **Bực bội / Mỉa mai** | Hừ, Hừm, Xì, Xời, Quái lạ, Vớ vẩn, Thôi đi, Khiếp, Gớm, Ối giời ơi, Tưởng gì, Xí, Hứ | đấy, cơ đấy, lắm cơ, ghê cơ, đi | Nhấn mạnh trọng âm, giọng gắt hoặc kéo dài mỉa mai. |
| **Đau đớn / Hoảng hốt** | Á, Ối, Ối giời, Hú hồn, Hết hồn, Chết rồi, Toang rồi, Gay rồi, Ui, Ui da, Ái | mất thôi, rồi, quá | Tốc độ nhanh, âm lượng bật mạnh đột ngột. |
| **Gọi đáp / Chú ý** | Này, Nè, Ê, Ơi, Này nhé, Nghe này, Nhìn kìa, Xem này (Đáp: Dạ, Ới, Gì cơ, Sao thế) | ơi, này, nè, nhé, nhỉ, à, ư | Lên giọng ở cuối từ gọi. |

## What the render engine actually does with the delivery hints

VieNeu-TTS takes intonation from the words and punctuation; it has no pitch, emphasis or
per-word speed control. `render.py` therefore realises each hint with what it can control:
how the prefix is split off, its level, the pause after it, and post-processing of the line.

A prefix is split off only when it opens the line and is followed by `,` `...` `…` `!` or `?`.
It is synthesised as its own short clip (with its punctuation), placed before the line, then the
rest of the line follows after the pause below. Lines without a recognised prefix are untouched.

| Row | Line tag | Prefix level vs line | Pause after prefix | Line post-processing | Hint not achievable |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Ngạc nhiên / Vỡ lẽ | `[ngạc nhiên]` | -6 dB | 60-120 ms (quick) | none | pitch rise: not controllable; write `!` or `?` and let the model inflect |
| Đồng tình (Thân mật) | `[đồng tình]` | -7 dB | 120-220 ms | none | warmth comes from the voice itself |
| Đồng tình (Lịch sự) | `[lịch sự]` | -7 dB | 120-220 ms | none | falling end: write a full stop, not `!` |
| Do dự / Suy nghĩ | `[do dự]` | -7 dB | 450-700 ms (long) | none | vowel stretch 0.3-0.5 s: approximated by the `...` in the prefix text, which the model tends to draw out, plus the long pause; not guaranteed |
| Chuyển ý / Đệm | `[chuyển ý]` | -6 dB | 80-150 ms | none | faster connector: not controllable |
| Buồn / Tiếc nuối | `[buồn]` | -8 dB | 300-500 ms | slowed to 0.93x tempo (pitch kept) and 1.5 dB quieter | lower tone: not controllable. Light breath: no dedicated cue; VieNeu's experimental `[thở dài]` (sigh) is the nearest, write it into the line by hand when a sigh fits |
| Bực bội / Mỉa mai | `[bực]` | -6 dB | 100-180 ms | none | stress / sarcastic drawl: not controllable; rely on wording and `!` |
| Đau đớn / Hoảng hốt | `[hoảng]` | 0 dB, not softened | 40-90 ms | none | faster speech: not applied (speeding the whole line sounds artificial) |
| Gọi đáp / Chú ý | `[gọi]` | 0 dB, not softened | 100-180 ms | none | rising call: comes from the word plus `!` or `?` |

A word listed in several rows (À, Á, Ối, Ơ, Dạ...) is read as the first row that lists it, except
that a prefix followed by `...` or `…` is read as Do dự when that row lists it (`Ơ...` hesitates, `Ơ,` is
surprise), and one followed by `!` is read as Đau đớn / Hoảng hốt when that row lists it (`Á!`, `Ối!` stay
at full level; `Á,` is surprise). Put a
line tag before the text (`NỮ: [buồn] Ôi, tiếc quá.`) when the line means another row; the tag
also applies the row's post-processing to lines without a prefix. Tags are never read aloud.
