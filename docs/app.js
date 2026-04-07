const SPEED_OF_LIGHT = 299792458.0;
const EPSILON = 1e-12;
const DEFAULT_CASE = "25 + j40 ohm";

const PRESET_CASES = {
  "25 + j40 ohm": {
    r: 25.0,
    x: 40.0,
    z0: 50.0,
    freqMHz: 1000.0,
    lineLength: 0.08,
    lineUnit: "wavelengths",
    velocityFactor: 1.0
  },
  "100 - j30 ohm": {
    r: 100.0,
    x: -30.0,
    z0: 50.0,
    freqMHz: 1800.0,
    lineLength: 0.12,
    lineUnit: "wavelengths",
    velocityFactor: 0.95
  },
  "75 + j0 ohm": {
    r: 75.0,
    x: 0.0,
    z0: 50.0,
    freqMHz: 900.0,
    lineLength: 0.05,
    lineUnit: "wavelengths",
    velocityFactor: 1.0
  },
  "30 - j60 ohm": {
    r: 30.0,
    x: -60.0,
    z0: 50.0,
    freqMHz: 2400.0,
    lineLength: 0.16,
    lineUnit: "wavelengths",
    velocityFactor: 0.8
  }
};

const RESISTANCE_GRID = [0.0, 0.2, 0.5, 1.0, 2.0, 5.0];
const REACTANCE_GRID = [0.2, 0.5, 1.0, 2.0, 5.0];

const PALETTES = {
  light: {
    bg: "#f4f8fb",
    panel: "#ffffff",
    grid: "#90a4ae",
    gridSoft: "#b0bec5",
    text: "#1f2933",
    accent: "#00796b",
    accentAlt: "#f57f17",
    match: "#1e88e5",
    path: "#6a1b9a",
    click: "#d81b60"
  },
  dark: {
    bg: "#0f1720",
    panel: "#16212d",
    grid: "#6f8796",
    gridSoft: "#51687a",
    text: "#e6edf3",
    accent: "#1dd3b0",
    accentAlt: "#ffb703",
    match: "#64b5f6",
    path: "#f28482",
    click: "#ffd166"
  }
};

const state = {
  mode: "impedance",
  theme: "light",
  clickedGamma: null,
  quizAnswer: null,
  calcPayload: null,
  handlersAttached: false
};

const dom = {
  appShell: document.getElementById("app-shell"),
  statusPill: document.getElementById("status-pill"),
  controlMessage: document.getElementById("control-message"),
  presetDropdown: document.getElementById("preset-dropdown"),
  loadExampleBtn: document.getElementById("load-example-btn"),
  resetBtn: document.getElementById("reset-btn"),
  rInput: document.getElementById("r-input"),
  xInput: document.getElementById("x-input"),
  rSlider: document.getElementById("r-slider"),
  xSlider: document.getElementById("x-slider"),
  z0Input: document.getElementById("z0-input"),
  freqInput: document.getElementById("freq-input"),
  lineLengthInput: document.getElementById("line-length-input"),
  lineUnitDropdown: document.getElementById("line-unit-dropdown"),
  velocityFactorInput: document.getElementById("velocity-factor-input"),
  chart: document.getElementById("smith-chart"),
  calcValues: document.getElementById("calc-values"),
  recommendationsPanel: document.getElementById("recommendations-panel"),
  comparisonPanel: document.getElementById("comparison-panel"),
  assistantSteps: document.getElementById("assistant-steps"),
  clickInspector: document.getElementById("click-inspector"),
  exportResultBtn: document.getElementById("export-result-btn"),
  exportChartBtn: document.getElementById("export-chart-btn"),
  tabButtons: document.querySelectorAll(".tab-btn"),
  tabPanels: document.querySelectorAll(".tab-content"),
  quizQuestion: document.getElementById("quiz-question"),
  quizOptions: document.getElementById("quiz-options"),
  generateQuizBtn: document.getElementById("generate-quiz-btn"),
  checkQuizBtn: document.getElementById("check-quiz-btn"),
  quizFeedback: document.getElementById("quiz-feedback")
};

function complex(re, im) {
  return { re, im };
}

function cAdd(a, b) {
  return complex(a.re + b.re, a.im + b.im);
}

function cSub(a, b) {
  return complex(a.re - b.re, a.im - b.im);
}

function cMul(a, b) {
  return complex(a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re);
}

function cDiv(a, b) {
  const denom = b.re * b.re + b.im * b.im;
  if (denom < EPSILON) {
    return complex(Number.POSITIVE_INFINITY, Number.POSITIVE_INFINITY);
  }
  return complex((a.re * b.re + a.im * b.im) / denom, (a.im * b.re - a.re * b.im) / denom);
}

function cAbs(a) {
  return Math.hypot(a.re, a.im);
}

function cArg(a) {
  return Math.atan2(a.im, a.re);
}

function cInv(a) {
  return cDiv(complex(1.0, 0.0), a);
}

function cNeg(a) {
  return complex(-a.re, -a.im);
}

function cExpj(theta) {
  return complex(Math.cos(theta), Math.sin(theta));
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function safeNumber(value, fallback) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
}

function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function formatComplex(value, decimals = 4) {
  if (!Number.isFinite(value.re) || !Number.isFinite(value.im)) {
    return "Infinity";
  }
  const sign = value.im >= 0 ? "+" : "-";
  return `${value.re.toFixed(decimals)} ${sign} j${Math.abs(value.im).toFixed(decimals)}`;
}

