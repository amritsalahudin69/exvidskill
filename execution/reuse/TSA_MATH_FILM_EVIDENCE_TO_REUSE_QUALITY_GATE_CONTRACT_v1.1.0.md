# TSA — MATH FILM EVIDENCE-TO-REUSE QUALITY GATE CONTRACT

**Version:** 1.1.0  
**Status:** Reusable quality and regression contract  
**Scope:** Film/scene matematika semua operator (`+`, `−`, `×`, `÷`, dan operasi lain yang didukung proyek) dengan karakter 3D canonical, animasi, kamera, dan timeline. Tidak terikat EP06.  
**Invocation:** Berlaku ketika suatu pekerjaan secara eksplisit merujuk kontrak ini.  
**Purpose:** Mengubah pelajaran dari kegagalan terdokumentasi menjadi *invariant*, pemeriksaan, bukti, dan batas eksekusi yang reusable; termasuk paritas behavior antarpersamaan lintas operator, bukan menimbun patch atau membuat ulang sistem.

## 0. Filosofi TSA: pengetahuan dari bukti, bukan dari asumsi

Alur wajib: **Goal → Baseline → Minimal Evidence → Diagnosis → Small Reversible Patch → Runtime/Visual Validation → Record Learning → Stop**.

- **FAKTA:** dapat dibuktikan dari source, runtime, tangkapan frame, atau data matematika.
- **INFERENSI:** penjelasan paling masuk akal berdasarkan fakta, tetapi belum dibuktikan sebagai penyebab.
- **HIPOTESIS:** kemungkinan yang perlu diuji; **tidak boleh** langsung dijadikan patch.
- **PASS** hanya jika acceptance yang bersangkutan diuji; **NOT VERIFIED** bila tidak diuji. `syntax PASS ≠ runtime PASS ≠ visual PASS ≠ story PASS`.
- Sebuah *case finding* dinaikkan menjadi aturan universal **hanya jika** ada alasan umum lintas proyek. Jika spesifik episode/aset, simpan sebagai **case note**, bukan larangan global.
- Hindari full-repo audit, rewrite, penggantian asset canonical, atau perubahan baseline stabil. Baca hanya dependency cone dari shot/bug yang gagal.

## 1. Kontrak sumber kebenaran dan precedence

1. **Math truth:** daftar soal dan hasil yang telah disetujui; validasi aritmetika independen dari animasi.
2. **Narrative truth:** tujuan didaktik setiap shot, storyboard dan story bible yang berlaku.
3. **Canonical truth:** file 3D sumber untuk geometri, warna, material, identitas angka, orientasi, bounds, rig/contact, dan kemampuan motion aktual.
4. **Timeline truth:** waktu global/shot, durasi thinking hold, reveal, summary, dan outro.
5. **Runtime truth:** browser yang menjalankan film; screenshot satu frame saja tidak cukup untuk motion.

Jika ada konflik, **jangan diam-diam memilih**; laporkan konflik dan pilih perubahan yang tidak merusak sumber kebenaran lebih tinggi. Kontrak ini **melengkapi** kontrak pra-produksi, motion/cinematic, runtime regression, serta `TSA_NB_CHARACTER_MATH_MOTION_CINEMATIC_CONTRACT_v1.0.0.md` bila digunakan.

## 2. MATH-01 — Operasi harus punya representasi visual yang jujur

**Failure lesson:** persamaan dapat benar sebagai teks, tetapi film hanya memunculkan karakter hasil; proses yang dijanjikan penjelasan tidak divisualisasikan.

### Gate per shot

