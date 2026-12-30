# TSA — EXVID-CVR-02 Mathematical & Procedural Character Construction

Status: **PARTIAL**. Geometri native executable, structured, deterministic, and mesh-valid telah dibangun; visual fidelity terhadap gambar front belum memenuhi PASS dan menunggu penerimaan visual pengguna.

## Ringkasan Aktual

CVR-02 mengonsumsi data numerik CVR-01 dan menghasilkan satu karakter 3D native dari loft, swept elliptical cross-section, contour extrusion, triangulated concave polygon, curved ribbon, tube, ellipsoid, garment shell, and manual detail curves.

Hasil aktual:

- Core generatif reusable: `development/cvr02/procedural_core.py`
- Refinement data terpisah: `development/cvr02/refinement.v1.json`
- Native GLB: `development/cvr02/output/character.glb`
- Native OBJ/MTL: `development/cvr02/output/character.obj`, `development/cvr02/output/character.mtl`
- Native inspection viewer: `development/cvr02/output/viewer.html`
- Renders: front, side, back, three-quarter
- Turntable: `development/cvr02/output/turntable.gif`
- Reference comparison: `development/cvr02/output/reference_comparison.png`
- Geometry manifest: `development/cvr02/output/geometry_manifest.json`
- Targeted tests: `development/cvr02/tests/test_procedural_core.py`

## Cara Menjalankan

```powershell
python -B development/cvr02/procedural_core.py --output-dir development/cvr02/output
python -B -m unittest discover -s development/cvr02/tests -v
```

## Konsumsi CVR-01

CVR-02 memakai:

- `development/cvr01/results/reference_analysis.json`
- `development/cvr01/results/segments.json`
- `development/cvr01/results/source_annotations.json`
- `development/cvr01/results/volumetric_profile.json`
- Gambar front dan side/back hypothesis

Preservation binding:

- Front: `08fc94c82bb0322e21d611b19a2acc75a41ffddecc20d965ff6dcc5bc92bbccc`
- Side/back hypothesis: `1097a20a08914a77a6d0bbabc0e548e3c2a5b0ca14cb11817b77e0f911c14235`

Hash kedua gambar diverifikasi sebelum generasi. Gambar side/back tidak diperlakukan sebagai ground truth.

## Segments dan Construction Method

CVR-01 berisi 21 segment, ditambah dua forearm inferred yang dibutuhkan konstruksi lengan. Total output memiliki 23 mesh node:

| Segment | Method | Provenance |
|---|---|---|
| torso, pelvis, head, neck | Elliptic profile loft | observed/hypothesis |
| left_leg, right_leg | Profile sweep | hypothesis |
| hair | Contour shell plus curved hair locks | observed |
| face | Ellipsoid feature surface plus eye, nose, mouth, brow and ear details | observed + inferred depth |
| scarf | Two refined cloth contour shells plus fold curves | observed front; rear depth inferred |
| jacket | Extruded tailored contour shells plus seam curves and collar refinement | observed front; rear depth inferred |
| shirt | Cloth shell plus placket and metal buttons | observed |
| belt | Extruded leather shell plus metal buckle | observed |
| trousers | Two split tailored panels plus seam curves | observed contour; seat/inner depth inferred |
| upper arms | Rounded front contour shell | observed |
| forearms | Tapered swept capsule | inferred from front silhouette |
| hands | Palm shell plus separate swept finger curves | observed silhouette; finger depth inferred |
| boots | Refined boot contour, rounded volume, sole and lacing | observed front; rear/heel inferred |
| bag | Rounded leather contour, flap and metal hardware | observed front; rear side inferred |
| strap | Curved swept strip | observed front path; rear attachment inferred |

Semua segmen dapat dikoreksi melalui `refinement.v1.json` atau method implementation dan dibangun ulang deterministik tanpa menyentuh source CVR-01.

## Geometry and Export Evidence