function finiteOrString(value, decimals = 4) {
  return Number.isFinite(value) ? value.toFixed(decimals) : "Infinity";
}

function getSelectedRadio(name, fallback) {
  const selected = document.querySelector(`input[name="${name}"]:checked`);
  return selected ? selected.value : fallback;
}

function setSelectedRadio(name, value) {
  const selected = document.querySelector(`input[name="${name}"][value="${value}"]`);
  if (selected) {
    selected.checked = true;
  }
}

function metricRowHtml(label, value, formula) {
  const hint = formula
    ? `<span class="formula-hint" title="${escapeHtml(formula)}">i</span>`
    : "";

  return `
    <div class="metric-row">
      <div class="metric-head">
        <span class="metric-label">${escapeHtml(label)}</span>
        ${hint}
      </div>
      <div class="metric-value">${escapeHtml(value)}</div>
    </div>
  `;
}

function normalizeImpedance(loadImpedance, z0Ohm) {
  return cDiv(loadImpedance, complex(z0Ohm, 0.0));
}

function impedanceToGamma(zNormalized) {
  const denominator = cAdd(zNormalized, complex(1.0, 0.0));
  if (cAbs(denominator) < EPSILON) {
    return complex(1.0, 0.0);
  }
  return cDiv(cSub(zNormalized, complex(1.0, 0.0)), denominator);
}

function gammaToImpedance(gamma) {
  const denominator = cSub(complex(1.0, 0.0), gamma);
  if (cAbs(denominator) < EPSILON) {
    return complex(Number.POSITIVE_INFINITY, Number.POSITIVE_INFINITY);
  }
  return cDiv(cAdd(complex(1.0, 0.0), gamma), denominator);
}

function impedanceToAdmittance(zNormalized) {
  if (cAbs(zNormalized) < EPSILON) {
    return complex(Number.POSITIVE_INFINITY, Number.POSITIVE_INFINITY);
  }
  return cInv(zNormalized);
}

function gammaMetrics(gamma) {
  const magnitude = cAbs(gamma);
  const angleDeg = (180.0 * cArg(gamma)) / Math.PI;

  let vswr;
  if (magnitude >= 1.0 - EPSILON) {
    vswr = Number.POSITIVE_INFINITY;
  } else {
    vswr = (1.0 + magnitude) / Math.max(EPSILON, 1.0 - magnitude);
  }

  let returnLossDb;
  if (magnitude < EPSILON) {
    returnLossDb = Number.POSITIVE_INFINITY;
  } else {
    returnLossDb = -20.0 * Math.log10(magnitude);
  }

  const sign = gamma.im >= 0 ? "+" : "-";
  const cartesian = `${gamma.re.toFixed(4)} ${sign} j${Math.abs(gamma.im).toFixed(4)}`;
  const polar = `${magnitude.toFixed(4)} angle ${angleDeg.toFixed(2)} deg`;

  return {
    magnitude,
    angleDeg,
    vswr,
    returnLossDb,
    cartesian,
    polar
  };
}

function rotateReflectionCoefficient(gammaLoad, lineLength, frequencyMHz, lineUnit, velocityFactor) {
  const freqHz = Math.max(EPSILON, frequencyMHz * 1e6);
  let lineLengthLambda;

  if (lineUnit === "meters") {
    const wavelength = (SPEED_OF_LIGHT * velocityFactor) / freqHz;
    lineLengthLambda = lineLength / Math.max(EPSILON, wavelength);
  } else {
    lineLengthLambda = lineLength;
  }

  const phaseShiftRad = -4.0 * Math.PI * lineLengthLambda;
  const rotated = cMul(gammaLoad, cExpj(phaseShiftRad));

  return {
    gammaInput: rotated,
    phaseShiftDeg: (180.0 * phaseShiftRad) / Math.PI,
    lineLengthLambda
  };
}

function buildRotationPath(gammaLoad, phaseShiftDeg, steps = 120) {
  const points = [];
  const phaseShiftRad = (Math.PI * phaseShiftDeg) / 180.0;
  const total = Math.max(2, steps);

  for (let idx = 0; idx <= total; idx += 1) {
    const ratio = idx / total;
    points.push(cMul(gammaLoad, cExpj(phaseShiftRad * ratio)));
  }

  return points;
}

function buildSimpleMatchingPath(zNormalized, steps = 80) {
  if (!Number.isFinite(zNormalized.re) || !Number.isFinite(zNormalized.im)) {
    return [];
  }

  const segmentReactive = [];
  const segmentResistive = [];
  const rStart = Math.max(0.01, zNormalized.re);
  const xStart = zNormalized.im;
  const halfSteps = Math.max(3, Math.floor(steps / 2));

  for (let idx = 0; idx <= halfSteps; idx += 1) {
    const ratio = idx / halfSteps;
    const xValue = xStart * (1.0 - ratio);
    segmentReactive.push(impedanceToGamma(complex(rStart, xValue)));
  }

  for (let idx = 0; idx <= halfSteps; idx += 1) {
    const ratio = idx / halfSteps;
    const rValue = rStart + (1.0 - rStart) * ratio;
    segmentResistive.push(impedanceToGamma(complex(rValue, 0.0)));
  }

  return [segmentReactive, segmentResistive];
}

function sampleCircle(center, radius, samples = 720) {
  const points = [];
  for (let idx = 0; idx <= samples; idx += 1) {
    const theta = (2.0 * Math.PI * idx) / samples;
    points.push(complex(center.re + radius * Math.cos(theta), center.im + radius * Math.sin(theta)));
  }
  return points;
}