- Simpan `expression`, `operands`, `operator`, `result`, `pedagogic_goal`, `visual_evidence`, `reveal_event` dalam breakdown/timeline scene.
- **Munculnya karakter hasil bukan bukti telah memperlihatkan operasi.** Jika tujuan shot adalah *mendemonstrasikan* perkalian, tampilkan representasi visual sebelum hasil: mis. `6 × 6` melalui enam kelompok berisi enam, matriks 6×6, atau pengelompokan blok yang sah, lalu bentuk 36. Dua karakter NB 6 boleh digunakan untuk mengenalkan operand, **tetapi dua karakter saja tidak membuktikan 6×6**.
- Jika tujuan shot **hanya mengenalkan square number**, menampilkan NB 36 dengan teks `6 × 6 = 36` boleh sesuai storyboard; **jangan memaksakan animasi perkalian** yang tidak direncanakan. Bedakan tujuan pengenalan dan demonstrasi.
- Untuk penjumlahan empat bilangan sama, tampilkan **empat instance operand yang benar-benar berbeda**, relasi `a+a+a+a=4a`, lalu karakter/representasi hasil bila disyaratkan.
- Validasi operand, jumlah instance, susunan, simbol, urutan reveal, dan jawaban di setiap soal; bukan hanya satu contoh.
- Jika representasi visual tidak mungkin dengan aset tersedia, tandai `ASSET/SCENE FEASIBILITY GAP`; jangan mengarang karakter atau melompati langkah pembelajaran.

**Acceptance:** Penonton dapat menunjuk *apa yang dihitung*, *bagaimana relasinya*, dan *kapan hasil dibuka* tanpa harus menebak dari kemunculan model hasil.

### MATH-02 — Operator-agnostic character behavior (WAJIB)

**Kasus pembelajaran:** Pada EP06, karakter untuk penjumlahan bergerak selama soal berlangsung, sedangkan karakter pada tampilan perkalian cenderung diam dan hanya hasilnya yang melompat. Ini adalah **laporan perbedaan behavior** dari pengguna; kesamaan pola lintas operator harus diuji dalam browser, bukan diasumsikan dari judul persamaan.

**Invariant:** Setiap shot matematika yang menampilkan karakter sebagai operand dan memiliki interval **menunggu jawaban** wajib menerapkan *behavior lifecycle yang sama*, tanpa cabang khusus `operator === '+'`. Operator memengaruhi **makna representasi matematika**, bukan apakah karakter hidup atau diam.

**Lifecycle universal** (jika shot memiliki tahap pertanyaan dan pengungkapan jawaban):

`OPERAND_ENTER → QUESTION_VISIBLE → THINKING_HOLD (motion aktif) → ANSWER_REVEAL → GROUP_CELEBRATION (jump) → LANDING/RECOVERY → TRANSITION`

1. **Sebelum jawaban:** setiap operand yang terlihat mempunyai action bergerak yang didukung canonical Motion Engine, misalnya `run` *in-place*, `walk` *in-place*, `wave`, atau `dodge` sebagai one-shot diikuti gerakan lanjutan. **Dilarang menjadi static 3D** hanya karena operator `×`, `−`, atau `÷`. Gerakan tetap menjaga slot baca persamaan dan kontak tanah.
2. **Operand identik:** setiap instance memiliki controller, action/tempo/phase/timing independen, tidak tampil bergerak kembar. Variasi *one-shot* harus dilanjutkan action lain agar tidak membeku.
3. **Saat hasil muncul:** semua operand yang berpartisipasi **dan** karakter hasil (bila tersedia/direncanakan) melakukan perayaan `jump` yang terkoordinasi, kemudian `land` dan `recover`; jangan hanya karakter hasil yang melompat sementara operand berhenti.
4. **Operator `+`, `−`, `×`, `÷`:** perlakukan dengan event/lifecycle yang sama. Untuk `−` atau `÷`, visualisasi jumlah/kelompok/pengurangan harus benar dan tidak boleh mengubah hasil; karakter yang keluar dari susunan hanya bila storyboard mengharuskan, bukan karena gerakan otomatis.
5. **Shot pengenalan tanpa pertanyaan:** bila storyboard hanya memperkenalkan `6 × 6 = 36` dan tidak memiliki `THINKING_HOLD`, tetap berikan **motion hidup** pada karakter yang terlihat (mis. entrance `jump` → `land` → expressive `idle`/`wave`). Jangan menyisipkan jeda berpikir atau operand baru secara diam-diam. Bila shot dimaksudkan sebagai soal interaktif, tampilkan operand/repr. soal dahulu, sisipkan `THINKING_HOLD` dan baru reveal hasil.
6. **Visual proof berbeda dari motion:** dua NB 6 yang bergerak tidak otomatis mendemonstrasikan enam kali enam. Gunakan representasi kelompok/matriks sesuai `pedagogic_goal` pada MATH-01.
7. **Asset feasibility:** jika model operand atau hasil tidak tersedia, jangan mengganti angka dengan asset salah. Laporkan gap dan gunakan representasi visual benar hanya jika storyboard/kontrak mengizinkan; gate terkait tidak dapat PASS secara otomatis.

