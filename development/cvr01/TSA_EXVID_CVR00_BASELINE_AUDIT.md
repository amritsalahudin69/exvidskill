# TSA — EXVID-CVR-00 Baseline Audit
Tanggal: 30 Desember 2026. Status: AUDIT COMPLETE / CVR MISSING / PROPOSAL NOT ADOPTED.

## 1. Scope dan baseline
Audit read-only atas ZIP exvidskill-main.zip yang diberikan pengguna. Versi manifest 1.0.0; komentar arsip mencatat commit f76aaa44490265f15eddb7243c61ba7f6b20a0b7. SHA-256 ZIP: 2afbb83821e4e336b6c793a06b00396eee92883bf5d4e598bc8c95dc83da2acd. Ini snapshot repo, bukan klaim identitas ZIP distribusi Stable. Tidak ada akses Git remote atau audit terhadap pemasangan global aktual. TSA CLI tidak tersedia di lingkungan pemeriksaan; prinsip TSA diterapkan secara manual, hanya dependency cone terkait.
Target: kemampuan membangun karakter baru dari gambar, bukan memperbaiki motion, renderer, atau instalasi. Tidak ada perubahan source, manifest atau fixture; tidak ada produksi/render.

## 2. Evidence aktual
- CRC ZIP valid; 123 file aktual, termasuk manifest; 117/117 entri manifest cocok ukuran dan SHA-256. Lima file di luar manifest: TSA_EXVID_PEO09_STABLE_RELEASE_REPORT.md dan empat cache .pyc di tsa_tools/__pycache__/. Inventaris ZIP tidak identik dengan inventaris paket rilis.
- Python 3.12.16: 82/82 reference core tests dan 39/39 tooling tests lulus pada ekstraksi lokal Linux. Validator biasa: lima warning provenance historis/eksternal, nol error. Strict exit 1. check_provenance.py PASS terhadap baseline, bukan waiver atau release authorization.
- Native agent discovery, browser visual, konstruksi image-to-3D, interoperabilitas provider: NOT_TESTED. Tidak ada gambar referensi asli, GLB, glTF, BLEND, OBJ, PNG atau JPG dalam arsip (pemeriksaan ekstensi). Tidak ada pengukuran resource atau kualitas visual.

## 3. Temuan akar gap arsitektur
| ID | Temuan dari source | Dampak |
|---|---|---|
| CVR-G01 | buildcharacter/SKILL.md:10–27 memilih kontrak motion/spatial dan konversi dari aset 3D; workflow mulai dari source, body plan, rig, lalu implementasi. Tidak ada cabang input gambar atau tahapan pengukuran visual. | Agent dapat langsung mengarang parameter geometri atau menganggap input 3D wajib. Ini risiko berdasarkan kontrak, bukan bukti log agent tertentu. |
| CVR-G02 | buildcharacter/TSA_UNIVERSAL_3D_ASSET_TO_THREEJS_CONTRACT_v1.1.0_NATIVE.md:9 menyatakan terpisah dari TSA Image-to-Three.js character reconstruction workflow. Baris 15, 44–67 mengatur ekstraksi vertex/index dari aset 3D nyata. Workflow image-to-Three.js yang dirujuk tidak ditemukan di paket. | Konversi aset 3D tidak dapat dipakai sebagai algoritme inverse reconstruction dari gambar. Jangan melonggarkan proteksi konversi presisi; tambahkan rute independen. |
| CVR-G03 | buildcharacter/MASTER PROMPT — REALISTIC 3D PRODUCTION.md §1 memberi sasaran permukaan organik, PBR, skala dan lighting; §2–4 fokus reuse, motion dan gate. File 01/02 hanyalah amendment master yang tidak lengkap; 00_README_AND_MIGRATION.md meminta baseline master aktual. | Tidak ada metode pengukuran kontur, landmark, kedalaman, penampang, perincian anatomi/aksesori atau konstruksi permukaan. |
| CVR-G04 | exvidskill_registry_candidate/exvidskill_registry/registry.py CharacterRegistry.register_asset, _make_revision: menyimpan path/hash, identity, bodyPlan, provenance, rigRef dan capabilityRef. CLI register mengharuskan aset existing. Tidak ada generator mesh. | Registry bisa mereuse hasil jadi, tidak bisa menghasilkan karakter dari gambar atau menyimpan struktur segment/volume sebagai fungsi bawaan. |
| CVR-G05 | faceexpretion/14_boy_obby_adventurer_6contract_v3.html:269–292 beveledBox dibentuk dari persegi + ExtrudeGeometry; :423–433 kepala dan rambut berbentuk beveled box berukuran eksplisit; :456–503 mata berupa CircleGeometry dan mulut TorusGeometry/CircleGeometry. Tujuh HTML baseline dan satu demo memakai konstruksi native/primitive; tidak ditemukan pemuatan GLTFLoader/OBJLoader. | Native procedural construction sudah ada untuk gaya karakter tertentu, tetapi tidak ada data pengukuran dari gambar yang menggerakkannya. Bentuk blocky cocok untuk gaya ini, bukan kesalahan intrinsik atau template universal. Visual fidelity terhadap gambar asli tidak dapat diaudit karena gambar sumber tidak disertakan. |
| CVR-G06 | validation_planner.py _TEST_TARGETS (sekitar baris 151–174) memetakan character_identity_geometry ke test_registry.py; test_registry.py setUp menulis b'synthetic registry fixture only'. | PASS registry tidak menguji bentuk mesh, siluet, volume, material atau kemiripan. Planner memang hanya memilih kewajiban dan bukti, bukan menjalankan pengujian visual. |
| CVR-G07 | buildcharacter/SKILL.md:29 mewajibkan sibling execution untuk relative references; installer saat ini memasang package project-local. | Konstruksi karakter statis seharusnya tidak memerlukan motion atau renderer tertentu. Independensi CVR dan distribusi global perlu dipisahkan dari tugas ini; jangan mengubah installer sekarang. |

