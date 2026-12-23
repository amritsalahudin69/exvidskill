(function (global) {
  "use strict";

  const PRESETS = Object.freeze({
    REST: null,
    A: Object.freeze([1.0, 1.3]),
    I: Object.freeze([0.95, 0.28]),
    U: Object.freeze([0.58, 0.88]),
    E: Object.freeze([1.08, 0.58]),
    E_PEPET: Object.freeze([0.78, 0.42]),
    O: Object.freeze([0.72, 1.0])
  });

  function applyVowel(mouth, vowelId) {
    if (!Object.prototype.hasOwnProperty.call(PRESETS, vowelId)) {
      throw new RangeError(`Unsupported vowel preset: ${vowelId}`);
    }

    const shape = PRESETS[vowelId];
    if (!shape) return;

    mouth.smile.visible = false;
    mouth.open.visible = true;
    mouth.open.scale.set(shape[0], shape[1], 1);
  }

  global.EXVIDVowelPresets = Object.freeze({
    ids: Object.freeze(Object.keys(PRESETS)),
    shapes: PRESETS,
    applyVowel
  });
})(window);