**Contoh acceptance lintas operator:**

| Ekspresi | During thinking hold | Saat jawaban dibuka |
|---|---|---|
| `1 + 2 = ?` | NB 1 dan NB 2 bergerak | Kedua operand + NB 3 jump → land → recover |
| `1 + 1 = ?` | Dua NB 1 bergerak **berbeda**, mis. `run` dan `wave` | Keduanya + NB 2 merayakan |
| `6 × 6 = ?` | Operand/representasi 6×6 bergerak menurut shot dan tetap terbaca | Operand aktif + NB 36 merayakan; proses 6×6 ditunjukkan jika tujuan demonstrasi |
| `8 × 8 = ?` | Tidak ada pengecualian motion karena simbol `×` | Operand aktif + NB 64 merayakan |
| `5 − 2 = ?` | Karakter yang diperagakan aktif, relasi pengurangan jelas | Peserta relevan + NB 3 merayakan |
| `8 ÷ 2 = ?` | Karakter/kelompok terlihat aktif, pembagian bermakna | Peserta relevan + NB 4 merayakan |

**Gate MATH-02:** (a) lifecycle terlihat untuk setiap **kelas operator yang digunakan**; (b) gerakan operand diverifikasi pada interval hold melalui beberapa frame/klip; (c) saat reveal semua peserta relevan jump/land/recover; (d) seek/replay deterministik; (e) operasi tetap benar secara matematika dan tidak mengubah storyboard tanpa izin. Bila satu operator gagal, **paritas behavior FAIL**, meskipun operasi lain PASS.

**Implementation scope:** gunakan satu orkestrator event/behavior yang menerima data `operator`, `operands`, `instances`, `result`, `thinkingInterval`, `revealTime`, `visualizationMode` dan action profile yang didukung. *Reuse* fungsi perilaku yang sudah ada; **jangan menulis ulang engine** atau menambahkan framework baru.

## 3. CANON-01 — Canonical color/material/identity fidelity

**Failure lesson:** bentuk karakter ada, tetapi warna/presentasi dapat berbeda dari sumber.

- Bandingkan **canonical render vs film render** untuk ID yang sama; normalisasi kondisi pencahayaan, exposure, tone mapping dan color space saat diagnosis.
- Periksa material colors, texture encoding/colorSpace, transparansi, clone, canvas texture, renderer version dan light settings di integration boundary.
- **Tidak boleh** recolor manual, replace geometry, mengganti numberling, atau mengedit sumber canonical sebagai jalan pintas.
- Bedakan *perubahan piksel akibat lighting* dari *perubahan warna/material intrinsik*. Bukti ideal: perbandingan berdampingan dengan kondisi render setara atau pembacaan nilai material + screenshot.
- Lakukan koreksi hanya pada layer penyebab yang terbukti (adapter/scene/lighting), lalu cek minimal satu karakter kecil, sedang, dan besar.

**Acceptance:** Identitas, warna dasar, material, wajah, dan numberling tetap recognizable serta konsisten dengan sumber canonical. Jika kondisi pencahayaan belum setara, laporkan `NOT VERIFIED` alih-alih klaim fidelity.

## 4. SCALE-01 — Ukuran, proporsi dan framing adalah masalah berbeda

**Failure lesson:** karakter tertentu (contoh kasus: NB 25) tampak terlalu kecil sehingga pembelajaran kehilangan fokus.