## 4. Capability matrix
| Capability | Status pada snapshot |
|---|---|
| Registry, revision, source hash dan reuse | IMPLEMENTED_AND_VERIFIED (fixture/unit) |
| Native konstruksi aset existing GLB/glTF/BLEND → Three.js | CONTRACT_ONLY sebagai workflow universal; extractor packaged tidak ditemukan |
| HTML procedural character | IMPLEMENTED; visual fidelity ulang NOT_TESTED |
| Material PBR dan procedural bevel/extrusion | IMPLEMENTED pada HTML khusus; bukan library rekonstruksi universal |
| Analisis gambar, segmentasi berbasis referensi, landmark | MISSING sebagai pipeline/core |
| Multi-view input alignment / simulated lookaround | MISSING |
| Volumetric matrix, per-segment sections, surface fitting | MISSING |
| Library parametrik generik untuk reconstruction | MISSING |
| Incremental geometry mutation per segment + cache | MISSING; registry revisi tetap tersedia |
| Geometric fidelity measurement | MISSING; native conversion hanya menetapkan kontrak fidelity pada sumber 3D |
| Motion/rig profile, facial, sequencing | IMPLEMENTED_AND_VERIFIED sebatas numeric synthetic fixtures |
| Binding motion/facial ke mesh nyata | NOT_TESTED / adapter eksternal belum tersedia |

Kesimpulan: bottleneck arsitektural adalah layer analisis dan konstruksi sebelum registry/rig. Penyebab seluruh kegagalan visual produksi sebelumnya belum terbukti: tidak tersedia pasangan input, source output buruk, log agent, dan render pembanding dalam ZIP ini. PEO menguatkan bagian pasca-konstruksi; bukan bukti adanya generator karakter.

## 5. Modal yang dipertahankan
REUSE: CharacterRegistry, revision approval, resolver, transform matrices pada adapter.py, profil rig opsional, expression/viseme semantics, facial templates, selective planner, spatial contact dan ownership. Matrix transform rig tidak sama dengan matriks volume. Jangan menulis ulang /execution, TSAVSkill, VIDSOFT, atau renderer. Konversi model 3D dan rekonstruksi gambar merupakan mode berbeda.

## 6. Arah CVR (usulan, belum diadopsi)
1. ROUTE input: existing 3D → existing conversion; image(s) → CVR; existing approved character → reuse; tanpa referensi → desain original hanya jika diminta.
2. Reference record: hash input, view/camera (perspective atau orthographic), landmark, silhouette/mask, scale ratio, serta provenance OBSERVED / INFERRED / USER_APPROVED. Ukuran absolut tidak boleh ditebak.
3. Segment graph: ID stabil, parent, kontur, batas/attachment, material, overlap dan bagian teroklusi; body plan tidak dipaksa humanoid. View tambahan simulasi adalah hipotesis konsisten dengan referensi, bukan pengukuran independen. Satu gambar tidak menentukan volume unik.
4. Volumetric representation: frame lokal, pusat, orientasi, dimensi, penampang sepanjang sumbu, kurva/mesh volume atau SDF jika dibutuhkan. Hindari matriks voxel padat jika loft/sweep cukup. Fitting silhouette/landmark antartampilan dapat memperbaiki estimasi tetapi tidak menjamin detail tersembunyi.
5. Procedural geometry core: indexed mesh, loft, sweep, extrusion, bevel, deformation dan surface material secara bertahap sesuai segmen. Pilih resolusi lokal sesuai kebutuhan detail; pisahkan detail geometry dari texture/material. Editable parameter source sebagai sumber generasi; output native bukan sprite atau viewer.
6. Visual comparison: render sudut yang sama dengan input, landmark error relatif tinggi karakter, silhouette IoU bila mask tersedia, detail close-up dan penilaian user; cek turntable asli satu mesh untuk konsistensi bentuk. Jangan menggunakan view sintetis sebagai ground truth. Topologi dan kualitas visual berbeda dari registry PASS. Ambang tidak dikunci sebelum pilot.
7. Revision: ubah hanya segment terdampak dan rebuild dependent surfaces, simpan artefak accepted; register output canonical sesudah acceptance. Bind rig hanya bila diperlukan; independen dari scene/camera/timeline produksi.

## 7. Rekomendasi milestone
- CVR-01: satu gambar karakter original yang disetujui pengguna; analisis referensi, segmentation, view hypothesis, matriks volume. Satu artefak proof, bukan proposal panjang.
- CVR-02: proof konstruksi native berdasarkan data CVR-01. Buat mesh nyata, render referensi vs hasil dan turntable; perbaiki segmen yang keliru, bukan tambah validasi administratif.
- CVR-03: reuse metode geometri pada karakter berbeda; buktikan parameter bukan template, partial update dan resource terukur.
- CVR-04: setelah kualitas diterima, integrasikan route CVR ke /buildcharacter dan registry existing; provider independen, lalu regression secukupnya.

Tidak mengunci bahasa, dependency, format provider, atau versi rilis sebelum pilot. Jangan hanya menambah prompt dan mengklaim core sudah bisa membangun. Jangan memulai implementasi pada audit ini.

STOP: audit selesai; menunggu brainstorm/persetujuan CVR-01. Tidak ada perubahan source Stable.
