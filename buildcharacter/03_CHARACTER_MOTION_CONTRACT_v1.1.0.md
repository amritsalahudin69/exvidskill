# TSA — UNIVERSAL CHARACTER MOTION & ANIMATION CONTRACT

**Contract ID:** `TSA-UNIVERSAL-CHARACTER-MOTION-ANIMATION`  
**Version:** 1.1.0  
**Status:** Revised production standard  
**Supersedes:** `TSA_UNIVERSAL_CHARACTER_MOTION_AND_ANIMATION_CONTRACT_v1.0.0.md`  
**Applies to:** Three.js characters using procedural, skeletal, or hybrid rigs.

---

## 0. PURPOSE

Define reusable motion semantics and production acceptance for characters with different body plans. Make motion readiness a construction concern, separate shared-engine certification from per-character conformance, and define a bounded finish line.

This contract does not certify any existing runtime. It defines requirements and evidence.

## 1. CORE INVARIANTS

1. Preserve canonical identity, geometry, and existing behavior unless authorized.
2. Use shared motion semantics across compatible characters.
3. Select rig architecture from actual body plan and requested actions.
4. Root translation alone is not articulated locomotion.
5. Tempo changes must preserve coherent motion/contact; indiscriminate playback-rate scaling is insufficient.
6. Every action defines entry, exit, transition, contact, and reset semantics.
7. Exactly one declared owner controls world/root translation per action.
8. Grounded motion follows Spatial Contract v1.1.0.
9. Time evaluation is deterministic within declared tolerances.
10. Unsupported and not-applicable actions are explicit and justified.
11. No PASS without evidence.
12. Validation scope follows changed dependencies; do not repeat unrelated suites.
13. NB_02 is a reference implementation, not a universal gate or inherited certification.
14. No character inherits another character's PASS.

## 2. THREE-LAYER RESPONSIBILITY MODEL

| Layer | Owner | Responsibility |
|---|---|---|
| Shared Motion Engine | Shared runtime | Action semantics, tempo profiles, state machine, blending, deterministic evaluation |
| Character Motion Adapter | Character | Maps semantics to actual pivots/bones/body plan; character-specific pose mapping and capability metadata |
| Scene Orchestrator | Scene | World trajectory, environment queries, grounding coordination, camera, shot timing, interactions |

Environment owns walkable surface, normal, obstacle, and platform data. Spatial Contract defines the handshake.

Only one layer owns world translation for an action. Declare:
- `IN_PLACE` — adapter animates pose; scene controls translation;
- `ROOT_MOTION_INCLUDED` — action includes root trajectory and scene consumes it;
- `ROOT_MOTION_SEPARATED` — trajectory is exposed separately and applied by the scene.

The adapter must not fork the shared engine. It implements character-specific pose mapping and constraints.

## 3. RIG AND CAPABILITY DECLARATION

Every motion-capable character declares:
- canonical source and hash where available;
- body plan;
- rig mode: `PROCEDURAL_RIG`, `SKELETAL_RIG`, or `HYBRID_RIG`;
- actual hierarchy/articulation map;
- supported, not-applicable, and unsupported actions;
- root-motion policy;
- forward/up axes, units, origin, bounds;
- contact mode/profile;
- adapter and shared-engine compatibility versions.

Rig selection:
- Procedural pivots for rigid/separable parts and simple articulated bodies.
- Skeletal rig for deformation and joint chains requiring skinning.
- Hybrid when both are materially needed.
- Do not introduce a skeletal rig merely for uniformity.
- Do not force humanoid joints onto non-humanoid designs.

The manifest is descriptive, not proof. An action is implemented only when its required controls and action logic exist.

## 4. ACTION VOCABULARY AND APPLICABILITY

Baseline vocabulary for motion-capable grounded characters:
`idle`, `walk`, `run`, `sprint`, `jump`, `fall`, `land`, `dodge_left`, `dodge_right`, `turn`, `hit_react`, `recover`.

Each action is classified:
- `SUPPORTED` — implemented and applicable;
- `NOT_APPLICABLE` — genuinely irrelevant to body plan or production role, with a reason;
- `UNSUPPORTED` — applicable but not implemented; blocks readiness when required.

`NOT_APPLICABLE` cannot hide missing implementation. The production brief determines which actions are required; the baseline vocabulary does not demand that every creature have humanoid legs or dodge in the same way.

Each supported action defines entry/exit conditions, duration/loop behavior, affected controls, root-motion policy, trajectory/speed and acceleration where relevant, planted/swing/airborne phases where relevant, interruption/transition behavior, recovery/neutral pose, and deterministic reset behavior.

