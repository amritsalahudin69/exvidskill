# EXVID Facial Expression & Vowel Template

## Result

Implemented a reusable reference template and one working demo derived from character 14. All seven supplied baseline HTML files remain unchanged; their SHA-256 values match `templates/facial_template_manifest.v1.json`.

## Source extraction

- Baselines 08–12 share the standard `applyExpression()` implementation: `cool_smile`, `happy`, `focused`, `surprised`, and `panicked`, with eye-group blink, pupil reset, optional shades pivot, smile arc, and open-mouth controls.
- Baseline 13 retains the standard control profile and expression IDs, with its own extracted source variant.
- Baseline 14 uses the extended profile: iris and pupil controls, brow pivots, smirk line, and open mouth. Its additional pupil/iris motion for `panicked` remains extended-only.

The source-function fingerprints and source-file hashes are recorded in `templates/facial_template_manifest.v1.json`. The templates preserve the standard/extended control distinction; `cool_smile` on the character-14 demo is explicitly composed using the standard template after resetting the extended character to its `adventurous` baseline.

## Deliverables

- `templates/facial_expression_templates.v1.js` — reusable standard, baseline-13, and extended-14 expression templates.
- `templates/vowel_presets.v1.js` — A, I, U, E, E_PEPET, O and REST presets using the existing mouth geometry.
- `templates/facial_template_manifest.v1.json` — source, control-profile, expression-ID, and vowel-ID provenance.
- `demos/14_boy_obby_adventurer_facial_template.html` — minimal integration copy; source character geometry and presentation are retained, with expression and vowel buttons added.
- `demos/facial_template_preview.png` — browser-captured visual proof of `cool_smile` + A on that same character.

The demo reuses the character’s existing `clockTime` and `applyExpression()` update path. Vowels affect only mouth geometry; REST reapplies the active expression. No server, second facial engine, SVG character, registry, or Three.js core dependency was added.

## Validation

- All seven original baseline file hashes unchanged.
- Browser opened the demo directly as a `file://` URL in an isolated headless Chrome profile; controller and both templates loaded without console/runtime errors.
- UI exposed all six requested expression IDs and all six vowels plus REST.
- All six vowels produced distinct numeric mouth scales: A `[1, 1.3]`, I `[0.95, 0.28]`, U `[0.58, 0.88]`, E `[1.08, 0.58]`, E_PEPET `[0.78, 0.42]`, O `[0.72, 1]`.
- Mixed-expression/vowel state and REST restoration verified; after `surprised` + O then REST, the original expression mouth returned to `[0.7, 1.25]`.
- Node syntax checks and manifest JSON validation passed.

These are authored visual presets, not phoneme recognition, language-general pronunciation, audio alignment, or lip-sync evidence. Browser integration was demonstrated on baseline 14; no production or user acceptance is claimed.

**Status:** Ready for user acceptance. Original reference HTML files were not edited; no commit or push was made.
