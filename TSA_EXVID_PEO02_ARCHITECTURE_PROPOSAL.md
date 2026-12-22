# TSA — EXVID-PEO-02: Proposal Arsitektur & Authority Core

**Tanggal:** 2026-12-22
**Baseline sumber:** `67ce95fdd970266af835f5263b817b16b507b760`
**Input utama:** `TSA_PEO_EXVID_REPORT.md`
**Status:** Proposal desain saja — belum diimplementasikan, belum diadopsi sebagai kontrak.

## 1. Tujuan dan batas keputusan

Rancang core EXVIDSkill yang dapat dipakai ulang tanpa mengambil alih scene/runtime, membangun ulang karakter untuk setiap aksi, atau mengasumsikan renderer tertentu. Proposal ini mempertahankan authority yang sudah ada:

- Universal Motion v1.1.0 tetap mendefinisikan semantik aksi, adapter, dan root-motion policy.
- Spatial & Ground Contact v1.1.0 tetap mendefinisikan kontrak kontak/world.
- Humanoid Articulation Profile v1.2 hanya berlaku untuk rig humanoid prosedural yang kompatibel dan pemilihan/adopsi eksplisit.
- Status semua kontrak tetap seperti sumber; kontrak `PROPOSED / NOT ADOPTED` tidak diaktifkan.

Rujukan utama: `buildcharacter/MOTION_AUTHORITY.md`; `execution/motionnadfilem/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md`; `buildcharacter/04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md`; `buildcharacter/05_CROSS_CONTRACT_MATRIX_AND_FINISH_LINE.md`; `execution/SKILL.md`.

## 2. Arsitektur core yang diusulkan

```text
Approved brief / Story Bible
          │
          ▼
EXVIDSkill Execution Core ── action/cue + approved time input
          │
          ▼
Character Adapter Interface ── local pose/capability result
          │
          ▼
Build Character Core ── canonical asset + identity/capability record
          │
          ▼
External Scene/Runtime Provider ── scene, clock, world transform,
                                   environment, camera, renderer, lifecycle
```

Ini adalah batas tanggung jawab, bukan diagram implementasi yang sudah ada. Motion evaluator dapat disediakan runtime proyek yang telah ada. Proposal ini **tidak** mensyaratkan shared engine baru.

| Komponen | Memiliki | Tidak memiliki |
|---|---|---|
| **Build Character Core** | Catatan identitas/source, geometri dan rig kanonis, capability declaration, revisi asset/adapter | Scene, clock global, kamera, environment, world placement |
| **Execution Core** | Memetakan brief/cue yang disetujui ke action ID, urutan aksi, permintaan bind, laporan acceptance | Pose solver kedua, scene orchestrator, clock independen, kepemilikan geometri |
| **Character Adapter Interface** | Kesesuaian rig, pemetaan action ke kontrol aktual, batas pose lokal, dukungan aksi, profil kontak karakter | Mengubah source kanonis tanpa otorisasi, environment query, clock, scene trajectory |
| **External Scene/Runtime Provider** | Satu clock/tick per execution context, scene assembly, world placement/trajectory sesuai root policy, environment provider, kamera/rendering/runtime lifecycle | Menulis ulang identitas/rig atau menjalankan root translation kedua |

Build Character, Execution, adapter, dan provider adalah pemisahan logis. Mereka boleh berada di satu proses/runtime jika ownership API tetap tunggal dan eksplisit.

## 3. Data model minimum (proposal)

Format serialisasi belum ditentukan. Record berikut adalah kebutuhan informasi, bukan schema/API yang sudah diimplementasikan.

### `CharacterRecord` — persisted, kanonis

- `characterId`: ID stabil yang diberikan saat karakter disetujui; jangan turunkan dari nama file atau rupa.
- `sourceRef`: path/URI yang dapat diresolusikan, format, dan `sourceHash` (SHA-256) dari bytes kanonis.
- `recordVersion`, `identity/provenance`, `bodyPlan`.
- `geometryRef/hash` dan `rig`: rig mode, versi, hierarchy/control map, forward/up axis, units, origin, bounds.
- `capabilityRef`: versi/hash capability record yang cocok dengan source/rig.
- `spatialProfile`: contact mode, support points/root-to-contact mapping, dan scale evidence jika tersedia.

Record tidak menjadikan source asset mutable. Perubahan kanonis memerlukan otorisasi, revisi identitas/versi yang jelas, dan hash baru.

### `ActionCapability`

- `actionId` dari semantik Motion v1.1.0; status `SUPPORTED`, `UNSUPPORTED`, atau `NOT_APPLICABLE` beserta alasan.
- Persyaratan kontrol rig aktual, adapter compatibility, tempo/range bila tersedia, transition/contact phases, dan reset semantics.
- Satu `rootMotionPolicy`: `IN_PLACE`, `ROOT_MOTION_INCLUDED`, atau `ROOT_MOTION_SEPARATED`.
- Hash/version evidence yang membuktikan deklarasi sesuai implementasi. Deklarasi tanpa evidence tidak sama dengan conformance.