function clipToUnitCircle(points, tolerance = 1.0008) {
  const clipped = [];
  let prevInside = false;

  for (const point of points) {
    const inside = cAbs(point) <= tolerance;
    if (inside) {
      clipped.push(point);
      prevInside = true;
    } else {
      if (prevInside) {
        clipped.push(null);
      }
      prevInside = false;
    }
  }

  return clipped;
}

function toXY(points) {
  const x = [];
  const y = [];

  for (const point of points) {
    if (point === null) {
      x.push(null);
      y.push(null);
    } else {
      x.push(point.re);
      y.push(point.im);
    }
  }

  return { x, y };
}

function modeTransform(gamma, mode) {
  return mode === "admittance" ? cNeg(gamma) : gamma;
}

function drawGridTraces(theme) {
  const palette = PALETTES[theme] || PALETTES.light;
  const traces = [];

  const boundary = sampleCircle(complex(0.0, 0.0), 1.0, 720);
  const boundaryXY = toXY(boundary);
  traces.push({
    x: boundaryXY.x,
    y: boundaryXY.y,
    mode: "lines",
    type: "scatter",
    line: { color: palette.grid, width: 2.2 },
    showlegend: false,
    hoverinfo: "skip"
  });

  traces.push({
    x: [-1.0, 1.0],
    y: [0.0, 0.0],
    mode: "lines",
    type: "scatter",
    line: { color: palette.gridSoft, width: 1.0, dash: "dot" },
    showlegend: false,
    hoverinfo: "skip"
  });

  traces.push({
    x: [0.0, 0.0],
    y: [-1.0, 1.0],
    mode: "lines",
    type: "scatter",
    line: { color: palette.gridSoft, width: 1.0, dash: "dot" },
    showlegend: false,
    hoverinfo: "skip"
  });

  for (const resistance of RESISTANCE_GRID) {
    const center = complex(resistance / (resistance + 1.0), 0.0);
    const radius = 1.0 / (resistance + 1.0);
    const points = clipToUnitCircle(sampleCircle(center, radius, 720));
    const xy = toXY(points);

    traces.push({
      x: xy.x,
      y: xy.y,
      mode: "lines",
      type: "scatter",
      line: { color: palette.gridSoft, width: 1.0 },
      showlegend: false,
      hoverinfo: "skip"
    });

    const labelGamma = impedanceToGamma(complex(resistance, 0.0));
    traces.push({
      x: [labelGamma.re],
      y: [0.03],
      mode: "text",
      type: "scatter",
      text: [`r=${resistance}`],
      textfont: { color: palette.text, size: 10 },
      showlegend: false,
      hoverinfo: "skip"
    });
  }

  for (const reactance of REACTANCE_GRID) {
    for (const sign of [1.0, -1.0]) {
      const xValue = sign * reactance;
      const center = complex(1.0, 1.0 / xValue);
      const radius = 1.0 / Math.abs(xValue);
      const points = clipToUnitCircle(sampleCircle(center, radius, 900));
      const xy = toXY(points);

      traces.push({
        x: xy.x,
        y: xy.y,
        mode: "lines",
        type: "scatter",
        line: { color: palette.gridSoft, width: 1.0 },
        showlegend: false,
        hoverinfo: "skip"
      });

      const labelPoint = impedanceToGamma(complex(1.0, xValue));
      const label = `${xValue > 0 ? "+" : "-"}j${reactance}`;
      traces.push({
        x: [labelPoint.re],
        y: [labelPoint.im],
        mode: "text",
        type: "scatter",
        text: [label],
        textfont: { color: palette.text, size: 10 },
        showlegend: false,
        hoverinfo: "skip"
      });
    }
  }

  return traces;
}