### 4.1 Locomotion

Walk/run/sprint require body-plan-appropriate articulated propulsion.

For legged characters, readable locomotion normally includes alternating support/swing, weight transfer, push-off, and suitable counter-motion. For wheels, wings, tentacles, slither, hover, or other body plans, use the actual propulsion mechanism.

A character translating forward while its locomotion anatomy remains static FAILS the locomotion requirement.

### 4.2 Dynamic actions

Jump/fall/land require coherent support → airborne → support behavior when applicable. Dodge requires a readable evasive trajectory and body response. Turn requires coherent heading and articulation. Recovery must resolve temporary offsets and return to a stable state.

## 5. TEMPO AND MOTION DYNAMICS

The controller exposes semantics for:
- maximum/target speed;
- acceleration and deceleration;
- current speed;
- stride length/cadence or body-plan equivalent;
- turn rate;
- jump impulse/trajectory;
- gravity/fall response when simulated;
- landing/recovery timing;
- blend duration;
- action-specific timing.

Required named profiles:
- `RELAXED`
- `STANDARD`
- `ENERGETIC`
- `URGENT`

Profiles are parameter sets over the same action semantics. They must produce distinguishable, coherent behavior. No universal numeric speed/cadence is imposed across differently sized characters. Each character declares nominal scale and valid parameter ranges. Scene overrides are recorded.

Acceleration changes velocity over time; deceleration reduces it over time. Propulsion cadence/stride must remain coupled to actual speed. Stopping must not leave full-speed limb cycling. No unexplained teleport, instantaneous reversal, or time-scale-only shortcut that breaks contact.

## 6. STATE MACHINE AND BLENDING

Required conceptual states:
`IDLE`, `LOCOMOTION`, `AIRBORNE`, `LANDING`, `REACTION`, `RECOVERY`.

Each transition declares trigger, blend duration, root policy, and interruption policy. Transitions preserve appropriate velocity and contact state. Repeated actions must not create duplicate loops or accumulating transforms. Temporary offsets normalize on completion/reset.

The implementation may use a different internal state graph if it preserves the public semantics and required behavior.

## 7. SECONDARY MOTION AND ACTION READABILITY

Where appropriate, use anticipation, weight shift, follow-through, impact/compression, recovery, counter-motion, head/face response, and controlled squash/stretch compatible with canonical design.

Secondary motion must support primary action, not obscure it. It must not create uncontrolled wobble, hovering, penetration, silhouette loss, or identity distortion.

A motion is visually readable only when an observer can distinguish the intended action from rendered movement at the intended camera distance. Numeric controller success alone does not prove visual readability.

## 8. SPATIAL INTEGRATION

Spatial Contract v1.1.0 is authoritative for world conventions and units, root-origin and bounds semantics, support/contact definitions, environment surface-provider responsibilities, and contact tolerances/evidence.

The character adapter declares contact phases and actual support points. The scene reconciles them with environment samples. Reusable characters must not embed scene-specific terrain coordinates.

## 9. DETERMINISTIC CONTROLLER INTERFACE

The adapter exposes or maps equivalent behavior:

```js
controller.setTime(seconds);
controller.update(deltaSeconds, absoluteTime);
controller.play();
controller.pause();
controller.reset();
controller.getState();
controller.getDuration();
controller.dispose();
```

Same initial state and absolute timestamp must yield the same pose/transform within declared tolerances. Backward seeking, replay, frame-rate changes, and disposal must not accumulate state, duplicate loops, or leak owned resources.

## 10. VALIDATION LEVELS — NO REPEATED FULL SUITE PER CHARACTER

### E — Shared Engine Certification

Run when the shared engine is first introduced or materially changed. Verify once per relevant engine version:
- action/state semantics;
- tempo profile behavior;
- acceleration/deceleration;
- blending/interruption;
- deterministic seeking;
- playback lifecycle;
- resource ownership/disposal;
- shared-module regression.

Record engine version/hash and evidence. This does not certify character-specific visual quality.

### C — Character Adapter Conformance

Run for each character:
1. source and rig audit;
2. manifest matches actual hierarchy;
3. neutral pose and reset;
4. required actions declared `SUPPORTED` execute on this character;
5. locomotion is articulated, not root-only;
6. tempo profiles map coherently to this character;
7. transitions do not break its rig;
8. deterministic evaluation works through its adapter;
9. canonical identity is preserved.

Do not rerun the entire shared-engine suite for every character unless adapter work changes shared engine code/dependencies or reveals a shared defect.

### S — Scene Integration