### `ExecutionContext` dan state

- `contextId`, satu clock/tick authority, mode/time source, dan satu owner world/root translation per action.
- Binding: character/source hash, adapter/version, runtime/engine version, dan environment/provider bila dibutuhkan.
- Scene-local state: placement, world trajectory, shot/cue position, environment support, camera, dan resource handle. Tidak disimpan kembali ke `CharacterRecord`.
- Character runtime state: action aktif, waktu/phase, transient pose, contact phase, dan reset token. Bersifat context/session-local kecuali brief secara eksplisit meminta persistensi gameplay.
- Persistent gameplay state (contoh score/inventory) dimiliki game/runtime rules authority, bukan asset karakter. Kontrak lifecycle yang menjabarkan perilaku ini masih `PROPOSED / NOT ADOPTED`.

## 4. Semantik operasi

Urutan umum: `INSPECT → REUSE atau EXTEND → BIND → ANIMATE → VALIDATE`. `CREATE` hanya jika diminta; `UPDATE` hanya melalui perubahan yang disetujui. Operasi dapat gagal sebagai `BLOCKED`; status tidak boleh ditutupi fallback sukses.

| Operasi | Semantik dan batas |
|---|---|
| **CREATE** | Membuat karakter/source kanonis baru hanya dari brief/reference yang disetujui. Tetapkan identity dan source hash. Tidak otomatis membuat engine atau scene. |
| **INSPECT** | Read-only: resolve source, hash, geometri/rig, adapter, aksi tersedia, spatial assumptions, dan runtime dependency cone. Jika data tak tersedia, tandai `BLOCKED/UNKNOWN`. |
| **REUSE** | Gunakan kembali source, rig, engine, adapter, dan action capability yang cocok berdasarkan identity/hash/version. Jangan rebuild karena cue atau timing berubah saja. |
| **EXTEND** | Tambahkan kapabilitas terkecil yang hilang, umumnya mapping/action adapter terlebih dahulu. Perubahan geometri/rig perlu kebutuhan nyata dan persetujuan pemilik canonical identity. |
| **BIND** | Hubungkan record + adapter + runtime/provider yang kompatibel ke satu execution context. Verifikasi versi, axes/units, action support, spatial profile, clock, dan root owner; binding tidak mengubah asset. |
| **ANIMATE** | Execution mengirim action/cue dan waktu dari authority context. Adapter menghasilkan pose lokal; trajectory diterapkan hanya oleh satu owner sesuai root policy. Adapter tidak memulai clock kedua. |
| **UPDATE** | Pisahkan update persistent kanonis (perlu approval, revisi/hash baru) dari perubahan transient/context-local (pose, placement, cue). Scene tidak menulis transform kembali ke source karakter. |
| **VALIDATE** | Jalankan hanya gate terdampak: engine Level E bila engine berubah; character Level C; scene Level S. Untuk kontak, gunakan Spatial C/E/I dengan provider dan tolerance aktual. Tidak ada PASS tanpa bukti eksekusi yang sesuai. |

Nama operasi ini adalah kosakata desain; belum ada CLI/API dengan operasi tersebut.

## 5. State, clock, dan root-motion ownership

1. **Satu clock per context.** Film memakai clock/timeline scene yang disetujui; game memakai simulation tick/owner yang sudah ada. Execution menerima waktu atau tick dan tidak membuat timer/frame loop baru.
2. **Satu writer root per action.** Binding memilih satu Motion policy:
   - `IN_PLACE`: adapter menganimasikan pose lokal; scene/runtime menggerakkan world root.
   - `ROOT_MOTION_INCLUDED`: trajectory dihasilkan bersama aksi dan dikonsumsi satu kali oleh owner yang ditetapkan.
   - `ROOT_MOTION_SEPARATED`: trajectory diekspos terpisah dan diterapkan sekali oleh scene/runtime.
3. **Persisted character state** menyimpan identitas/source/rig/capability yang disetujui, bukan world position, camera, current scene, atau playback clock.
4. **Transient character state** mencakup action, phase, pose, dan contact phase untuk context aktif. Reset/seek merekonstruksi state sesuai kemampuan runtime; tidak mengubah source kanonis.
5. **Scene-local state** menyimpan placement, world trajectory, clock position, environment binding, camera, dan owned resources. Saat scene diganti, state yang memang persistent diserahkan ke authority host; state lokal dilepas oleh pemiliknya.
6. `play/pause/setTime/update/reset/dispose` adalah kemampuan ekuivalen yang harus diaudit pada runtime aktual, bukan method yang diasumsikan tersedia.

Universal Motion v1.1.0 dan Spatial v1.1.0 memuat prinsip-prinsip tersebut. Lifecycle/time coordination drafts tetap usulan; bagian yang relevan tidak menjadi requirement aktif sebelum adopsi.

## 6. Character Adapter boundary dan strategi reuse

Adapter diusulkan sebagai lapisan tipis yang:

