# KONTRAK 3: HIERARKI ARTIKULASI RIG, KINEMATIKA & ATURAN GERAK

**Version:** 1.2  
**Status:** Governed Specification (Revisi v1.2 — Perbaikan Dislokasi Sendi Pinggul & Root Motion Lompatan)
**Cakupan:** Struktur Scene Graph 3D (`THREE.Group`), Relasi Parent-Child Sendi, Evaluasi Pose Deterministik, dan Batasan Kinematika (`walk`, `run`, `jump`, `dodge`, `idle`).

---

## 1. Struktur Hierarki Scene Graph (WAJIB)

Seluruh bagian tubuh karakter **wajib** disusun dalam satu pohon hierarki (*single kinematic tree*) yang berpusat pada `pelvis` sebagai *hub* penghubung tubuh bagian atas (*upper body*) dan bagian bawah (*lower body*).

```text
charRoot (THREE.Group) ──► Posisi dasar Y = 0.000m (Root Motion & Lompatan Vertikal)
 └── pelvis (THREE.Group) ──► Posisi lokal Y = 0.560m (Hub Pinggul / Center of Mass)
      ├── torsoGroup (THREE.Group) ──► Posisi lokal Y = +0.020m .. +0.040m
      │    ├── headPivot (THREE.Group) ──► Leher / Pangkal Kepala
      │    │    └── faceGroup / shadesPivot / hairMeshes
      │    ├── leftArm.pivot (THREE.Group) ──► Bahu Kiri
      │    │    └── leftArm.elbow (THREE.Group) ──► Siku Kiri + Tangan
      │    └── rightArm.pivot (THREE.Group) ──► Bahu Kanan
      │         └── rightArm.elbow (THREE.Group) ──► Siku Kanan + Tangan
      ├── leftLeg.pivot (THREE.Group) ──► Pangkal Paha Kiri (Lokal Y = 0.000m relatif ke pelvis)
      │    └── leftLeg.knee (THREE.Group) ──► Lutut Kiri + Betis + Alas Kaki
      └── rightLeg.pivot (THREE.Group) ──► Pangkal Paha Kanan (Lokal Y = 0.000m relatif ke pelvis)
           └── rightLeg.knee (THREE.Group) ──► Lutut Kanan + Betis + Alas Kaki
```

### Aturan Kritis Integritas Sendi (Anti-Dislokasi)
1. **Larangan Pemasangan Kaki ke `charRoot`:** `leftLeg.pivot` dan `rightLeg.pivot` **DILARANG** ditambahkan langsung ke `charRoot`. Keduanya **WAJIB** menjadi *child* langsung dari `pelvis` dengan koordinat lokal `Y = 0.000m` (karena ketinggian pinggul sudah didefinisikan oleh `pelvis.position.y`).
2. **Kesatuan Translasi `pelvis`:** Segala pergeseran posisi atau rotasi pada `pelvis` wajib menggerakkan `torsoGroup`, `leftLeg`, dan `rightLeg` secara bersamaan tanpa celah atau pemisahan geometri (*joint separation*).
3. **Titik Kontak Lantai (`Y = 0.000m`):** Pada pose netral (`idle` saat $t = 0$), penjumlahan offset vertikal dari `charRoot` hingga bagian paling bawah telapak kaki (*sole*) harus tepat berada pada bidang lantai $Y = 0.000\text{ m}$ dengan toleransi $\pm 0.001\text{ m}$.

---

## 2. Pemisahan Kanal Animasi (`charRoot` vs `pelvis`)

Untuk mencegah badan melayang terpisah dari kaki atau kaki menembus lantai saat beranimasi, tanggung jawab transformasi dibagi secara ketat:

| Node / Pivot | Tanggung Jawab Transformasi | Dilarang Digunakan Untuk |
| :--- | :--- | :--- |
| **`charRoot`** | • Lompatan vertikal ke udara (`jump` / `fall` pada sumbu $+Y$)<br>• Pergeseran menghindar menyamping (`dodge_left` / `dodge_right` pada sumbu $\pm X$) | • Menekuk lutut atau menundukkan badan |
| **`pelvis`** | • Ayunan pinggul alami saat berjalan/berlari (*hip bob & sway*)<br>• Penurunan ketinggian (*crouch/compression*) saat tolakan lompat dan pendaratan | • Mengangkat karakter ke udara saat fase melayang (`airborne`) |
| **`leftLeg` / `rightLeg`** | • Rotasi ayunan paha (`pivot.rotation.x` / `.z`)<br>• Tekukan lutut (`knee.rotation.x` $\ge 0$) untuk kompensasi *crouch* atau lari | • Translasi posisi terpisah dari `pelvis` |

---

## 3. Spesifikasi Kinematika Gerak (`evaluatePose`)

### A. `idle` (Diam / Bernapas)
* `charRoot.position.set(0, 0, 0)`.
* `pelvis.position.y` berosilasi halus ($\pm 0.006\text{ m}$) mengikuti siklus napas tanpa mengangkat telapak kaki dari lantai.