- Catat canonical bounding-box (`width`, `height`, `depth`), skala aktual instance, jarak kamera, FOV, sudut 3/4, dan **persentase tinggi frame yang ditempati karakter** pada shot aktif.
- Skala global yang **sama** dengan sendirinya mempertahankan rasio ukuran antar-karakter; **jangan otomatis menyalahkannya sebagai distorsi**. Tetapi skala/fit berdasarkan objek terbesar seluruh episode bisa membuat karakter kecil sulit terbaca dalam shot lain.
- Dahulukan **shot-aware camera framing dan blocking**; koreksi staging bila ada overlap. Jika proporsi antar-karakter perlu dipertahankan, jangan memperbesar satu karakter secara arbitrer.
- Dalam multi-karakter, pertahankan identitas ukuran relatif **dan** keterbacaan wajah, anggota tubuh, angka, semua operand, serta tempat jawaban. Gunakan framing adaptif yang dibatasi; tidak boleh auto-zoom ekstrem.
- Ukur sebelum/sesudah dalam **screen-space occupancy**; pertahankan foot-ground contact dan ruang motion saat bergerak/jump.

**Acceptance:** Karakter fokus memenuhi komposisi secara terbaca, tidak terpotong, tidak membuat angka tak terlihat, dan perbandingan ukuran tetap mempunyai dasar canonical/naratif.

## 5. MOTION-01 — Perilaku nyata, bukan sekadar API atau posisi

- Verifikasi motion API dari file **aktual** (engine version, supported actions, semantik reset/update/setTime), bukan nama engine yang diharapkan.
- Pada **semua operator**, saat `THINKING_HOLD`, operand hidup dan tetap di slot (mis. `run` in-place). Setiap instance duplikat mendapat motion state independen (action, tempo/offset/one-shot plan). Jangan pakai satu mutable controller untuk semua instance.
- `run/walk` bergantian dengan tempo berbeda **belum tentu cukup** menghasilkan variasi ekspresif; uji visual dua atau empat instance.
- `jump`/`fall`/`land`/`recover` adalah urutan yang harus tampak fisik dan masuk akal: takeoff → airborne → contact → recovery. Jangan double-apply root/body lift.
- Pose dinilai **pada waktu absolut** agar `setTime(t)`, `reset()`, replay menghasilkan hasil konsisten. Reset/startAction setiap frame bukan otomatis bug; periksa apakah menimbulkan restart one-shot, freeze, phase discontinuity atau state leakage sebelum mem-patch.
- Pantau posisi kaki terhadap surface sample saat pose bergerak; jangan klaim grounded dari satu screenshot idle.

**Acceptance:** Thinking hold tidak membeku pada operator mana pun; duplikat tidak terlihat kembar; seluruh peserta relevan merayakan reveal dan landing dengan benar; seek dan replay konsisten.

## 6. CAMERA-01 — Cinematic staging sebagai keterbacaan

- Default **elevated front/side 3/4**, cukup rendah untuk melihat muka, body depth, numberling dan kontak tanah; bukan frontal kaku, top-down ekstrem atau punggung.
- Kamera harus dihitung terhadap **visible actors pada shot aktif**, bukan hanya stage center, angka jarak kamera tetap, atau ukuran asset terbesar secara global.
- Periksa foreground/background occlusion, overlap saat motion, ruang teks persamaan, posisi jawaban dan cropping di **1920×1080** atau format episode yang ditentukan.
- Kontrol gerak kamera harus mendukung edukasi, bukan orbit dekoratif. Bila kamera/lingkungan memiliki driver sendiri, jangan biarkan driver mereset shot camera diam-diam.

**Acceptance:** Subjek, operand, proses, hasil, dan ekspresi dapat dibaca sepanjang interval shot, bukan hanya frame awal.

## 7. TIMELINE-01 — Kontinuitas semua segmen dan ringkasan

- Untuk setiap scene: `start <= event < end`, durasi nonnegatif, cakupan tidak hilang, urutan reveal tepat; cek batas scene (-ε, tepat, +ε).
- Intro: bila storyboard menyatakan pengenalan *bertahap*, jangan menampilkan seluruh pemain dari frame pertama tanpa progres.
- Thinking hold (jika ada), reveal, celebration, transition masing-masing punya interval jelas dan berlaku lintas operator; narasi/audio hanya jika tersedia atau disetujui.
- Summary dengan N baris harus menyorot **setiap** baris 0..N−1 selama halaman; jangan membagi waktu dua kali. Contoh pola yang benar secara konseptual: `rowDuration = pageDuration / N; focus = clamp(floor((t-pageStart)/rowDuration),0,N-1)`; gunakan timeline spesifik jika tidak seragam.
- Verifikasi seluruh soal, pergantian halaman dan end-frame. Jangan infer PASS seluruh film dari `setTime(1)`.

