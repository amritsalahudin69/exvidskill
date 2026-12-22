# TSA EXVID-PEO-05F.4 — Facial Visual Lab

## Hasil

PASS untuk headless API/browser integration dan visual evidence capture. Implementasi development-only menggunakan satu SVG character yang tetap, Python PEO-03–05F.3 core melalui localhost API, dan visual adapter mapping berversi. Tidak ada expression, viseme, cue, composition, atau body-motion logic yang diduplikasi di JavaScript. SVG hanya merender hasil evaluated controls/transforms.

## Implementasi

- `development/exvidskill_registry_candidate/visual_lab/lab.html` menyediakan 29 expression IDs, intensity/transition, 11 visemes, no-speech/REST, blink, gaze, walk/rest, caller-owned play/pause/seek/reset, view controls, demo sequences, dan contact-sheet links.
- `server.py` mengikat development character/profile sementara ke registry/core yang ada dan menolak bind non-localhost. Profil menyatakan `DEVELOPMENT_ONLY`; bukan klaim karakter kanonik.
- `reference_profile.v1.json` dan `visual_adapter_mapping.v1.json` mengikat asset dan mapping dengan versi/hash. Mapping visual SVG terpisah dari shared semantic definitions.
- SVG load menunggu dokumen selesai dan seluruh mapped targets tersedia sebelum evaluasi awal; ini mencegah race saat membaca target facial.

**Launch dari workspace root:**

```powershell
python development\exvidskill_registry_candidate\visual_lab\server.py --host 127.0.0.1 --port 8765
```

Buka `http://127.0.0.1:8765/`. Server hanya menerima `127.0.0.1` atau `localhost`.

## Evidence

Browser smoke dijalankan dalam isolated headless Chrome/DevTools session terhadap server localhost baru: **19/19 checks PASS**, **17 evaluasi core**, tanpa console/runtime errors. Cakupan meliputi page/core load, expression dan intensity, viseme, no-speech versus REST, blink, combined body/emotion/speech/blink/gaze, play/pause/seek/reset, serta integritas hash sebelum/sesudah. `sourceIntegrity=true`; asset SHA-256 `73cb7f5a…70e50`, rig SHA-256 `e6226791…230e9`. Runtime browser smoke evidence tersimpan di `visual_lab/evidence/browser_smoke_evidence.json`.

- [Visual Lab screenshot](development/exvidskill_registry_candidate/visual_lab/evidence/visual_lab_main.png)
- [Expression contact sheet — 29 IDs](development/exvidskill_registry_candidate/visual_lab/evidence/expressions_contact_sheet.png)
- [Viseme contact sheet — 11 IDs](development/exvidskill_registry_candidate/visual_lab/evidence/visemes_contact_sheet.png)

Contact sheets mengevaluasi semua ID pada karakter/vector geometry yang sama; tidak ada rebuild identitas antar-preset.

## Tinjauan visual dan batas

Ekspresi ekstrem seperti angry, surprised, panicked, dan beberapa perbedaan happy/sad terbaca. **Tidak semua 29 preset terbukti visual-distinct**: sejumlah preset positif/social/cognitive memiliki perbedaan halus dan sebagian tampak serupa. Pada speech sheet, O dan beberapa bentuk mulut terbuka lebih jelas; A/I/E/E_PEPET dan sebagian consonant classes masih saling dekat secara visual. Akar batasnya adalah kontrol dan geometri SVG referensi yang sengaja ringkas—kurva/aperture mulut, alis, mata, dan pipi—bukan kekurangan definisi semantic atau numeric evaluation. Ini bukan visual PASS untuk seluruh library; jangan disamakan dengan jumlah preset.

| Area | Status |
|---|---|
| Python core + localhost API integration | PASS |
| Headless browser smoke / source hash preservation | PASS |
| Contact-sheet capture dan inspeksi satu development reference | PASS; beberapa preset belum cukup berbeda |
| Visual user acceptance | PENDING |
| External runtime interoperability | NOT_TESTED |
| Audio alignment, actual lip-sync, speech intelligibility | NOT_TESTED |
| Production conformance/rendering | NOT_TESTED |

Karakter, profile, dan SVG adapter merupakan development reference; tidak menyatakan canonical asset identity atau production readiness. HTML references tetap read-only. Tidak ada perubahan canonical skills, TSAVSkill, VIDSOFT, atau produksi scene.

## Regression tests

- Candidate PEO-03–05F.3: **64 tests PASS**.
- TSA tooling: **37 tests PASS**.
- Targeted Visual Lab API integration: **5 tests PASS**.

## Files

- `development/exvidskill_registry_candidate/visual_lab/server.py`
- `development/exvidskill_registry_candidate/visual_lab/lab.html`
- `development/exvidskill_registry_candidate/visual_lab/reference_character.svg`
- `development/exvidskill_registry_candidate/visual_lab/reference_profile.v1.json`
- `development/exvidskill_registry_candidate/visual_lab/visual_adapter_mapping.v1.json`
- `development/exvidskill_registry_candidate/visual_lab/test_visual_lab.py`
- `development/exvidskill_registry_candidate/visual_lab/evidence/` (browser smoke JSON dan tiga PNG di atas)
- `TSA_EXVID_PEO05F4_VISUAL_REPORT.md`

**Final status:** implementasi dan automated/browser evidence selesai; tunggu user review visual sebelum PEO-06. Tidak ada commit atau push.