function buildSmithFigure(calc) {
  const palette = PALETTES[state.theme] || PALETTES.light;
  const traces = drawGridTraces(state.theme);

  const transformedRotation = calc.rotationPath.map((point) => modeTransform(point, state.mode));
  if (transformedRotation.length > 0) {
    const rotationXY = toXY(transformedRotation);
    traces.push({
      x: rotationXY.x,
      y: rotationXY.y,
      mode: "lines",
      type: "scatter",
      line: { color: palette.path, width: 2.0, dash: "dot" },
      name: "Line rotation",
      hovertemplate: "Rotation path<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>"
    });
  }

  calc.matchingSegments.forEach((segment, idx) => {
    const transformed = segment.map((point) => modeTransform(point, state.mode));
    const xy = toXY(transformed);
    traces.push({
      x: xy.x,
      y: xy.y,
      mode: "lines",
      type: "scatter",
      line: { color: palette.match, width: 2.3, dash: "dash" },
      name: `Match step ${idx + 1}`,
      showlegend: idx === 0,
      hovertemplate: "Matching path<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>"
    });
  });

  const transformedLoad = modeTransform(calc.gammaLoad, state.mode);
  const transformedInput = modeTransform(calc.gammaInput, state.mode);

  traces.push({
    x: [transformedLoad.re],
    y: [transformedLoad.im],
    mode: "markers+text",
    type: "scatter",
    marker: { size: 12, color: palette.accent, line: { color: palette.panel, width: 1.5 } },
    text: ["Load"],
    textposition: "top center",
    name: "Load point",
    hovertemplate: "Load point<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>"
  });

  traces.push({
    x: [transformedInput.re],
    y: [transformedInput.im],
    mode: "markers+text",
    type: "scatter",
    marker: { size: 12, color: palette.accentAlt, line: { color: palette.panel, width: 1.5 } },
    text: ["After line"],
    textposition: "bottom center",
    name: "Input point",
    hovertemplate: "Input point<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>"
  });

  const counterpart = cNeg(calc.gammaInput);
  const transformedCounterpart = modeTransform(counterpart, state.mode);
  const counterpartLabel = state.mode === "admittance" ? "Impedance point" : "Admittance point";
  traces.push({
    x: [transformedCounterpart.re],
    y: [transformedCounterpart.im],
    mode: "markers+text",
    type: "scatter",
    marker: { size: 10, symbol: "diamond", color: palette.match },
    text: [counterpartLabel],
    textposition: "middle right",
    name: counterpartLabel,
    hovertemplate: `${counterpartLabel}<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>`
  });

  if (state.clickedGamma) {
    const transformedClick = modeTransform(state.clickedGamma, state.mode);
    traces.push({
      x: [transformedClick.re],
      y: [transformedClick.im],
      mode: "markers+text",
      type: "scatter",
      marker: { size: 13, symbol: "x", color: palette.click },
      text: ["Inspect"],
      textposition: "middle left",
      name: "Clicked point",
      hovertemplate: "Clicked point<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>"
    });
  }

  const modeLabel = state.mode === "admittance" ? "Admittance view" : "Impedance view";

  const layout = {
    paper_bgcolor: palette.bg,
    plot_bgcolor: palette.panel,
    font: { family: "IBM Plex Sans, Segoe UI, sans-serif", color: palette.text },
    margin: { l: 20, r: 20, t: 20, b: 20 },
    transition: { duration: 350, easing: "cubic-in-out" },
    legend: { orientation: "h", y: -0.07 },
    xaxis: {
      range: [-1.05, 1.05],
      showgrid: false,
      zeroline: false,
      showticklabels: false,
      scaleanchor: "y",
      scaleratio: 1
    },
    yaxis: {
      range: [-1.05, 1.05],
      showgrid: false,
      zeroline: false,
      showticklabels: false
    },
    annotations: [
      {
        x: -0.98,
        y: 0.97,
        xref: "x",
        yref: "y",
        text: modeLabel,
        showarrow: false,
        font: { size: 11, color: palette.text },
        bgcolor: palette.panel,
        bordercolor: palette.gridSoft,
        borderwidth: 1,
        borderpad: 4
      }
    ]
  };

  const config = {
    responsive: true,
    displaylogo: false,
    modeBarButtonsToRemove: ["select2d", "lasso2d"],
    toImageButtonOptions: {
      filename: "interactive_smith_chart",
      format: "png"
    }
  };

  return { traces, layout, config };
}

function suggestMatchingNetworks(loadImpedance, z0Ohm, frequencyMHz, yNormalized, gammaMagnitude) {
  const suggestions = [];
  const freqHz = frequencyMHz * 1e6;

  if (loadImpedance.im > 0.25) {
    const capacitorF = 1.0 / (2.0 * Math.PI * Math.max(freqHz, 1.0) * loadImpedance.im);
    suggestions.push(
      `Series capacitor candidate: approximately ${(capacitorF * 1e12).toFixed(2)} pF to cancel +jX.`
    );
  } else if (loadImpedance.im < -0.25) {
    const inductorH = Math.abs(loadImpedance.im) / (2.0 * Math.PI * Math.max(freqHz, 1.0));
    suggestions.push(
      `Series inductor candidate: approximately ${(inductorH * 1e9).toFixed(2)} nH to cancel -jX.`
    );
  } else {
    suggestions.push("Series reactance is already close to zero; focus on resistive transformation.");
  }

  if (Number.isFinite(yNormalized.im) && Math.abs(yNormalized.im) > 0.03) {
    const susceptanceSiemens = yNormalized.im / z0Ohm;
    if (yNormalized.im > 0) {
      const inductorH = 1.0 / (2.0 * Math.PI * Math.max(freqHz, 1.0) * Math.abs(susceptanceSiemens));
      suggestions.push(
        `Shunt inductor candidate: approximately ${(inductorH * 1e9).toFixed(2)} nH to neutralize +jB.`
      );
    } else {
      const capacitorF = Math.abs(susceptanceSiemens) / (2.0 * Math.PI * Math.max(freqHz, 1.0));
      suggestions.push(
        `Shunt capacitor candidate: approximately ${(capacitorF * 1e12).toFixed(2)} pF to neutralize -jB.`
      );
    }
  }

  const resistanceRatio = loadImpedance.re / Math.max(z0Ohm, 1e-9);
  if (resistanceRatio < 0.5 || resistanceRatio > 2.0) {
    suggestions.push("L-section network is recommended because resistance is far from Z0.");
  }

  if (gammaMagnitude > 0.2) {
    suggestions.push("Single-stub matching is a strong candidate; tune stub length and position on the constant-SWR circle.");
  } else {
    suggestions.push("Load is already fairly close to match; fine trimming may be enough.");
  }

  suggestions.push("These are starting points for design exploration, not guaranteed final hardware values.");
  return suggestions;
}

