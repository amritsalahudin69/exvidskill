# TSA — EXVID-CVR-01 Volume Reconstruction Proof

Status: **PASS** untuk scope data/anotasi CVR-01; mesh, visual fidelity 3D dan rigging belum dilakukan.

## Ringkasan Aktual

CVR-01 menghasilkan pipeline pengukuran ulang yang membaca anotasi manual dan dua gambar referensi, lalu menghasilkan JSON numerik serta overlay PNG. Gambar front digunakan sebagai otoritas desain. Gambar side/back hanya diperlakukan sebagai hipotesis, bukan pengukuran 3D.

Hasil aktual:

- 21 segment stabil dengan ID, parent, jenis, material, provenance dan polygon piksel.
- 34 landmark, termasuk 26 landmark front observed dan landmark side/back inferred.
- 11 profil volume dengan ordered cross-section, center, width, depth, shape dan uncertainty.
- 34 anotasi polygon untuk validasi data; tidak ada segmentasi otomatis atau landmark model.
- Overlay PNG 2560×1536 menampilkan polygon, landmark dan hubungan terhadap kedua gambar pilot.
- Proses deterministik: tiga JSON dan satu PNG menghasilkan SHA-256 sama saat dijalankan dua kali.

## Sumber dan Hash

- `development/cvr01/references/front.png`
  - SHA-256: `08fc94c82bb0322e21d611b19a2acc75a41ffddecc20d965ff6dcc5bc92bbccc`
  - 1024×1536; PRIMARY_REFERENCE
- `development/cvr01/references/side-back-hypotheses.png`
  - SHA-256: `1097a20a08914a77a6d0bbabc0e548e3c2a5b0ca14cb11817b77e0f911c14235`
  - 1536×1024; INFERRED_VIEWS

## Identitas Visual yang Diamati

Karakter pilot menunjukkan:

- Siluet dewasa bergaya sculpted, rambut merah gelap berlapis, mata coklat, wajah tertawa/memakai senyum.
- Atasan denim biru, scarf mustar berlapis, shirt putih, kemeja terbuka dan sabuk coklat.
- Celana panjang coklat dengan volume kaki dan cuff di atas boots.
- Boots coklat bertali dengan sole tebal.
- Tas kulit mustar kiri-frontal, strap diagonal melewati dada, dan buckle logam.
- Scarf dan strap memiliki material/volume terpisah dari tubuh.
- Proporsi tangan terlihat tanpa semua joint finger dapat dipastikan dari satu view.

## Representasi Volume

Frame volume memakai unit relatif `characterHeight`, dengan karakter foot plane sebagai `y=0`, mahkota sebagai `y=1`, dan sumbu front-left-to-right untuk x. Section profile mencakup head, neck, torso, pelvis, kedua leg, kedua boot, bag, scarf dan strap.

Metode shape yang direkam:

- Elliptic loft untuk head, neck, torso dan pelvis.
- Tapered sweep untuk kedua leg.
- Lofted round box untuk boot.
- Rounded loft untuk bag.
- Thin cloth loft untuk scarf.
- Curved strip untuk strap.

Volume ini adalah parameter konstruksi kandidat, bukan hasil fitting geometri atau scan. Head dan bag beruncertainty `HIGH`; bagian lain sebagian `MEDIUM`.

## Artefak

- `development/cvr01/results/source_annotations.json`
- `development/cvr01/results/measurement.py`
- `development/cvr01/results/reference_analysis.json`
- `development/cvr01/results/segments.json`
- `development/cvr01/results/volumetric_profile.json`
- `development/cvr01/results/analysis_overlay.png`
- `development/cvr01/results/TSA_EXVID_CVR01_VOLUME_REPORT.md`

Cara menjalankan:

```powershell
python -B development/cvr01/results/measurement.py --source-dir development/cvr01/references --output-dir development/cvr01/results
```

## Validasi Aktual

- Anotasi diuji berada dalam batas gambar front dan composite side/back.
- 21 ID segment unik dan relasi parent/path dasar tervalidasi.
- 34 landmark memiliki ID unik.
- Width, depth, position dan center bernilai finite/nonnegative.
- Section position terurut pada frame foot-to-crown.
- Sumber front dan side/back memiliki hash yang cocok terhadap metadata.
- JSON valid dan deterministik.
- Overlay aktual diinspeksi terhadap front dan hypothesis; polygon, landmark serta hubungan side/back terlihat.

## Keterbatasan

- Tidak ada segmentasi ML; semua polygon dan landmark adalah anotasi manual.
- Tidak ada depth ground truth, model scan, camera calibration atau view kedua yang terukur.
- Kepala belakang, bagian dalam ears, mata/bola mata, lipatan baju belakang, seat trousers, inner crotch, sisi hidden hand/finger, rear boot dan rear bag belum terukur.
- Bentuk hand tidak mempersembahkan finger topology terpisah yang pasti.
- Tidak menguji visual fidelity mesh, silhouette IoU, ray/mesh occupancy, topology, rig, motion atau native provider.
- Processing time dan resource savings tidak diukur.

## Kebutuhan CVR-02

- Sumber geometry: profile sections yang binding ke front hash dan annotation revision.
- Pembangun surface: elliptical loft/sweep/rounded loft/curved strip yang native-core-first.
- Aturan pemisahan: base volume, clothing, detail, hair, accessory dan surface detail.
- Unknown region policy: mesh hypotheses harus ditandai tidak confirmed, bukan sebagai ground truth.
- Review gate: front render dan turntable/side/back consistency terhadap overlay.

CVR-01 tidak mengubah canonical skill, registry, motion, rig, facial, TSAVSkill atau VIDSOFT dan tidak memulai CVR-02.
