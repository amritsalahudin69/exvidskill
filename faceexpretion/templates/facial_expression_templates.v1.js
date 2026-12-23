(function (global) {
  "use strict";

  const STANDARD_PROFILE = Object.freeze({
    source: "08_girl_brookhaven_preppy_6contract_v3.html",
    controls: ["eye.group", "eye.pupil", "shadesPivot", "smileArc", "openMouth"],
    expressions: ["cool_smile", "happy", "focused", "surprised", "panicked"]
  });

  const STANDARD_13_PROFILE = Object.freeze({
    source: "13_boy_cozy_pajamas_sunglasses_6contract_v3.html",
    controls: ["eye.group", "eye.pupil", "shadesPivot", "smileArc", "openMouth"],
    expressions: ["cool_smile", "happy", "focused", "surprised", "panicked"]
  });

  const EXTENDED_14_PROFILE = Object.freeze({
    source: "14_boy_obby_adventurer_6contract_v3.html",
    controls: [
      "eye.group",
      "eye.iris",
      "eye.pupil",
      "eye.browPivot",
      "smirkLine",
      "openMouth"
    ],
    expressions: ["adventurous", "happy", "focused", "surprised", "panicked"]
  });

  function applyStandardExpression(rig, expr, t) {
    const { shadesPivot, leftEye, rightEye, smileArc, openMouth } = rig;
    const blink = Math.sin(t * 2.5) > 0.985 ? 0.12 : 1.0;
    if (shadesPivot) {
      shadesPivot.position.set(0, 0.175, 0.145);
      shadesPivot.rotation.set(0, 0, 0);
    }

    leftEye.group.scale.set(1, blink, 1);
    rightEye.group.scale.set(1, blink, 1);
    leftEye.pupil.position.set(0, 0, 0.002);
    rightEye.pupil.position.set(0, 0, 0.002);

    smileArc.visible = true;
    openMouth.visible = false;
    smileArc.rotation.z = Math.PI;
    smileArc.scale.set(1, 1, 1);

    if (expr === "happy") {
      smileArc.scale.set(1.2, 1.2, 1);
    } else if (expr === "focused") {
      smileArc.scale.set(0.7, 0.45, 1);
    } else if (expr === "surprised") {
      if (shadesPivot) {
        shadesPivot.position.set(0, 0.215, 0.145);
        shadesPivot.rotation.x = -0.35;
      }
      leftEye.group.scale.set(1.25, 1.25, 1);
      rightEye.group.scale.set(1.25, 1.25, 1);
      smileArc.visible = false;
      openMouth.visible = true;
      openMouth.scale.set(0.75, 1.25, 1);
    } else if (expr === "panicked") {
      const jx = Math.sin(t * 28) * 0.007;
      if (shadesPivot) {
        shadesPivot.position.set(0, 0.215, 0.145);
        shadesPivot.rotation.x = -0.35;
      }
      leftEye.group.scale.set(1.28, 1.28, 1);
      rightEye.group.scale.set(1.28, 1.28, 1);
      leftEye.pupil.position.x = jx;
      rightEye.pupil.position.x = -jx;
      smileArc.visible = false;
      openMouth.visible = true;
      openMouth.scale.set(1.05, 1.35, 1);
    }
  }

  function applyStandard13Expression(rig, expr, t) {
    const { shadesPivot, leftEye, rightEye, smileArc, openMouth } = rig;
    const blink = Math.sin(t * 2.5) > 0.985 ? 0.12 : 1.0;

    if (shadesPivot) {
      shadesPivot.position.set(0, 0.175, 0.145);
      shadesPivot.rotation.set(0, 0, 0);
    }

    leftEye.group.scale.set(1, blink, 1);
    rightEye.group.scale.set(1, blink, 1);
    leftEye.pupil.position.set(0, 0, 0.002);
    rightEye.pupil.position.set(0, 0, 0.002);

    smileArc.visible = true;
    openMouth.visible = false;
    smileArc.rotation.z = Math.PI;
    smileArc.scale.set(1, 1, 1);

    if (expr === "happy") {
      smileArc.rotation.z = Math.PI;
      smileArc.scale.set(1.2, 1.2, 1);
    } else if (expr === "focused") {
      smileArc.scale.set(0.7, 0.45, 1);
    } else if (expr === "surprised") {
      if (shadesPivot) {
        shadesPivot.position.set(0, 0.215, 0.145);
        shadesPivot.rotation.x = -0.35;
      }
      leftEye.group.scale.set(1.25, 1.25, 1);
      rightEye.group.scale.set(1.25, 1.25, 1);
      smileArc.visible = false;
      openMouth.visible = true;
      openMouth.scale.set(0.75, 1.25, 1);
    } else if (expr === "panicked") {
      const jx = Math.sin(t * 28) * 0.007;
      if (shadesPivot) {
        shadesPivot.position.set(0, 0.215, 0.145);
        shadesPivot.rotation.x = -0.35;
      }
      leftEye.group.scale.set(1.28, 1.28, 1);
      rightEye.group.scale.set(1.28, 1.28, 1);
      leftEye.pupil.position.x = jx;
      rightEye.pupil.position.x = -jx;
      smileArc.visible = false;
      openMouth.visible = true;
      openMouth.scale.set(1.05, 1.35, 1);
    }
  }

  function applyExtended14Expression(rig, expr, t) {
    const { leftEye, rightEye, smirkLine, openMouth } = rig;
    const blink = Math.sin(t * 2.5) > 0.985 ? 0.1 : 1.0;

    leftEye.group.scale.set(1, blink, 1);
    rightEye.group.scale.set(1, blink, 1);
    leftEye.iris.position.set(0, -0.002, 0.0015);
    rightEye.iris.position.set(0, -0.002, 0.0015);
    leftEye.pupil.position.set(0, -0.002, 0.0025);
    rightEye.pupil.position.set(0, -0.002, 0.0025);

    leftEye.browPivot.position.set(0, 0.044, 0.004);
    leftEye.browPivot.rotation.z = -0.14;
    rightEye.browPivot.position.set(0, 0.044, 0.004);
    rightEye.browPivot.rotation.z = 0.14;

    smirkLine.visible = true;
    openMouth.visible = false;
    smirkLine.rotation.z = Math.PI + 0.18;
    smirkLine.scale.set(1, 1, 1);

    if (expr === "happy") {
      leftEye.browPivot.rotation.z = 0.08;
      rightEye.browPivot.rotation.z = -0.08;
      smirkLine.rotation.z = Math.PI;
      smirkLine.scale.set(1.15, 1.15, 1);
    } else if (expr === "focused") {
      leftEye.browPivot.position.y = 0.038;
      leftEye.browPivot.rotation.z = -0.26;
      rightEye.browPivot.position.y = 0.038;
      rightEye.browPivot.rotation.z = 0.26;
      smirkLine.scale.set(0.75, 0.5, 1);
    } else if (expr === "surprised") {
      leftEye.group.scale.set(1.24, 1.24, 1);
      rightEye.group.scale.set(1.24, 1.24, 1);
      leftEye.browPivot.position.y = 0.062;
      rightEye.browPivot.position.y = 0.062;
      smirkLine.visible = false;
      openMouth.visible = true;
      openMouth.scale.set(0.7, 1.25, 1);
    } else if (expr === "panicked") {
      const jx = Math.sin(t * 28) * 0.007;
      leftEye.group.scale.set(1.28, 1.28, 1);
      rightEye.group.scale.set(1.28, 1.28, 1);
      leftEye.iris.position.x = jx;
      rightEye.iris.position.x = -jx;
      leftEye.pupil.position.x = jx;
      rightEye.pupil.position.x = -jx;
      leftEye.browPivot.position.y = 0.058;
      leftEye.browPivot.rotation.z = 0.28;
      rightEye.browPivot.position.y = 0.058;
      rightEye.browPivot.rotation.z = -0.28;
      smirkLine.visible = false;
      openMouth.visible = true;
      openMouth.scale.set(1.05, 1.35, 1);
    }
  }

  global.EXVIDFacialExpressionTemplates = Object.freeze({
    profiles: Object.freeze({
      standard: STANDARD_PROFILE,
      standard13: STANDARD_13_PROFILE,
      extended14: EXTENDED_14_PROFILE
    }),
    applyStandardExpression,
    applyStandard13Expression,
    applyExtended14Expression
  });
})(window);