function buildAssistantSteps(loadImpedance, z0Ohm, zLoadNormalized, gammaLoad, zInputNormalized, lineLengthLambda, lineUnit) {
  const steps = [
    `Normalize the load: z = ZL / Z0 = ${formatComplex(zLoadNormalized, 3)}.`,
    `Plot Gamma(load) = ${formatComplex(gammaLoad, 4)} on the Smith Chart.`,
    `Move along the transmission line by ${lineLengthLambda.toFixed(4)} lambda equivalent (${lineUnit}).`,
    `New input point gives z_in = ${formatComplex(zInputNormalized, 3)} (normalized).`,
    "Cancel the reactive part first (series or shunt), then transform resistance toward 1 + j0 using an L-section or stub strategy.",
    `Matched target is always Z0 = ${z0Ohm.toFixed(2)} ohm where Gamma approaches 0.`
  ];

  if (Math.abs(loadImpedance.im) > 0.0) {
    const direction = loadImpedance.im > 0
      ? "downward (capacitive compensation)"
      : "upward (inductive compensation)";
    steps.push(`On the chart, start by moving ${direction} to reach the real axis.`);
  }

  return steps;
}

function buildNumericOptions(correctValue, spread, precision) {
  const candidates = [
    correctValue,
    correctValue * (1.0 + spread),
    Math.max(0.01, correctValue * (1.0 - spread)),
    correctValue * (1.0 + spread * 1.8)
  ];

  const labels = candidates.map((value) => value.toFixed(precision));
  const uniqueLabels = [...new Set(labels)];

  for (let idx = uniqueLabels.length - 1; idx > 0; idx -= 1) {
    const randomIdx = Math.floor(Math.random() * (idx + 1));
    [uniqueLabels[idx], uniqueLabels[randomIdx]] = [uniqueLabels[randomIdx], uniqueLabels[idx]];
  }

  return {
    options: uniqueLabels,
    answer: correctValue.toFixed(precision)
  };
}

function generateQuizQuestion(calcPayload) {
  if (!calcPayload) {
    return {
      question: "Generate calculations first to unlock quiz mode.",
      options: ["Run the simulator"],
      answer: "Run the simulator",
      explanation: "Quiz mode uses live simulation values."
    };
  }

  const questionPool = ["vswr", "returnLoss", "compensation"];
  let selected = questionPool[Math.floor(Math.random() * questionPool.length)];

  if (selected === "vswr") {
    const vswr = Number(calcPayload.vswr);
    if (Number.isFinite(vswr) && vswr <= 50.0) {
      const built = buildNumericOptions(vswr, 0.18, 2);
      return {
        question: "For the current load, what is the closest VSWR value?",
        options: built.options,
        answer: built.answer,
        explanation: "VSWR = (1 + |Gamma|) / (1 - |Gamma|)."
      };
    }
    selected = "returnLoss";
  }

  if (selected === "returnLoss") {
    const returnLoss = Math.max(0.01, Number(calcPayload.return_loss_db));
    const built = buildNumericOptions(returnLoss, 0.25, 2);
    return {
      question: "What is the closest return loss in dB for this case?",
      options: built.options,
      answer: built.answer,
      explanation: "Return Loss = -20 log10(|Gamma|). Higher is better."
    };
  }

  const reactance = Number(calcPayload.x_ohm);
  let answer;
  if (reactance > 0.1) {
    answer = "Series capacitor";
  } else if (reactance < -0.1) {
    answer = "Series inductor";
  } else {
    answer = "No major series reactance needed";
  }

  const options = [
    "Series capacitor",
    "Series inductor",
    "No major series reactance needed",
    "Increase Z0 only"
  ];

  for (let idx = options.length - 1; idx > 0; idx -= 1) {
    const randomIdx = Math.floor(Math.random() * (idx + 1));
    [options[idx], options[randomIdx]] = [options[randomIdx], options[idx]];
  }

  return {
    question: "Which first series component is the best starting point?",
    options,
    answer,
    explanation: "Positive X suggests capacitive cancellation, negative X suggests inductive cancellation."
  };
}

function renderQuizOptions(options) {
  dom.quizOptions.innerHTML = options
    .map(
      (option, index) => `
        <label class="quiz-option" for="quiz-opt-${index}">
          <input type="radio" id="quiz-opt-${index}" name="quiz-option" value="${escapeHtml(option)}" />
          <span>${escapeHtml(option)}</span>
        </label>
      `
    )
    .join("");
}

function selectedQuizOption() {
  const selected = document.querySelector('input[name="quiz-option"]:checked');
  return selected ? selected.value : null;
}

function setControlMessage(message) {
  dom.controlMessage.textContent = message;
}

function setStatus(ok, text) {
  dom.statusPill.textContent = text;
  dom.statusPill.className = ok ? "status-pill ok" : "status-pill warn";
}

function setTheme(themeValue) {
  state.theme = themeValue === "dark" ? "dark" : "light";
  dom.appShell.className = state.theme === "dark" ? "theme-dark" : "theme-light";
}

