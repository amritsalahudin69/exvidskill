# TSA — EXVIDSkill Character Volumetric Reconstruction (CVR)
Status: arah pengembangan disetujui untuk dilanjutkan; desain teknis kandidat, belum adopsi Stable.

## User intent
Perbaiki /buildcharacter agar dapat membangun karakter baru berdasarkan gambar referensi, menggunakan analisis visual, pembagian segmen, lookaround, matematika dan prosedural. Detail geometri, kedalaman, proporsi, anatomi/aksesori, kontur serta identitas tidak boleh hilang karena agent langsung memakai primitive generik. Agent lain harus mampu memakai metode dan data yang sama secara independen. Bukan skill yang tergantung satu AI, Blender, renderer, atau template karakter.

## Baseline
Audit CVR-00: EXVIDSkill v1.0.0, snapshot f76aaa44490265f15eddb7243c61ba7f6b20a0b7. Registry, rig/capability, action, facial, sequencing dan validation planner sudah ada. Kontrak konversi GLB/glTF/BLEND ke native Three.js terpisah dari workflow image-to-3D (yang belum ditemukan di paket). Registry test tidak membuktikan visual fidelity. Detail bukti dalam TSA_EXVID_CVR00_BASELINE_AUDIT.md. Jika repo aktif berbeda, catat changed surface relevan, jangan mengulang full audit.

## Architecture direction
Rute input:
- Existing 3D: existing conversion, preserve actual geometry. Jangan diganti CVR.
- Approved existing character: REUSE, selective modification only.
- Image reference: new CVR path; reconstruct from observed evidence and documented hypotheses.
- Text-only: original character design bila memang diminta, bukan klaim rekonstruksi gambar.

CVR:
reference evidence → segment graph dan landmark → multi-view alignment / inferred lookaround → per-segment volumetric representation → parametric mesh construction → reference fidelity review → accepted canonical character → existing registry/rig/capabilities.

Matriks volume bukan sekadar X,Y,Z bounding box, juga bukan rig transform matrix. Representasikan cross-section dan contour samples atau metode lain yang dapat membangun permukaan; setiap segmen mempunyai local coordinate frame, centerline, volume parameters, connection/attachment, material/detail dan provenance. Pilih loft, sweep, extrusion, SDF, boolean, deformation atau teknik lain jika sesuai; jangan memaksa uniform voxel padat. Jangan mencampur bentuk badan dengan ketebalan pakaian dan detail wajah. Jangan mengarang bagian yang teroklusi sebagai fakta. Single view tidak menentukan bentuk 3D unik; simulated lookaround adalah hipotesis, bukan hasil scan.

Source gambar immutable; data profil editable/version-bound; derived geometry terpisah; gunakan ID segmen stabil agar koreksi satu segmen tidak membangun ulang semuanya. Metadata sumber asli, asumsi, revision dan accepted asset tetap melalui registry existing. Jangan membuat registry kedua atau bersaing dengan production timeline.

## Roadmap
| Milestone | Isi | Gate |
|---|---|---|
| CVR-00 | Audit source | selesai, laporan disertakan |
| CVR-01 | Pilot: reference analysis, segmentation, landmark, view hypothesis dan matriks volume | data numerik aktual, overlay dan konsistensi; evaluasi pengguna |
| CVR-02 | Proof procedural mesh dari data CVR-01 | geometry nyata, front/side/back dan turntable; visual review terhadap front asli |
| CVR-03 | Generik pada bentuk berbeda (termasuk non-humanoid bila cocok), incremental rebuild, efficiency | proof karakter berbeda tanpa template; pengukuran aktual |
| CVR-04 | Integrasi skill routing, core API/CLI portable dan registry | agent independen, clean installation, actual visual proof; review sebelum rilis |

Tidak mengunci bahasa, dependency atau provider sebelum proof. Tidak menjadikan Blender sebagai requirement. HTML viewer/diagram hanya alat inspeksi, bukan pengganti konstruksi mesh. Standalone core dapat berjalan tanpa /execution, TSAVSkill atau VIDSOFT untuk pekerjaan konstruksi karakter statis.

## TSA execution knowledge
Read Less, Think More; REUSE → EXTEND → BUILD; Build Once, Modify Selectively, Animate Many. Catat changed surfaces, dependency cone serta evidence yang dapat digunakan ulang. Batasi pengujian aktual pada klaim baru. Jangan membuat validasi administratif sebagai pengganti kualitas visual. Simpan roadmap ini sebagai project-local candidate brain­storm/knowledge sesuai mekanisme TSA yang tersedia; jangan otomatis mengadopsi sebagai shared knowledge lintas proyek. Jika TSA CLI tidak tersedia, pertahankan file ini sebagai state handoff dan laporkan secara faktual.