**Acceptance:** Semua operasi ditampilkan dalam urutan yang benar, setiap ringkasan mendapat fokus, tidak ada scene kosong yang tidak direncanakan atau flash yang menutupi cerita.

## 8. RUNTIME-01 — Startup PASS bukan film PASS

Gate berlapis dan independen:

| Gate | Bukti minimum | Status jika hanya startup berhasil |
|---|---|---|
| Syntax/Integration | Tidak ada parse/module error, asset path valid | Bisa PASS |
| Startup | Environment & karakter perlu siap, frame pertama WebGL tampil | Bisa PASS |
| Timeline | SetTime sampling batas/pertengahan semua jenis scene dan berakhir normal | NOT VERIFIED |
| Math/Story | Operand–proses–hasil sesuai pedagogic_goal untuk semua operator yang dipakai | NOT VERIFIED |
| Operator Behavior Parity | Thinking hold aktif dan reveal celebration lengkap pada tiap kelas operator; intro tanpa hold tetap hidup | NOT VERIFIED |
| Canonical | Material/identitas/warna vs source setara | NOT VERIFIED |
| Motion | Video pendek atau time sequence membuktikan action dan landing | NOT VERIFIED |
| Cinematic | Frame sampling menunjukkan framing/occlusion terbaca | NOT VERIFIED |

**Jangan** mengubah seluruh engine/aset ketika hanya satu scene integration yang bermasalah. Jika ada failure paling awal dalam chain, perbaiki itu dulu; setelahnya lanjut ke gate berikutnya.

## 9. TSA case memory — pengetahuan yang bisa diuji ulang

Tiap bug signifikan dicatat singkat di `case-notes` proyek (atau laporan Agent jika tidak diminta membuat file):

```text
CASE ID: [domain]-[short-id]
SYMPTOM: apa yang terlihat pada browser/screenshot
SOURCE: file + fungsi/interval shot
FACT: bukti spesifik dan cara reproduksi
INFERENCE / HYPOTHESIS: jika ada, tandai belum terverifikasi
ROOT CAUSE: hanya setelah bukti cukup; selain itu UNKNOWN
PATCH: perubahan minimal; file yang diubah
REGRESSION RISK: perilaku baseline yang mungkin terdampak
VALIDATION: before/after + waktu frame + PASS/FAIL/NOT VERIFIED
REUSABLE RULE: invariant generik; atau EPISODE-SPECIFIC jika tidak umum
STOP: tercapai/tidak + blocker tersisa
```

**Kasus awal (EP06, 20 Nov 2026; status evidence dibedakan):**

| ID | Pelajaran kasus | Evidence/status | Aturan reusable |
|---|---|---|---|
| MATH-EP06-01 | `showSquare()` menampilkan hasil NB langsung dan teks `n×n`; tidak memperagakan proses perkalian | FAKTA kode; apakah bug tergantung pedagogic_goal | Wajib cocokkan representasi dengan tujuan shot; jangan otomatis memaksa perkalian visual untuk sekadar pengenalan |
| CANON-EP06-01 | Warna karakter dilaporkan tidak cocok | LAPORAN VISUAL; akar penyebab belum terbukti | Bandingkan canonical render dengan film render sebelum koreksi material/lighting |
| SCALE-EP06-01 | NB 25 dilaporkan terlalu kecil; kamera/scale global dipakai | LAPORAN VISUAL + FAKTA algoritme; penyebab belum dipastikan | Ukur occupancy aktif; shot-aware framing sebelum scale hack |
| MOTION-EP06-01 | Hold empat karakter memakai `run/walk/run/walk` | FAKTA kode; kualitas variasi perlu runtime | Motion plan individual dengan acceptance visual |
| MOTION-EP06-02 | `+` dilaporkan memiliki gerakan operand saat konten berlangsung, `×` cenderung statis sementara hasil jump | LAPORAN USER; perbedaan lifecycle lintas operator perlu diverifikasi | Semua operator memakai gate motion/celebration yang sama; math visualization tetap sesuai pedagogic_goal |
| SUMMARY-EP06-01 | Perhitungan fokus halaman membagi durasi dengan jumlah baris dan 8.5 lagi | FAKTA logika | Fokus setiap baris dipetakan sekali saja ke waktu halaman |
| STARTUP-EP06-01 | Literal HTML `</script>` pernah memotong module script; versi revisi dilaporkan Chromium startup PASS | FAKTA kode awal + LAPORAN uji Agent | Escape terminator saat menyisipkan HTML literal di inline script; jangan ulang perbaikan setelah PASS |