function sanitizeInputValues() {
  const warnings = [];

  let r = safeNumber(dom.rInput.value, PRESET_CASES[DEFAULT_CASE].r);
  if (r < 0.0) {
    warnings.push("Resistance cannot be negative; clipped to 0 ohm.");
    r = 0.0;
  }

  let x = safeNumber(dom.xInput.value, PRESET_CASES[DEFAULT_CASE].x);

  let z0 = safeNumber(dom.z0Input.value, PRESET_CASES[DEFAULT_CASE].z0);
  if (z0 <= 0.0) {
    warnings.push("Characteristic impedance Z0 must be positive; reset to 50 ohm.");
    z0 = 50.0;
  }

  let frequencyMHz = safeNumber(dom.freqInput.value, PRESET_CASES[DEFAULT_CASE].freqMHz);
  if (frequencyMHz <= 0.0) {
    warnings.push("Frequency must be positive; reset to 1000 MHz.");
    frequencyMHz = 1000.0;
  }

  let lineLength = safeNumber(dom.lineLengthInput.value, PRESET_CASES[DEFAULT_CASE].lineLength);
  if (lineLength < 0.0) {
    warnings.push("Line length cannot be negative; clipped to 0.");
    lineLength = 0.0;
  }

  let velocityFactor = safeNumber(dom.velocityFactorInput.value, PRESET_CASES[DEFAULT_CASE].velocityFactor);
  if (velocityFactor <= 0.0) {
    warnings.push("Velocity factor must be > 0; reset to 1.0.");
    velocityFactor = 1.0;
  }
  if (velocityFactor > 1.0) {
    warnings.push("Velocity factor above 1.0 is non-physical; clipped to 1.0.");
    velocityFactor = 1.0;
  }

  const lineUnit = dom.lineUnitDropdown.value === "meters" ? "meters" : "wavelengths";

  return {
    values: { r, x, z0, frequencyMHz, lineLength, velocityFactor, lineUnit },
    warnings
  };
}

function writeSanitizedValues(values) {
  dom.rInput.value = values.r;
  dom.xInput.value = values.x;
  dom.rSlider.value = clamp(values.r, 0.0, 200.0);
  dom.xSlider.value = clamp(values.x, -200.0, 200.0);
  dom.z0Input.value = values.z0;
  dom.freqInput.value = values.frequencyMHz;
  dom.lineLengthInput.value = values.lineLength;
  dom.velocityFactorInput.value = values.velocityFactor;
  dom.lineUnitDropdown.value = values.lineUnit;
}

function renderMetrics(calc, warnings) {
  const rows = [];

  if (warnings.length > 0) {
    rows.push(`<div class="warning-block">Input validation: ${escapeHtml(warnings.join(" "))}</div>`);
  }

  rows.push(metricRowHtml("Load impedance ZL", `${formatComplex(calc.loadImpedance, 3)} ohm`));
  rows.push(metricRowHtml("Normalized load zL", formatComplex(calc.zLoadNorm, 4), "z = ZL / Z0"));
  rows.push(metricRowHtml("Input normalized z_in", formatComplex(calc.zInputNorm, 4)));
  rows.push(metricRowHtml("Admittance y_in", formatComplex(calc.yInputNorm, 4)));
  rows.push(metricRowHtml("Gamma (cartesian)", calc.metrics.cartesian, "Gamma = (z - 1) / (z + 1)"));
  rows.push(metricRowHtml("Gamma (polar)", calc.metrics.polar));
  rows.push(metricRowHtml("|Gamma|", finiteOrString(calc.metrics.magnitude, 4)));
  rows.push(metricRowHtml("Angle(Gamma)", `${finiteOrString(calc.metrics.angleDeg, 2)} deg`));
  rows.push(metricRowHtml("VSWR", finiteOrString(calc.metrics.vswr, 3), "VSWR = (1 + |Gamma|) / (1 - |Gamma|)"));
  rows.push(metricRowHtml("Return loss", `${finiteOrString(calc.metrics.returnLossDb, 2)} dB`, "Return Loss = -20 log10(|Gamma|)"));
  rows.push(metricRowHtml("Line rotation", `${calc.phaseShiftDeg.toFixed(2)} deg`));

  dom.calcValues.innerHTML = rows.join("");
}

function renderRecommendations(suggestions) {
  dom.recommendationsPanel.innerHTML = `<ul class="recommendation-list">${suggestions
    .map((item) => `<li>${escapeHtml(item)}</li>`)
    .join("")}</ul>`;
}

function renderComparison(calc) {
  dom.comparisonPanel.innerHTML = `
    <table class="comparison-table">
      <tbody>
        <tr><th>Original load</th><td>${escapeHtml(formatComplex(calc.loadImpedance, 3))} ohm</td></tr>
        <tr><th>Normalized load</th><td>${escapeHtml(formatComplex(calc.zLoadNorm, 4))}</td></tr>
        <tr><th>After line</th><td>${escapeHtml(formatComplex(calc.zInputNorm, 4))}</td></tr>
        <tr><th>Ideal matched</th><td>1.0000 + j0.0000 (normalized)</td></tr>
        <tr><th>Target in ohm</th><td>${calc.z0Ohm.toFixed(3)} + j0.000 ohm</td></tr>
      </tbody>
    </table>
  `;
}

function renderAssistant(steps) {
  dom.assistantSteps.innerHTML = steps.map((step) => `<li>${escapeHtml(step)}</li>`).join("");
}

function renderClickInspector() {
  if (!state.clickedGamma) {
    dom.clickInspector.innerHTML = '<div class="empty-state">Click inside the Smith Chart to inspect any point and its derived impedance/admittance.</div>';
    return;
  }

  const clickedZ = gammaToImpedance(state.clickedGamma);
  const clickedY = impedanceToAdmittance(clickedZ);
  const clickedMetrics = gammaMetrics(state.clickedGamma);

  dom.clickInspector.innerHTML = [
    metricRowHtml("Clicked Gamma", formatComplex(state.clickedGamma, 4)),
    metricRowHtml("Clicked z", formatComplex(clickedZ, 4)),
    metricRowHtml("Clicked y", formatComplex(clickedY, 4)),
    metricRowHtml("Clicked VSWR", finiteOrString(clickedMetrics.vswr, 3))
  ].join("");
}

