# TSA — EXVID-PEO-01: Audit Core Character & Execution

**Tanggal:** 2026-12-22
**Repository:** `C:\Users\HWI-ADMIN\Documents\amritsalahudin\hehehe\exvidskill`
**Baseline:** `67ce95fdd970266af835f5263b817b16b507b760` (`2026-12-21`, `rilis fresh`)
**Worktree saat awal audit:** bersih; tidak ada release tag
**Status audit:** pemeriksaan statis kontrak dan tooling. Tidak menjalankan runtime, scene, renderer, atau skill eksternal.

## Kesimpulan

EXVIDSkill saat ini adalah **framework agent berbasis kontrak dengan tooling packaging dan validasi statis yang executable**, bukan runtime karakter atau mesin eksekusi scene mandiri. Ia mendokumentasikan cara mempertahankan karakter kanonis, mendeklarasikan kemampuan, mengoordinasikan aksi, dan melakukan validasi terbatas. Repository tidak menyediakan registry karakter executable, motion engine, adapter karakter, action sequencer, state store, spatial solver, renderer, atau resource manager produksi.

Perubahan aksi **tidak otomatis mengharuskan rebuild karakter/rig**: kebijakan yang tertulis adalah `REUSE → EXTEND → BUILD`, dengan perubahan terkecil pada kapabilitas yang kurang. Namun itu adalah panduan, bukan otomasi. Agent harus memeriksa asset dan runtime target untuk memastikan aksi tersedia. Tidak ada pengukuran penghematan resource atau context.

## Baseline dan validasi aktual

- HEAD `67ce95fdd970266af835f5263b817b16b507b760`, worktree bersih saat audit dimulai, tanpa tag release.
- File implementasi terlacak di `tsa_tools/` adalah Python validator, installer, provenance checker, dan tests; tidak ada file runtime `.js`, `.ts`, atau `.html` yang terlacak.
- Unit tests tooling: **37/37 PASS**.
- `validate_tsa.py`: **0 error, 5 warning, exit 0**.
- `validate_tsa.py --strict`: **exit 1** karena warning.
- `check_provenance.py`: **PASS (review candidate)**; bukan strict PASS atau otorisasi release.
- Tidak ada pengujian browser, Three.js, motion, ground contact, asset conversion, film/game, atau integrasi renderer.

## Arsitektur yang ada

1. **`/buildcharacter`** memiliki tanggung jawab identitas dan kapabilitas karakter: inspeksi source, body plan, rig, aksi, kontak spasial, dan bukti. Entry point menyatakan ia panduan kontrak, bukan automatic rigging engine/renderer (`buildcharacter/SKILL.md`, Workflow).
2. **Universal Motion v1.1.0** memisahkan shared motion engine, character adapter, dan scene orchestrator. Adapter memetakan aksi ke rig nyata; scene mengoordinasikan trajectory, grounding, kamera, dan timing (`execution/motionnadfilem/03_CHARACTER_MOTION_CONTRACT_v1.1.0.md`, §§2–3).
3. **Spatial & Ground Contact v1.1.0** menetapkan: karakter memiliki geometri/rig/profil kontak, environment menyediakan data permukaan, scene menangani placement/grounding/collision (`buildcharacter/04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md`, §§5–7).
4. **`/execution`** mengonsumsi Story Bible/brief dan kapabilitas karakter yang disetujui. Bukan runtime/renderer mandiri dan tidak boleh membuat scene, kamera, atau clock tandingan (`execution/SKILL.md`).
5. **Film Execution dan Story Bible Execution** mendefinisikan urutan, cue, waktu, ownership, dan acceptance sebagai instruksi/kontrak; implementasi scene dan runtime memerlukan kemampuan produksi terpisah (`execution/motionnadfilem/TSA_MASTER_FILM_EXECUTION_v2.0.0.md`; `TSA_STORY_BIBLE_TO_PRODUCTION_EXECUTION_CONTRACT_v1.1.0.md`, §§3–8).

**Pemisahan motion dipertahankan:** `MOTION_AUTHORITY.md` menetapkan Universal Motion v1.1.0 untuk semantik bersama. Profil humanoid procedural v1.2 adalah profil implementasi kondisional, hanya untuk rig yang kompatibel dan pemilihan/adopsi eksplisit. Tidak mewajibkan anatomi humanoid. File motion lama di jalur Build Character adalah compatibility pointer, bukan authority kedua.

## Matriks kapabilitas

*Executable* berarti implementasinya tersedia di repository; *contract-only* berarti hanya persyaratan/interface; *partial* berarti tooling atau sebagian perilaku tersedia; *missing* berarti mekanisme operasional tidak tersedia.

