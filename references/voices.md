# Voices

Vietnamese scripts use VieNeu voices (bundled clones, presets, or a new clone). Every other
language uses the preset speakers of Qwen3-TTS CustomVoice. Both are set with
`--voices LABEL=voice,...`.

## Qwen3-TTS speakers (English, Chinese, Japanese, Korean, German, French, Spanish…)

Defaults: **`ryan`** (male) and **`vivian`** (female); they carry emotion from the instruction
most convincingly. Any speaker below can read any supported language and any role; pick per
character as the piece needs. A speaker reads other languages with its native accent, so for a
given language prefer a native speaker when there is one, unless the accent is wanted.

| Speaker | Gender | Native language | Character |
| :--- | :--- | :--- | :--- |
| `ryan` | male | English | dynamic, strong rhythmic drive |
| `aiden` | male | English (American) | sunny, clear midrange |
| `vivian` | female | Chinese | bright, slightly edgy, young |
| `serena` | female | Chinese | warm, gentle, young |
| `uncle_fu` | male | Chinese | seasoned, low, mellow |
| `dylan` | male | Chinese (Beijing dialect) | youthful, clear, natural |
| `eric` | male | Chinese (Sichuan dialect) | lively, slightly husky |
| `ono_anna` | female | Japanese | playful, light, nimble |
| `sohee` | female | Korean | warm, rich emotion |

The renderer checks names (case-insensitive) against the loaded model and lists what it offers
when a name is unknown, so another CustomVoice model (`--model`) with other speakers works
without code changes. To list them:
```bash
~/.cache/agent-real-talk/qwen-env/bin/python -c "from huggingface_hub import snapshot_download as d; \
from mlx_audio.tts.utils import load_model as l; \
print(l(d('Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice', local_files_only=True)).get_supported_speakers())"
```
There is no cloning on this model: the timbre is the speaker's, and everything else (emotion,
pace, energy, register, age impression) comes from the instruction. The model is Apache-2.0.

## Bundled clones (`assets/voices/`)

| id | gender | median pitch | reference | character |
| :--- | :--- | :--- | :--- | :--- |
| `male-warm` | male | ~154 Hz (100-240) | 7.7 s | warm, deep, relaxed; a host who explains and tells stories |
| `female` | female | ~218 Hz (178-283) | 8.7 s | clear, natural, lively; a curious co-host who asks and pushes back |

Metadata in `assets/voices/voices.json`.

## VieNeu presets (built into the model)

List them with:
```bash
~/.cache/agent-real-talk/VieNeu-TTS/.venv/bin/python -c "from vieneu import Vieneu; print(*Vieneu().list_preset_voices(), sep='\n')"
```
Picks worth trying first, if the list above still has them: Thiện Minh (male, storytelling), Thiền Tâm Đức
(male, storytelling), Hải Đăng (male, natural), Ngọc Huyền (female, natural), Mai Anh (female,
news), Trúc Ly (female, natural), plus southern and central voices (Thùy Dung, Quang Sơn, Ngọc
Trân). Use as `--voices "NAM=preset:Thiện Minh,NỮ=preset:Ngọc Huyền"`. Preset synthesis is as fast
as clone synthesis; only enrolment of a clone adds a few seconds per voice.

## Adding a cloned voice

What makes a good reference: 5-10 s of one person speaking naturally, no music, no other voices,
no laughter, little room echo, steady level. Conversational speech clones better than reading.

1. Cut the reference:
   ```bash
   scripts/run.sh prepare_reference input.mp4 --out ref.wav --gender female
   scripts/run.sh prepare_reference "https://..." --separate --gender male --from 30 --to 600 --out ref.wav
   ```
   `--separate` runs demucs (`--two-stems=vocals`) first when the source has music. The script
   scores windows by speech coverage, longest silence and vocals-to-residual ratio, keeps windows
   whose pitch stays in the gender's range (median male ~100-160 Hz, female ~170-250 Hz) so a
   second speaker is unlikely, and prints the top candidates. Listen to the result; if it has a
   second voice or a laugh, re-run with `--from/--to` around a better stretch.
2. Try it: render two or three lines with `--voices "X=ref.wav"` and listen for accent, timbre and
   artefacts.
3. To bundle it with the skill, copy it to `assets/voices/<id>.wav` and add an entry to
   `voices.json` (id, file, gender, pitch measured from the file, duration, description).
   Do not record where the voice came from in the skill; keep that with the user's own notes.