function buildExportPayload() {
  return {
    project: "Interactive Smith Chart Visualizer (Advanced + Unique)",
    generated_at: new Date().toISOString(),
    result: state.calcPayload
  };
}

function downloadBlob(content, filename, mimeType) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

function applyPreset(name, message) {
  const preset = PRESET_CASES[name] || PRESET_CASES[DEFAULT_CASE];
  dom.presetDropdown.value = name in PRESET_CASES ? name : DEFAULT_CASE;
  dom.rInput.value = preset.r;
  dom.xInput.value = preset.x;
  dom.rSlider.value = preset.r;
  dom.xSlider.value = preset.x;
  dom.z0Input.value = preset.z0;
  dom.freqInput.value = preset.freqMHz;
  dom.lineLengthInput.value = preset.lineLength;
  dom.lineUnitDropdown.value = preset.lineUnit;
  dom.velocityFactorInput.value = preset.velocityFactor;

  state.clickedGamma = null;
  setControlMessage(message);
  recompute();
}

function activateTab(tabName) {
  dom.tabButtons.forEach((button) => {
    button.classList.toggle("active", button.dataset.tab === tabName);
  });
  dom.tabPanels.forEach((panel) => {
    panel.classList.toggle("active", panel.id === `tab-${tabName}`);
  });
}

function recompute() {
  state.mode = getSelectedRadio("mode-toggle", "impedance");
  setTheme(getSelectedRadio("theme-toggle", "light"));

  const { values, warnings } = sanitizeInputValues();
  writeSanitizedValues(values);

  const loadImpedance = complex(values.r, values.x);
  const zLoadNorm = normalizeImpedance(loadImpedance, values.z0);
  const gammaLoad = impedanceToGamma(zLoadNorm);

  const rotated = rotateReflectionCoefficient(
    gammaLoad,
    values.lineLength,
    values.frequencyMHz,
    values.lineUnit,
    values.velocityFactor
  );

  const gammaInput = rotated.gammaInput;
  const zInputNorm = gammaToImpedance(gammaInput);
  const yInputNorm = impedanceToAdmittance(zInputNorm);
  const metrics = gammaMetrics(gammaInput);

  if (state.clickedGamma && cAbs(state.clickedGamma) > 1.1) {
    state.clickedGamma = null;
  }

  const calc = {
    z0Ohm: values.z0,
    loadImpedance,
    zLoadNorm,
    gammaLoad,
    gammaInput,
    zInputNorm,
    yInputNorm,
    metrics,
    phaseShiftDeg: rotated.phaseShiftDeg,
    lineLengthLambda: rotated.lineLengthLambda,
    rotationPath: buildRotationPath(gammaLoad, rotated.phaseShiftDeg),
    matchingSegments: buildSimpleMatchingPath(zInputNorm)
  };

  const figure = buildSmithFigure(calc);
  Plotly.react(dom.chart, figure.traces, figure.layout, figure.config);

  const suggestions = suggestMatchingNetworks(
    loadImpedance,
    values.z0,
    values.frequencyMHz,
    yInputNorm,
    metrics.magnitude
  );

  const assistantSteps = buildAssistantSteps(
    loadImpedance,
    values.z0,
    zLoadNorm,
    gammaLoad,
    zInputNorm,
    rotated.lineLengthLambda,
    values.lineUnit
  );

  renderMetrics(calc, warnings);
  renderRecommendations(suggestions);
  renderComparison(calc);
  renderAssistant(assistantSteps);
  renderClickInspector();

  if (warnings.length > 0) {
    setStatus(false, "Input adjusted");
  } else {
    setStatus(true, "Simulation healthy");
  }

  const vswrNumeric = Number.isFinite(metrics.vswr) ? metrics.vswr : 1e9;
  const returnLossNumeric = Number.isFinite(metrics.returnLossDb) ? metrics.returnLossDb : 120.0;

  state.calcPayload = {
    r_ohm: values.r,
    x_ohm: values.x,
    z0_ohm: values.z0,
    frequency_mhz: values.frequencyMHz,
    line_length: values.lineLength,
    line_unit: values.lineUnit,
    velocity_factor: values.velocityFactor,
    line_length_lambda: rotated.lineLengthLambda,
    mode: state.mode,
    z_load_norm: {
      real: Number.isFinite(zLoadNorm.re) ? zLoadNorm.re : null,
      imag: Number.isFinite(zLoadNorm.im) ? zLoadNorm.im : null,
      display: formatComplex(zLoadNorm, 6)
    },
    z_input_norm: {
      real: Number.isFinite(zInputNorm.re) ? zInputNorm.re : null,
      imag: Number.isFinite(zInputNorm.im) ? zInputNorm.im : null,
      display: formatComplex(zInputNorm, 6)
    },
    y_input_norm: {
      real: Number.isFinite(yInputNorm.re) ? yInputNorm.re : null,
      imag: Number.isFinite(yInputNorm.im) ? yInputNorm.im : null,
      display: formatComplex(yInputNorm, 6)
    },
    gamma: {
      real: Number.isFinite(gammaInput.re) ? gammaInput.re : null,
      imag: Number.isFinite(gammaInput.im) ? gammaInput.im : null,
      magnitude: Number.isFinite(metrics.magnitude) ? metrics.magnitude : null,
      angle_deg: Number.isFinite(metrics.angleDeg) ? metrics.angleDeg : null,
      cartesian: metrics.cartesian,
      polar: metrics.polar
    },
    vswr: vswrNumeric,
    return_loss_db: returnLossNumeric,
    phase_shift_deg: rotated.phaseShiftDeg,
    suggestions,
    warnings
  };

  if (!state.handlersAttached) {
    dom.chart.on("plotly_click", (event) => {
      if (!event.points || event.points.length === 0) {
        return;
      }

      const point = event.points[0];
      const x = Number(point.x);
      const y = Number(point.y);
      if (!Number.isFinite(x) || !Number.isFinite(y)) {
        return;
      }

      let clickedGamma = complex(x, y);
      if (state.mode === "admittance") {
        clickedGamma = cNeg(clickedGamma);
      }

      if (cAbs(clickedGamma) > 1.1) {
        return;
      }

      state.clickedGamma = clickedGamma;
      setControlMessage("Point inspected from chart.");
      recompute();
    });

    state.handlersAttached = true;
  }
}

