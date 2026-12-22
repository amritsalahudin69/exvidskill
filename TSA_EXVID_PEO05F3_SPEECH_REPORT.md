# TSA — EXVID-PEO-05F.3 Speech Articulation & Viseme Core

## Status

**PASS — headless authored-viseme evaluation and facial composition implemented.** Actual lip-sync, audio alignment, speech intelligibility, visual readability, external runtime interoperability, and production conformance remain **NOT_TESTED**. Synthetic rig output is numeric evidence only.

## Implementasi

- Menambahkan viseme library semantic berversi `1.0.0`, berisi `REST`, `A`, `I`, `U`, `E`, `E_PEPET`, `O`, `MBP`, `FV`, `SZ`, dan `TDLN`. Setiap definisi memiliki content hash. Label kelas fonetik bersifat indikatif; tidak ada grapheme/phoneme recognition atau language-to-viseme conversion.
- Memperluas facial profile ke schema 2 dengan `visemeLibraryVersion`, daftar `supportedVisemes`, `requiredSpeechControls`, `neutralMouthPose`, dan mapping per viseme yang terikat ke hash definisi. Profile schema 1 tetap dapat divalidasi dan dibaca; registry facial project-local yang sama tetap digunakan.
- Viseme hanya dapat mengubah semantic controls yang dipetakan ke rig control di `speechControlMask`. Mapping yang tidak didukung harus tidak dicantumkan sebagai capability; nilai approximation dan evidence references dideklarasikan per mapping. Referensi evidence tidak otomatis dianggap verifikasi.
- Menambahkan `speech_cues` opsional pada adapter yang menerima cue authored dengan `startTime`, `endTime`, `visemeId`, intensity opsional, dan transition eksplisit (`inSeconds`, `outSeconds`, `easing`). Caller tetap memiliki time; cue overlap, profile stale, viseme tidak didukung, atau request pada profile tanpa speech capability ditolak.
- `speech_cues=None` berarti tidak ada permintaan speech dan mempertahankan ekspresi mulut; `[]` berarti permintaan tanpa cue aktif; `REST` eksplisit mengembalikan kontrol speech-mask ke neutral mouth pose. Saat cue aktif, emotion hanya diblend/diambil alih pada kontrol speech-mask; kontrol emotion lain, blink, gaze, dan body tetap terpisah.
- Bobot cue aktif deterministik: `intensity * min(easedFadeIn, easedFadeOut)`. Tiap kontrol yang dimapping diblend dari nilai emotion ke nilai viseme dengan bobot itu; pada bobot penuh, speech mengambil alih kontrol tersebut.
- Menambahkan `fixtures/speech/sample_viseme_cues.json` untuk sequence vowel/rest dan consonant-class yang dapat diteruskan langsung ke reference adapter atau Facial Visual Lab.

## Bukti aktual

Pada waktu caller `0.5s`, cue `A`, dan synthetic rig berbeda:

| Profile | Mouth curve | Mouth aperture |
|---|---:|---:|
| Facial Alpha | `+0.320` | `+0.105` |
| Facial Beta | `-0.176` | `+0.140` |

Enam kelas vokal menghasilkan pasangan local transform numerik yang berbeda pada Alpha:

| Viseme | Curve | Aperture |
|---|---:|---:|
| `A` | `+0.320` | `+0.105` |
| `I` | `-0.200` | `-0.075` |
| `U` | `-0.240` | `+0.180` |
| `E` | `+0.080` | `+0.045` |
| `E_PEPET` | `+0.160` | `+0.015` |
| `O` | `-0.040` | `+0.135` |

Boundary/transition checks menghasilkan weight `0` saat fade-in mulai, `0.5` di tengah fade, `1.0` saat penuh, `0.5` di tengah fade-out, dan cue tidak aktif tepat pada `endTime`. Evaluasi ulang pada waktu dan input yang sama identik; seek/repeat/reset tidak mengakumulasi pose. REST eksplisit menetralkan mouth controls, sedangkan absent speech mempertahankan mouth expression. Tests juga memverifikasi reuse pada kedua mapping rig, blink/gaze independen, body transform yang tidak berubah, asset/rig source hash yang tetap, penolakan overlap/invalid cue/unsupported viseme/stale rig, serta kompatibilitas profile schema 1.

| Validasi | Hasil |
|---|---:|
| Targeted facial/speech tests | 26/26 PASS |
| Seluruh candidate suite (53 baseline + 11 baru) | 64/64 PASS |
| Existing tooling regression suite | 37/37 PASS |
| Compile check 13 Python files dan parse JSON cue fixture | PASS |

## Batasan

- Fixture Alpha/Beta synthetic dan headless; pasangan angka membuktikan mapping serta local transform evaluation, bukan bahwa pose dapat dibaca sebagai ucapan oleh penonton.
- Tidak ada audio, TTS, automatic audio-to-viseme alignment, subtitle/text-to-phoneme processing, visual test, renderer, atau external runtime.
- Evidence references bersifat deklaratif; fixture speech tidak memiliki conformance evidence dan runtime verification tetap `NOT_PROVIDED`.
- Universal Motion v1.1.0, body motion, canonical identity, installer/validator, TSAVSkill, VIDSOFT, serta canonical skills/contracts tidak diubah. Tidak ada produksi scene atau commit/push.

## Changed files

- `development/exvidskill_registry_candidate/exvidskill_registry/viseme_library.py`
- `development/exvidskill_registry_candidate/exvidskill_registry/facial.py`
- `development/exvidskill_registry_candidate/exvidskill_registry/adapter.py`
- `development/exvidskill_registry_candidate/exvidskill_registry/__init__.py`
- `development/exvidskill_registry_candidate/fixtures/speech/sample_viseme_cues.json`
- `development/exvidskill_registry_candidate/tests/test_facial_core.py`
- `TSA_EXVID_PEO05F3_SPEECH_REPORT.md`

**Final status: PASS — speech articulation core is executable for authored cues in the headless reference adapter. Lip-sync, visual, audio, runtime, and production claims remain NOT_TESTED.**
