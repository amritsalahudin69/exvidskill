# TSA — EXVID-PEO-05F.2 Facial Expression Core

## Status

**Headless expression, blink, gaze, and composition proof: PASS.** Visual readability, external runtime interoperability, production animation, and facial conformance: **NOT_TESTED**. This is a development candidate; it does not promote canonical skills or contracts.

## Implementasi

- Menambahkan `EXVID_FACIAL_CAPABILITY_PROFILE` opsional yang disimpan dengan registry project-local di `.exvidskill/facial-profiles/`. Profile terikat ke `characterId`, revisi dan SHA-256 asset, hash Rig Profile, versi profile, kompatibilitas adapter, status channel, control map, neutral local values, batas/range, expression mappings, speech control mask, evidence references, dan `contentHash`.
- Menghubungkan profile lewat field opsional `facialProfileRef` pada capability record yang sudah ada. Record lama tetap valid; pointer facial ikut `contentHash`, tetapi dikecualikan dari body `capabilityDefinitionHash` agar penambahan facial tidak mengubah definisi aksi body atau membatalkan evidence aksi yang sudah terikat.
- Menambahkan `FacialCapabilityResolver` untuk memeriksa asset/rig/capability/profile hashes dan identity, adapter compatibility, source rig, neutral values, range, keberadaan target, serta konflik target fisik dengan kontrol body atau facial lain. Profile stale, adapter tak kompatibel, kontrol hilang, atau channel tak didukung ditolak secara eksplisit.
- Menambahkan library berversi dengan **24 semantic presets**, neutral baseline, dan enam ID legacy. `focused` dan `surprised` sudah termasuk dalam 24; empat ID legacy lain menambah empat entri terpisah. Keenam ID legacy memiliki mapping numeric per profile—bukan alias senyap—dan dapat berbeda antar karakter.
- Menambahkan `evaluate_facial(...)` sebagai API opsional adapter. Evaluasi menerima waktu caller, intensity `0..1`, easing/transition, event blink, dan intent gaze eksplisit. Setiap evaluasi mulai dari neutral local baseline, lalu compose emotion, blink, dan gaze ke rig pose aktif; speech/viseme belum dievaluasi.
- Menyediakan dua fixture rig sintetis dengan hierarchy, channel, nama kontrol, dan skala mapping berbeda. Keduanya hanya membuktikan evaluasi transform headless; bukan asset visual.

## Bukti aktual

Untuk `joyful`, intensity `0.8`, `t=0.25s`, definisi semantik yang sama menghasilkan:

| Fixture | Target kontrol lokal | Nilai aktual |
|---|---|---:|
| Facial Alpha | `alpha_smile`, `rotation.y` | `+0.2304` |
| Facial Beta | `beta_lip_curve`, `rotation.x` | `-0.12672` |

Perbedaan tersebut berasal dari control mapping/skala per profile, tanpa mengubah definisi expression atau source fixture. Pada Alpha, blink event `start=0`, `duration=0.4s`, `t=0.2s` menghasilkan closure `1.0` dan local `blink_close=0.5`; gaze intent `(0.6, -0.25)` menghasilkan local gaze controls `(0.15, -0.05)`. Evaluasi body `walk` mempertahankan `root/body/left_drive.rotation.x = 0.35 rad` sebelum dan sesudah facial composition. SHA-256 asset dan rig source sama sebelum/sesudah evaluasi.

**Coverage tests:** 15 test baru memeriksa jumlah/identitas preset, profile resolve dan reuse lintas dua rig, numeric transforms, neutral reset, intensity bounds, deterministic transition/seek, blink/gaze independen, profile/source hash rejection, adapter mismatch, unsupported/missing channel, body-only compatibility, control overlap, serta immutability source.

| Validation | Hasil |
|---|---:|
| Facial core targeted tests | 15/15 PASS |
| Seluruh candidate suite (38 existing + 15 baru) | 53/53 PASS |
| Existing tooling regression suite | 37/37 PASS |
| Python compile check | PASS |

## Batas dan status

- `speech` berstatus `UNSUPPORTED`; hanya `speechControlMask` disiapkan untuk PEO-05F.3. Tidak ada viseme, audio alignment, atau lip-sync.
- Nilai numerik adalah bukti evaluasi kontrol/hierarchy headless. Banyaknya preset **bukan** bukti setiap ekspresi dapat dibedakan secara visual.
- Tidak ada renderer, animation clock, scene runtime, geometry generation, atau pemaksaan humanoid anatomy.
- Evidence references pada synthetic profile kosong; resolver tidak menyatakan conformance `VERIFIED`. Status runtime facial tetap `NOT_PROVIDED`.
- HTML references, canonical skills/contracts, TSAVSkill, dan VIDSOFT tidak diubah. Tidak ada scene production atau external interoperability test.

## Changed files

- `development/exvidskill_registry_candidate/exvidskill_registry/expression_library.py`
- `development/exvidskill_registry_candidate/exvidskill_registry/facial.py`
- `development/exvidskill_registry_candidate/exvidskill_registry/profiles.py`
- `development/exvidskill_registry_candidate/exvidskill_registry/adapter.py`
- `development/exvidskill_registry_candidate/exvidskill_registry/__init__.py`
- `development/exvidskill_registry_candidate/fixtures/rigs/facial_reference_alpha.json`
- `development/exvidskill_registry_candidate/fixtures/rigs/facial_reference_beta.json`
- `development/exvidskill_registry_candidate/tests/test_facial_core.py`
- `TSA_EXVID_PEO05F2_EXPRESSION_REPORT.md`

**Final status: PASS — headless facial expression core, blink, gaze, and deterministic composition implemented and tested. Visual/external/production conformance remains NOT_TESTED.**