function bindEvents() {
  dom.loadExampleBtn.addEventListener("click", () => {
    applyPreset(dom.presetDropdown.value, `Loaded preset: ${dom.presetDropdown.value}.`);
  });

  dom.resetBtn.addEventListener("click", () => {
    applyPreset(DEFAULT_CASE, "Reset complete. Default case restored.");
  });

  dom.presetDropdown.addEventListener("change", () => {
    applyPreset(dom.presetDropdown.value, `Loaded preset: ${dom.presetDropdown.value}.`);
  });

  dom.rInput.addEventListener("input", () => {
    dom.rSlider.value = clamp(safeNumber(dom.rInput.value, 0.0), 0.0, 200.0);
    setControlMessage("Manual control active.");
    recompute();
  });

  dom.xInput.addEventListener("input", () => {
    dom.xSlider.value = clamp(safeNumber(dom.xInput.value, 0.0), -200.0, 200.0);
    setControlMessage("Manual control active.");
    recompute();
  });

  dom.rSlider.addEventListener("input", () => {
    dom.rInput.value = dom.rSlider.value;
    setControlMessage("Manual control active.");
    recompute();
  });

  dom.xSlider.addEventListener("input", () => {
    dom.xInput.value = dom.xSlider.value;
    setControlMessage("Manual control active.");
    recompute();
  });

  [
    dom.z0Input,
    dom.freqInput,
    dom.lineLengthInput,
    dom.velocityFactorInput,
    dom.lineUnitDropdown
  ].forEach((element) => {
    element.addEventListener("input", () => {
      setControlMessage("Manual control active.");
      recompute();
    });
    element.addEventListener("change", () => {
      setControlMessage("Manual control active.");
      recompute();
    });
  });

  document.querySelectorAll('input[name="mode-toggle"]').forEach((radio) => {
    radio.addEventListener("change", () => {
      setControlMessage("Display mode changed.");
      recompute();
    });
  });

  document.querySelectorAll('input[name="theme-toggle"]').forEach((radio) => {
    radio.addEventListener("change", () => {
      setControlMessage("Theme changed.");
      recompute();
    });
  });

  dom.exportResultBtn.addEventListener("click", () => {
    if (!state.calcPayload) {
      setControlMessage("Run the simulator before exporting.");
      return;
    }
    const payload = buildExportPayload();
    downloadBlob(JSON.stringify(payload, null, 2), "smith_chart_result.json", "application/json");
    setControlMessage("Result exported as JSON.");
  });

  dom.exportChartBtn.addEventListener("click", () => {
    Plotly.downloadImage(dom.chart, {
      filename: "smith_chart",
      format: "png",
      width: 1400,
      height: 1100,
      scale: 2
    });
    setControlMessage("Chart image export started.");
  });

  dom.tabButtons.forEach((button) => {
    button.addEventListener("click", () => {
      activateTab(button.dataset.tab);
    });
  });

  dom.generateQuizBtn.addEventListener("click", () => {
    const question = generateQuizQuestion(state.calcPayload);
    state.quizAnswer = {
      answer: question.answer,
      explanation: question.explanation
    };

    dom.quizQuestion.textContent = question.question;
    renderQuizOptions(question.options);
    dom.quizFeedback.textContent = "New quiz ready.";
    dom.quizFeedback.className = "quiz-feedback info";
  });

  dom.checkQuizBtn.addEventListener("click", () => {
    if (!state.quizAnswer) {
      dom.quizFeedback.textContent = "Generate a quiz first.";
      dom.quizFeedback.className = "quiz-feedback warn";
      return;
    }

    const selected = selectedQuizOption();
    if (!selected) {
      dom.quizFeedback.textContent = "Choose an option before checking.";
      dom.quizFeedback.className = "quiz-feedback warn";
      return;
    }

    if (selected === state.quizAnswer.answer) {
      dom.quizFeedback.textContent = `Correct. ${state.quizAnswer.explanation}`;
      dom.quizFeedback.className = "quiz-feedback success";
    } else {
      dom.quizFeedback.textContent = `Not correct. ${state.quizAnswer.explanation}`;
      dom.quizFeedback.className = "quiz-feedback warn";
    }
  });
}

function initialize() {
  setSelectedRadio("theme-toggle", "light");
  setSelectedRadio("mode-toggle", "impedance");
  bindEvents();
  applyPreset(DEFAULT_CASE, "Ready.");
}

initialize();
