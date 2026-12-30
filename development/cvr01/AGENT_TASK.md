# TSA — EXVID-CVR-01 Reference Analysis & Volumetric Representation

## Objective
Buat satu proof aktual bagaimana gambar referensi diterjemahkan menjadi segment graph, landmark, multi-view hypotheses dan matriks volume yang dapat digunakan CVR-02 untuk membangun mesh. Ini R&D /buildcharacter, bukan produksi film atau penulisan ulang EXVIDSkill.

## Root, baseline dan input
Jalankan agent dari root repository EXVIDSkill aktif. Gunakan TSA dan source /buildcharacter repo tersebut. Baca ARCHITECTURE_AND_ROADMAP.md untuk memahami seluruh roadmap, lalu CVR-00 audit untuk baseline. Jangan ulangi audit seluruh repo. Verifikasi identitas baseline dan changed surface yang relevan saja. Input pilot: references/front.png adalah gambar original yang dibuat khusus untuk riset ini; references/side-back-hypotheses.png merupakan simulasi dari front, bukan hasil pengukuran 3D. Kedua gambar adalah immutable. Lihat REFERENCES.md.

Output: development/cvr01/ (jika input kit ditempatkan di situ, tulis hasil di subfolder results/ agar tidak menimpa input). Stable baseline tidak diubah.

## Task
1. Lihat gambar aktual. Identifikasi body plan, siluet, landmark, warna/material, detail identitas dan asimetri. Buat peta segmen dengan ID dan relasi (contoh: kepala/rambut/wajah, leher, badan, pakaian terpisah, anggota badan, tangan/jari, boots, tas, scarf, strap; sesuaikan gambar). Simpan kontur/landmark berbasis koordinat piksel asli, bukan hanya deskripsi. Gunakan anotasi manual bila agent vision mampu; jangan berpura-pura mempunyai model segmentasi otomatis.
2. Selaraskan front dengan side/back hypothesis (frame/pivot, skala tinggi, orientasi dan landmark). Catat kontradiksi desain, pose dan perspektif. Front adalah otoritas desain. Gunakan hipotesis untuk kedalaman, bagian belakang dan occlusion; jangan memperlakukan simulasi sebagai ground truth. Jika tidak tersedia kemampuan melihat gambar, hentikan analisis dan nyatakan BLOCKED dengan jelas; jangan membuat angka tebak tanpa melihat input.
3. Buat representasi volume numerik pada tiap segmen utama: local frame, titik pusat/centerline, dimensi & skala relatif, ordered cross-sections dan kontur atau parameter surface yang benar-benar cukup untuk konstruksi (bukan hanya bounding box). Untuk detail tidak volumetrik, tentukan keputusan mesh/texture/material dengan alasan. Rekam attachment antarsegmen dan profil asimetri, distribusi volume, ketebalan pakaian serta material. Gunakan tinggi karakter sebagai unit relatif, bukan ukuran fisik tanpa bukti. Bedakan setiap estimasi dengan observation/hypothesis dan source/view yang digunakan. Gunakan metode efisien sesuai bentuk; tidak wajib voxel, model AI khusus atau dependency baru.
4. Buat pengolahan data yang dapat dijalankan ulang: skrip kecil mengonversi anotasi piksel ke koordinat relatif, memvalidasi references/segments, menghitung section parameters atau parameter volume dari anotasi, lalu menghasilkan data JSON. Gunakan standard-library first. Jangan mengisi JSON kosong atau hardcode satu template tubuh dalam algoritme. Buat overlay/contact-sheet actual yang menunjukkan hubungan data dengan gambar referensi (label/contour/landmark; plot volume bila bermanfaat). Tidak perlu membangun aplikasi lab/server baru.
5. Periksa apakah per-segment profile dapat dipakai untuk membangun geometri pada CVR-02. Nyatakan bagian yang masih kurang (termasuk bahan tersembunyi, thickness/depth uncertainty). Berhenti setelah menghasilkan proof data; jangan membangun full character mesh, native renderer, atau rig dulu.

## Minimal deliverable
- results/reference_analysis.json — views, source hashes, image dimensions, normalization, landmarks & source provenance.
- results/segments.json — stable segment IDs, parent/attachment, actual annotations, shape/material/detail.
- results/volumetric_profile.json — ordered sections/shape parameters, centers/frames, uncertainty, versioned reference binding (boleh satu data file terpadu jika lebih efisien; dokumentasikan).
- results/measurement.py atau program CLI ekuivalen + cara menjalankan.
- results/analysis_overlay.png atau offline HTML/SVG inspection overlay (tidak perlu web server); gunakan gambar dan data aktual.
- results/TSA_EXVID_CVR01_VOLUME_REPORT.md — temuan, bukti aktual, keterbatasan, parameter/kontrak yang dibutuhkan CVR-02, source path, changed files, status ringkas Bahasa Indonesia.

## Validation
Validasi terarah saja: anotasi berada dalam batas gambar; segment ID dan relasi valid; normalized dimensions, section positions, widths/depths dan attachments konsisten/finite; output deterministic saat input sama; source hashes tetap sama; inspect overlay terhadap front aktual. Jangan mengklaim akurasi 3D, visual fidelity mesh, automatic segmentation, pose, animasi atau native provider bila belum diuji. Catat actual processing time bila mudah diukur; jangan mengarang token/resource savings.

## Keep / Forbidden
Preserve canonical /buildcharacter, /execution, registry, motion/rig, facial, fixtures, TSAVSkill dan VIDSOFT. Tidak memakai Blender sebagai syarat, tidak mengambil alih skill lain, tidak menambah dependency tanpa justifikasi, tidak full-repo scan, tidak membuat banyak variasi gambar atau evidence redundan. Tidak commit, push, release, atau promosi shared knowledge. Jangan menjalankan CVR-02.

## Stop
Simpan hasil dan roadmap sebagai handoff project-local TSA. Laporkan PASS / PARTIAL / BLOCKED untuk CVR-01 saja. Tunggu user acceptance sebelum CVR-02. Bahasa Indonesia, singkat.