| Kapabilitas | Status | Bukti dan batas |
|---|---|---|
| Identitas karakter persisten | **Contract-only** | Source kanonis, identitas, path/hash harus dipertahankan; tidak ada katalog/database identitas (`buildcharacter/SKILL.md`, Workflow 1; `MOTION_AUTHORITY.md`). |
| Reuse geometri dan rig | **Contract-only** | Kontrak konversi native menjelaskan reuse source; tidak ada converter, loader rig, atau runtime asset (`TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.1.0_NATIVE.md`). Kontrak GLB adalah draft. |
| Registry kapabilitas karakter | **Missing** | Motion meminta deklarasi/manifest, tetapi menyebut manifest bukan bukti; tidak ada schema loader, registry, atau query API (Motion §§3–4; `02_AGENT_MASTER...`, §F). |
| Reusable motion/action | **Contract-only** | Semantik aksi, tempo, state, dan interface controller dijabarkan; engine, clip, pose evaluator, serta adapter tidak disertakan (Motion §§2–9). |
| Sequencing aksi | **Contract-only** | Story Bible/Film Execution menetapkan cue dan timing; tidak ada scheduler/dispatcher executable. Core event/time drafts berstatus `PROPOSED / NOT ADOPTED`. |
| Persistensi state karakter/game | **Partial / mostly missing** | Motion mensyaratkan deterministic pose/reset. Pemisahan persistent dan scene-local state berada di lifecycle draft proposed; tidak ada state store/checkpoint/replay runtime (`execution/corehandling/03_DOMAIN_LIFECYCLE_HANDSHAKE.md`). |
| Modifikasi karakter inkremental | **Contract-only** | Workflow menetapkan `REUSE → EXTEND → BUILD`, patch terkecil, dan preservasi kanonis; tidak ada incremental modeling/build system. |
| Ground contact/spatial | **Contract-only** | Spatial contract menetapkan provider, ownership, ukuran, dan gate; provider/solver/collision implementation tidak tersedia (`04_SPATIAL_GROUND_CONTACT_CONTRACT_v1.1.0.md`, §§5–12). |
| Eksekusi renderer-independent | **Partial / conditional** | Execution mengizinkan backend kompatibel non-HTML, tetapi Motion/Spatial tetap menyebut Three.js. Tidak ada adapter interoperability lintas renderer. |
| Resource/context consumption | **Missing as implementation/measurement** | Ada aturan ownership/disposal dan scope validasi, tetapi tidak ada manager produksi atau benchmark resource/context. |
| Packaging dan validasi statis | **Executable** | Installer menyalin dua skill, memeriksa hash, dan menolak instalasi parsial/divergen; validator memeriksa kontrak statis. 37 tests lulus. Ini bukan validasi runtime (`tsa_tools/install_skills.py`, `validate_tsa.py`, `tsa_tools/README.md`). |

## Apakah perubahan aksi memerlukan rebuild?

**Tidak menurut arsitektur yang dimaksud.**

- Jika engine, rig, dan adapter sudah mendukung aksi: **REUSE**.
- Jika pemetaan/control karakter kurang: **EXTEND** adapter terkecil yang bertanggung jawab.
- **BUILD** shared engine hanya setelah dependency cone diperiksa dan tidak ada engine yang sesuai.
- Rebuild geometri/rig bukan langkah default; pertimbangkan hanya jika brief tidak dapat dipenuhi melalui kontrol/adaptasi non-destruktif dan otorisasi identitas diperoleh.

Tetapi repository tidak memiliki karakter/runtime untuk membuktikan kapabilitas konkret. Tanpa registry executable, agent harus memeriksa rig dan API tiap target. Ini bisa menambah context per tugas, meskipun kedua skill sudah mengarahkan pembacaan kontrak secara progresif dan terbatas.

**Akar hambatan reuse:** arsitektur reusable berhenti pada layer agent/kontrak. Discovery capability, implementasi motion, persistensi, scene binding, dan resource lifecycle diserahkan ke runtime proyek yang belum disertakan.

## Status kontrak dan batas otoritas

- Motion v1.1.0 dan Spatial v1.1.0 menyebut diri *Revised production standard*; itu tidak mengesahkan runtime.
- Film Master Execution v2.0.0 adalah *Universal execution master — baseline*, yaitu instruksi, bukan film runtime.
- Story Bible to Production v1.1.0 adalah *Production baseline with EP02 evidence-led amendments* untuk handoff produksi dalam cakupannya.
- Tiga kontrak `corehandling`, tiga `gameplayexecution`, dan empat `presentationhandling` berstatus **`PROPOSED / NOT ADOPTED`**. Tidak otomatis menjadi authority.
- Profil humanoid v1.2 kondisional. GLB export masih draft. Provenance baseline berstatus review candidate dan tidak menghapus warning atau mengubah strict exit.