Final generation report:

- Mesh nodes: 23
- Vertices: 6703
- Faces: 12596
- Non-manifold mesh count: 0
- Degenerate triangles: 0
- Invalid indices: 0
- Attachment cycles: 0
- Y-up normalized character-height coordinate frame
- Native GLB 2.0 and OBJ/MTL export

The five targeted tests cover:

- all 21 CVR-01 segments plus generic segment reuse
- manifold and topology validity
- concave contour triangulation area preservation
- deterministic GLB bytes
- immutable front and side/back reference hashes

Aktual validation: 5/5 lulus.

## Primary Output Hashes

Final generation manifest records all source and output hashes:

- GLB: `860931572d089ed50464a08f722ba0db537b49fee9168184c2bc8946b0ce6f44`
- OBJ: `c4a221cc37ae84d431375652685dda55a4d457be8cf12cb465a6f4bbe2279bf4`
- Front PNG: `d5cc73e5e9ba0216c40fb348411f9d7f3309e6a82f36d5dfdd58b95188a9db59`
- Three-quarter PNG: `20bab95038c3e219866901f1437a479e0f5d79561e43e194c70025d387d6b84d`
- Side PNG: `8c543ff94029fc64762fb0b74a726290e34704efc02124818e1558fa0ac34186`
- Back PNG: `a63f7e51c4fc69646345d68319dd26ef3ce934e36142848f00c90c4d8063b91d`
- Turntable GIF: `7aa69318a893d546e30bbc8deb751e75fbd61fad03fa5c5d6c83f00899be964c`
- Comparison PNG: `f0329b17c249242d282f9352e8d84d27dbc238bd6f3046b27ade44f0251b5287`

## Visual Assessment

Karakter final mempertahankan identity yang dapat diamati:

- rambut gelap bergelombang
- wajah dewasa dengan mata, hidung, mouth and eyebrows
- scarf mustar
- denim jacket dengan shirt putih
- leather trousers
- boots bertali
- bag kiri dan strap diagonal

Namun hasil belum mendekati kemiripan reference secara visual. Keterbatasan utama:

- wajah dan rambut masih bergaya stylized low-detail, bukan sculpted reference
- jacket dan shirt separated volumes terlihat terlalu planar pada beberapa view
- trouser panels are visually wide and produce large flat faces
- hands and fingers remain approximate
- hair locks do not yet reproduce the full sweeping profile
- side/back geometry remains predominantly inferred
- shading in offline preview is simple and not production PBR rendering
- the native GLB is geometrically native, but actual browser rendering and user visual acceptance have not been certified

Karena itu, visual fidelity is **NOT_TESTED/PARTIAL**, bukan PASS.

## Changed Files

Created under `development/cvr02/`:

- `procedural_core.py`
- `refinement.v1.json`
- `tests/test_procedural_core.py`
- `TSA_EXVID_CVR02_CONSTRUCTION_REPORT.md`
- `output/character.glb`
- `output/character.obj`
- `output/character.mtl`
- `output/viewer.html`
- `output/front.png`
- `output/three_quarter.png`
- `output/side.png`
- `output/back.png`
- `output/turntable.gif`
- `output/reference_comparison.png`
- `output/geometry_manifest.json`

Tidak ada perubahan pada canonical `/buildcharacter`, `/execution`, registry, facial, stable runtime, TSAVSkill atau VIDSOFT. Tidak ada commit, push, rigging, animation, lip-sync or production scene.

## Stop

CVR-02 berhenti pada proof konstruksi reusable dan render pembanding. Penerimaan visual pengguna diperlukan sebelum CVR-03.

Project-local TSA handoff:

- Brainstorm: `cvr02-character-construction`
- Approved decision: `6e074c70-93d6-47d6-b279-b4fe104b805a`
- Project knowledge: `cvr02-native-procedural-construction`
- State: project-local only; not promoted to shared knowledge