- Mengiklankan rig identity/hash, actual joint/control map, action support, profile compatibility, serta contact mapping.
- Menerima action ID dan waktu dari owner runtime; memetakan ke kontrol rig aktual dan menghasilkan pose lokal/equivalent result.
- Memastikan determinism/reset dan tidak mengakumulasi transform; tidak mengubah scene placement.
- Mendeklarasikan atau mengembalikan trajectory hanya sesuai root policy yang dipilih; tidak menggerakkan root jika scene yang memiliki policy.
- Tidak menganggap profil humanoid v1.2 sebagai default. Rig non-humanoid menggunakan control map/body plan sendiri.

**Reuse tanpa rebuild geometry/rig:** jika action ID sudah didukung dan adapter dapat memetakannya, ubah urutan/cue/parameter yang diizinkan saja. Jika hanya mapping kurang, extend adapter. Ubah rig hanya bila kontrol yang diperlukan benar-benar tidak ada dan opsi non-destruktif tidak cukup; keputusan itu memerlukan review identity.

## 7. Kandidat proof executable minimum

**Kandidat:** NB_02 sebagai referensi, dengan adapter NB_02 yang sudah ada di proyek pemiliknya. Universal Motion v1.1.0 menyebut NB_02 referensi, bukan universal gate; ini bukan klaim bahwa asset atau adapter tersebut ada di repo EXVIDSkill.

**Status: BLOCKED — dependency belum tersedia di baseline EXVIDSkill.** Tracked source tidak menyediakan file karakter/runtime `.js`, `.ts`, `.html`, shared motion engine, adapter NB_02, atau spatial provider. Proof memerlukan pemilik proyek menyediakan:

- canonical NB_02 source/path dan hash, serta izin penggunaan;
- source adapter dan runtime/engine yang saat ini digunakan beserta dependency cone;
- satu action terpilih yang sudah tersedia, agar proof membuktikan reuse, bukan penciptaan engine;
- target scene/environment provider jika contact Level S termasuk scope, dan tolerance sebelum pengukuran.

Setelah dependency ada, proof yang diusulkan: inspect source → bind adapter ke existing engine → cue satu action pada waktu yang diberikan scene → uji repeat/seek/reset dan pastikan geometri/rig source hash tidak berubah. Bila source atau runtime tidak tersedia, hentikan pada `BLOCKED`; jangan mengganti dengan karakter rekaan atau melaporkan implementasi.

## 8. Kriteria penerimaan

Proof dinyatakan berhasil hanya jika seluruh yang berlaku terbukti:

- Source, `characterId`, hash, rig map, engine, dan adapter match dengan artefak yang diuji.
- Aksi yang dipilih dinyatakan `SUPPORTED` dan bekerja pada rig nyata; profil v1.2 hanya bila kompatibel serta dipilih secara eksplisit.
- Perubahan cue/aksi tidak mengubah hash geometri/rig kanonis.
- Waktu berasal dari satu owner; action pose deterministik pada input/waktu sama dalam tolerance yang dideklarasikan.
- Root trajectory hanya diterapkan sekali; nilai placement nonzero tidak direset oleh evaluasi pose.
- Character transient, scene-local, dan persistent game state terpisah; reset/scene switch tidak membocorkan state/resource.
- Contact diuji terhadap provider aktual dan tolerance yang ditetapkan bila scene integration termasuk scope.
- Bukti dan status E/C/S serta C/E/I dilaporkan terpisah; gate yang tidak dijalankan `NOT_TESTED`.
- Installer/validator yang ada tetap kompatibel; tidak ada perubahan status/adopsi kontrak atau klaim runtime dari validasi statis.

## 9. Dependency dan risiko regresi

**Dependency:** canonical asset yang nyata; source engine/adapter; runtime time authority; compatibility/version metadata; environment provider/tolerance jika grounding diperlukan; dan persetujuan owner untuk perubahan karakter.

**Risiko:** source hash berubah tanpa versioning; action ID/parameter mapping tidak kompatibel; adapter mengubah root dan scene menggandakan trajectory; pose evaluator mereset world placement; profile humanoid dipaksakan; state persistent tertukar dengan state scene; disposal menghapus resource shared; klaim manifest salah dianggap bukti runtime.

Mitigasi: versioned records, compatibility check saat `BIND`, snapshot hash sebelum/sesudah, satu root/time owner per context, targeted Level E/C/S dan Spatial C/E/I, serta rollback melalui asset/adapter revision—not destructive source overwrite.

Installer, validator, skill source, dan kontrak yang ada dipertahankan tanpa perubahan. Tidak ada kontrak proposed yang diadopsi.

## 10. Keputusan yang diminta sebelum implementasi

Persetujuan diperlukan untuk: (1) data model/capability record minimum; (2) NB_02 sebagai kandidat, setelah source/runtime/adapter diberikan; (3) runtime/engine pemilik yang akan menyediakan clock dan root owner; (4) kebutuhan persistent gameplay state dan batasnya; (5) action serta environment/tolerance untuk proof pertama.

Sampai keputusan dan dependency tersedia, proposal ini tidak mengotorisasi implementasi. **Status proof: BLOCKED.**