| Domain | Memiliki | Bukan pemilik |
|---|---|---|
| Build Character / asset kanonis | Identitas, geometri, body plan, rig, kapabilitas adapter, pose lokal, profil support | Story/scene, kamera, renderer, data environment |
| Shared Motion Engine | Semantik aksi, tempo/state, evaluasi deterministik | Rekonstruksi karakter kanonis, anatomi universal |
| Execution / integrasi scene | Pemilihan aksi/cue, koordinasi timing, handoff integrasi dan delivery | Rebuild rig diam-diam, root motion ganda, renderer/kamera/clock tandingan |
| Environment/provider | Permukaan walkable dan query spasial aktual | Artikulasi karakter atau support point rekaan |
| Scene/runtime provider | Assembly scene, placement/trajectory dan koordinasi kamera/runtime sesuai ownership | Mengganti authority karakter kanonis |

Pembagian ini terdokumentasi; koeksistensi runtime dengan provider eksternal belum diuji.

## Reuse yang dapat dimanfaatkan

1. Dua skill sibling dan pemilihan kontrak progresif menghindari keharusan memuat seluruh kontrak untuk setiap tugas.
2. Shared motion semantics + adapter spesifik karakter adalah pola **build once, animate many**, jika runtime proyek benar-benar menyediakan engine dan adapter.
3. Hash source, manifest, dan gate E/C/S serta C/E/I dapat membatasi validasi ke dependency yang berubah; belum ada cache reuse otomatis.
4. Installer/validator tooling telah diuji untuk integritas paket dan teks, bukan produksi.

## Rekomendasi independent core — proposal, bukan implementasi

- Jika konsumen memerlukan registry, buat capability record berversi dan terikat asset ID/source hash: body plan, rig map, actions, adapter/engine compatibility, root policy, axes/units, dan contact profile. Manifest tetap deskriptif sampai ditautkan ke bukti conformance.
- Definisikan satu interface cue/action dan time-mode owner; gunakan clock scene atau simulation tick yang ada, bukan clock global kedua.
- Tempatkan pose mapping dalam adapter; trajectory, environment query, kamera, dan shot timing di luar asset kanonis.
- Pisahkan state persisten dari transform/resource scene-local.
- Reuse hasil validasi berdasarkan hash source/engine/adapter/provider dan invalidasi hanya gate terdampak; jangan mewariskan PASS ke karakter/integrasi lain.
- Implementasikan hanya terhadap runtime target nyata setelah audit dependency cone; jangan membangun engine, event bus, atau database generik tanpa kebutuhan konsumen.

## Risiko backward compatibility

- Dua path bernama `03_CHARACTER_MOTION_CONTRACT_v1.1.0.md` memiliki peran berbeda. Ikuti `buildcharacter/MOTION_AUTHORITY.md`; jangan perlakukan compatibility pointer sebagai spesifikasi kedua.
- Method controller Motion bisa berupa equivalent behavior; menganggap API tersebut sudah ada berisiko merusak integrasi.
- Perubahan root-motion owner dapat menggandakan translasi atau mereset placement world.
- Memaksakan profil humanoid v1.2 dapat merusak rig non-humanoid/berbeda; angka contoh bukan default universal.
- Perubahan origin, unit, atau contact profile tanpa surface provider aktual dapat menyebabkan floating/penetration.
- Adopsi otomatis draft event/time/lifecycle/gameplay/presentation dapat konflik dengan API project yang diterima.
- Manifest tanpa version/hash binding berisiko stale dan memberi klaim readiness palsu.

## Urutan milestone yang disarankan

1. **Authority inventory:** tetapkan motion source kanonis, status adopsi, dan konvensi asset ID/hash.
2. **Reuse satu karakter nyata:** audit asset, runtime, aksi tersedia, root owner, dan spatial provider; jangan mulai dengan engine baru.
3. **Capability record minimal:** tambahkan hanya jika konsumen memerlukan registry; verifikasi terhadap rig aktual.
4. **Adapter/action reuse:** uji satu aksi di engine yang ada, lalu reuse pada karakter kompatibel kedua; pertahankan jalur non-humanoid.
5. **Sequence/state integration:** hubungkan cue ke timeline/simulation owner yang sudah ada; uji reset/replay dan persistensi. Draft coordination hanya setelah keputusan adopsi.
6. **Spatial/resource integration:** sambungkan provider nyata dan lifecycle resource; uji contact, repeat placement, disposal, serta resource borrowed/shared.
7. **Bounded evidence:** jalankan gate engine/character/scene yang relevan; catat hash dan hasil runtime, visual, contact. Biarkan gate yang belum berjalan `NOT_TESTED`.

## Hasil akhir

**PARTIAL.** Kebijakan reuse, batas domain, semantik aksi, acceptance motion/spatial, installer, dan validator statis tersedia. **Independent executable character/execution core belum ada**: registry kapabilitas, reusable action runtime, persistensi state, adapter scene/runtime, dan pengukuran resource masih missing atau contract-only. Tidak ada klaim runtime, interoperabilitas, atau penghematan resource.

Tidak ada source skill, kontrak, atau runtime yang diubah. File ini adalah satu-satunya file yang dibuat oleh audit. Tidak ada commit/push.