### B. `walk` & `run` (Berjalan & Berlari — In-Place)
* `charRoot.position.y = 0`.
* `pelvis.position.y` turun sedikit dari tinggi netral ($-0.008\text{ m}$ untuk `walk`, $-0.015\text{ m}$ untuk `run`) agar kaki yang menapak tetap menyentuh lantai saat melangkah (*stride*).
* Rotasi `pelvis.rotation.y` berlawanan arah dengan `torsoGroup.rotation.y` (*counter-rotation*).

### C. `jump` (Lompatan 3 Fase: Antisipasi – Melayang – Mendarat)
Animasi `jump` berdurasi standar `dur = 1.0s` dengan rasio waktu $p = \text{clamp}(t / \text{dur}, 0, 1)$:

1. **Fase 1 — Antisipasi / Jongkok Tolakan ($0.00 \le p < 0.20$):**
   * `charRoot.position.y = 0` (kaki tetap menapak di tanah).
   * `pelvis.position.y` turun sebesar $\Delta y_{\text{crouch}}$ (misal $-0.055\text{ m}$).
   * Paha (`leg.pivot.rotation.x`) dan lutut (`leg.knee.rotation.x`) menekuk proporsional agar telapak sepatu tidak menembus lantai.
2. **Fase 2 — Melayang di Udara ($0.20 \le p < 0.82$):**
   * Ketinggian lompatan diterapkan pada **`charRoot.position.y`** menggunakan kurva parabola $\sin(k \cdot \pi) \times H_{\text{jump}}$ (dengan $H_{\text{jump}} \approx 0.54\text{ m}$), sehingga seluruh badan dan kaki terangkat utuh di udara.
   * `pelvis.position.y` kembali ke tinggi netral ($0.560\text{ m}$).
   * Lengan terangkat untuk keseimbangan dan lutut sedikit ditekuk di udara.
3. **Fase 3 — Pendaratan / Redaman ($0.82 \le p \le 1.00$):**
   * `charRoot.position.y = 0` (telapak kaki kembali menyentuh lantai).
   * `pelvis.position.y` turun sementara ($-0.045\text{ m}$) disertai tekukan lutut untuk meredam benturan sebelum kembali ke `idle`.

### D. `dodge_left` & `dodge_right` (Menghindar Lateral)
* Pergeseran lateral diterapkan pada `charRoot.position.x` ($\pm 0.35\text{ m}$), disertai kemiringan `torsoGroup.rotation.z` dan penyesuaian sudut `leg.pivot.rotation.z`.

---

## 4. Implementasi Referensi (Three.js)

Gunakan pola berikut pada setiap file karakter agar lolos validasi Kontrak 3:

```javascript
// 1. Inisialisasi Pelvis sebagai Hub Utama
const pelvis = new THREE.Group();
pelvis.position.set(0, 0.56, 0);
charRoot.add(pelvis);

// 2. Kaki WAJIB menjadi child dari pelvis (Lokal Y = 0)
function buildLeg(side) {
  const pivot = new THREE.Group();
  pivot.position.set(side * 0.115, 0, 0); // Relatif terhadap pelvis
  // ... mesh paha, lutut (knee), betis, dan sepatu hingga Y = -0.56
  return { pivot, knee };
}

const leftLeg = buildLeg(-1);
const rightLeg = buildLeg(1);
pelvis.add(leftLeg.pivot, rightLeg.pivot); // BUKAN charRoot.add(...)

// 3. Evaluasi Jump yang Benar (Badan & Kaki Menyatu)
if (act === 'jump') {
  const dur = 1.0;
  const p = Math.min(actT / dur, 1.0);
  if (p < 0.2) {
    // Antisipasi: charRoot tetap di lantai, pelvis turun & lutut menekuk
    const k = Math.sin((p / 0.2) * Math.PI);
    charRoot.position.y = 0;
    pelvis.position.y = 0.56 - k * 0.055;
    leftLeg.pivot.rotation.x = -k * 0.24;
    rightLeg.pivot.rotation.x = -k * 0.24;
    leftLeg.knee.rotation.x = k * 0.48;
    rightLeg.knee.rotation.x = k * 0.48;
  } else if (p < 0.82) {
    // Melayang: charRoot naik ke udara, kaki otomatis ikut terangkat utuh
    const k = (p - 0.2) / 0.62;
    charRoot.position.y = Math.sin(k * Math.PI) * 0.54;
    pelvis.position.y = 0.56;
    leftArm.pivot.rotation.z = 0.65;
    rightArm.pivot.rotation.z = -0.65;
    leftLeg.pivot.rotation.x = -0.32;
    leftLeg.knee.rotation.x = 0.35;
    rightLeg.pivot.rotation.x = 0.22;
    rightLeg.knee.rotation.x = 0.25;
  } else {
    // Mendarat: charRoot kembali ke 0, pelvis & lutut meredam dampak
    const k = Math.sin(((p - 0.82) / 0.18) * Math.PI);
    charRoot.position.y = 0;
    pelvis.position.y = 0.56 - k * 0.045;
    leftLeg.pivot.rotation.x = -k * 0.18;
    rightLeg.pivot.rotation.x = -k * 0.18;
    leftLeg.knee.rotation.x = k * 0.36;
    rightLeg.knee.rotation.x = k * 0.36;
  }
}
```