Case notes tidak boleh mengklaim screenshot/running browser yang tidak dimiliki. Jangan naikkan **hipotesis akar penyebab** menjadi standar hanya karena sering diulang.

## 10. Evidence sampling — kecil tapi representatif

Agent harus memilih sampling **berdasarkan tipe shot** (bukan angka detik universal):

1. Intro: frame pertama, tengah, akhir.
2. Pengenalan: nilai kecil, menengah, besar; khusus satu operasi yang rawan plothole.
3. Soal: sebelum reveal, saat hold, tepat reveal, puncak jump **operand dan hasil**, landing, akhir — ambil satu sampel per operator yang dipakai.
4. Empat operand identik: bukti gerak berbeda dari **urutan frame/klip**, bukan satu screenshot.
5. Summary: baris pertama, setiap baris tengah, baris terakhir, pergantian halaman.
6. Outro/end frame; `play/pause/setTime/reset`, konsistensi seek dan replay.

Periksa **paritas behavior operator** secara eksplisit: contoh minimal satu `+` dan satu `×` jika keduanya muncul, ditambah `−` / `÷` bila digunakan. Ekspansi pemeriksaan hanya bila sampel gagal atau bug menunjukkan dampak menyebar. Jika satu pola generator dipakai pada banyak soal, validasi input ekstrem dan paling sedikit satu anggota tiap kelas perilaku; cek matematika seluruh daftar secara ringan.

## 11. Mode eksekusi dan STOP

**Mode 0 — Diagnose:** read minimum files; klasifikasikan fakta/inferensi/hipotesis dan acceptance yang gagal. **Tidak mengubah kode** jika akar masalah belum cukup jelas.

**Mode 1 — Micro patch:** ubah file episode/adapter terkecil yang membuktikan root cause; jangan modifikasi canonical asset, shared engine, environment atau episode lain kecuali secara eksplisit disetujui.

**Mode 2 — Validate:** uji gate terdampak, lalu satu regression gate terhadap baseline; screenshot + observasi motion, bukan syntax saja.

**Mode 3 — Capture learning:** perbarui case note hanya bila ada bukti baru; tandai rule universal atau kasus spesifik.

**STOP:** berhenti saat gate sasaran PASS dan baseline tidak regresi; jika gagal tanpa bukti tambahan, berhenti dengan `FAIL/NOT VERIFIED` dan satu blocker paling awal. **Tidak** otomatis membuat iterasi tambahan, fitur baru, prompt baru, atau refactor.

### Minimal Agent report

```text
Objective / Scope:
Case ID(s):
Files changed:
Root cause (FACT or UNKNOWN):
Patch:
Validation: [gate] [PASS/FAIL/NOT VERIFIED] + evidence
Regression check:
Reusable learning:
STOP: REACHED / BLOCKED
```

---

**Version history:** v1.1.0 menambahkan MATH-02: operator-agnostic thinking hold + answer celebration; memperluas runtime gate, case memory, dan sampling lintas operator.

**Portability:** Folder/episode, angka, operator, aset, background, fps, format dan durasi tidak dikunci oleh kontrak ini. Episode harus memasok parameter aktual.  
**Non-goal:** Tidak menggantikan story bible, storyboard, kontrak motion, atau bukti runtime. Tidak menjamin kualitas lewat keberadaan dokumen saja.