Run for each materially distinct character/environment integration or when relevant grounding/collision/camera path changes:
- actual environment provider is used;
- scale and camera framing are plausible;
- contact profile aligns with sampled support;
- locomotion, jump, and landing preserve contact;
- obstacles/non-walkable regions are respected where required;
- camera can inspect contact and action readability.

Character-only PASS and environment-only PASS do not imply combined integration PASS.

## 11. ACCEPTANCE STATES

Report separately:
- `CONSTRUCTION_READY`: source, rig, articulation, manifest, adapter, spatial metadata, and lifecycle exist.
- `ENGINE_CERTIFIED`: shared engine Level E passes.
- `CHARACTER_MOTION_CONFORMANT`: applicable Level C checks pass.
- `MOTION_VISUAL_VERIFIED`: requested actions are visually readable in inspected views.
- `SCENE_INTEGRATION_VERIFIED`: applicable Level S checks pass.
- `MOTION_READY`: construction-ready + engine-certified + character-conformant + visual verification; named environment readiness additionally requires scene integration.

Use gate statuses `PASS`, `PARTIAL`, `FAIL`, `BLOCKED`, `NOT_TESTED`. Never compress separate evidence states into one generic PASS.

## 12. EVIDENCE AND THRESHOLDS

Record character ID/source hash; engine and adapter version/hash; action and tempo profile; start/middle/end samples; front/three-quarter evidence and side evidence for locomotion/contact; measured speed/acceleration/cadence/stride where relevant; contact measurements in project world units and normalized character units; runtime errors, reset/replay, and disposal results; limitations and untested items.

Numeric thresholds must be declared before testing in a project/character profile. Do not invent universal millimetre tolerances where physical scale is unknown. Do not loosen thresholds after observing failure. If thresholds are absent, quantitative gate is `BLOCKED`; qualitative evidence may be reported separately.

## 13. ENGINE DECISION GATE — REUSE / EXTEND / BUILD

Before implementation, inspect the relevant dependency cone and choose exactly one:

- `REUSE`: existing shared engine already provides required semantics; integrate/adapt only.
- `EXTEND`: shared engine exists but one or more required capabilities are missing; extend the smallest responsible module.
- `BUILD`: no suitable shared engine exists after relevant source inspection; build only the missing shared capability.

Absence of motion code in one character HTML is not proof that no shared engine exists. Search imports, shared runtime, package entry points, and existing harnesses before `BUILD`.

The decision report must cite exact source paths/symbols and missing capabilities. If the relevant source scope cannot be inspected, report `BLOCKED`; do not guess.

## 14. STOP CONDITIONS — EXPLICIT FINISH LINE

### Character task is finished when
1. source/rig audit is recorded;
2. capability manifest is complete;
3. every production-required action is implemented or explicitly blocked;
4. Level C checks are complete;
5. Level S is complete when scene integration is in scope;
6. evidence and limitations are recorded;
7. canonical integrity and changed files are reported;
8. no unresolved critical defect remains for the claimed readiness state.

Stop there. Do not add unrelated tests or theoretical improvements.

### Shared-engine task is finished when
1. public semantics and adapter contract are documented;
2. Level E acceptance suite passes;
3. version/hash is recorded;
4. regression impact is classified;
5. no open critical defect remains.

### Propagation rule

NB_02 may be used as a reference implementation. It does not block construction of other characters, and its PASS is never inherited. Characters may be developed against the contract in parallel. Each must pass its own Level C. Shared-engine regression is repeated only when engine/dependencies change.

## 15. REQUIRED EXECUTION REPORT

**Before:** REUSE/EXTEND/BUILD decision with evidence; exact files inspected; engine version/dependency cone; body plan/rig/action gaps; root-motion owner; target environment provider; exact files allowed to change; acceptance criteria and stop condition.

**After:** readiness state per layer; exact files changed; rig mode and articulation; supported/not-applicable/unsupported actions; tempo and transition evidence; contact and determinism evidence; screenshots/logs/test commands; canonical integrity; untested items and blockers.

Reports must be concise and evidence-based. No speculative PASS.


==========================================================================
update kontrak :
# KONTRAK 3: HIERARKI ARTIKULASI RIG, KINEMATIKA & ATURAN GERAK

* **Status:** Governed Specification (Revisi v1.2 — Perbaikan Dislokasi Sendi Pinggul & Root Motion Lompatan)
* **Cakupan:** Struktur Scene Graph 3D (`THREE.Group`), Relasi Parent-Child Sendi, Evaluasi Pose Deterministik, dan Batasan Kinematika (`walk`, `run`, `jump`, `dodge`, `idle`).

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