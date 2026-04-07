# Interactive Smith Chart Visualizer (Advanced + Unique)

## Abstract
The Interactive Smith Chart Visualizer is a modern, educational, and engineering-focused dashboard for transmission line impedance matching. It combines a mathematically correct Smith Chart, live impedance/admittance transformations, guided matching recommendations, and classroom-friendly learning tools such as step-by-step explanations and quiz mode. The project is designed for final-year demonstrations where both technical depth and clear presentation are required.

## Key Features
- Fully drawn Smith Chart with resistance and reactance circles.
- Inputs for load impedance, characteristic impedance, frequency, and line length.
- Normalized impedance and admittance conversion.
- Reflection coefficient (cartesian and polar), VSWR, and return loss.
- Interactive point click inspection on the chart.
- Smooth line rotation path animation when line length changes.
- Impedance mode and admittance mode toggle.
- Rule-based matching recommendations:
  - Series capacitor or inductor
  - Shunt capacitor or inductor
  - L-section suggestion
  - Single-stub suggestion
- Step-by-step matching assistant panel.
- Comparison panel for original load, normalized load, and target matched condition.
- Presets for:
  - 25 + j40 ohm
  - 100 - j30 ohm
  - 75 + j0 ohm
  - 30 - j60 ohm
- Reset, Load Example, Export Result (JSON), and Export Chart Image (PNG).
- Light and dark themes with responsive, presentation-ready dashboard styling.
- Quiz mode for classroom engagement.

## Technology Stack
- Python
- Dash (web app framework)
- Plotly (interactive charting)
- Kaleido (chart image export)
- Static Web Edition for GitHub Pages (HTML/CSS/JavaScript + Plotly.js)

## Project Structure
```text
ntl/
  app.py
  requirements.txt
  README.md
  docs/
    .nojekyll
    index.html
    styles.css
    app.js
  .github/
    workflows/
      deploy-pages.yml
  assets/
    styles.css
  smithviz/
    __init__.py
    chart_engine.py
    export_utils.py
    math_engine.py
    presets.py
    quiz_mode.py
    suggestion_engine.py
    ui_layout.py
```

## Setup Instructions
1. Create and activate a virtual environment (recommended):
   - Windows PowerShell:
     - `python -m venv .venv`
     - `.\.venv\Scripts\Activate.ps1`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Run the app:
   - `python app.py`
4. Open in browser:
   - `http://127.0.0.1:8050`

## GitHub Pages Deployment
This repository includes a static browser-side build in `docs/` so the visualizer can run on GitHub Pages without a Python server.

1. Push `main` branch updates to GitHub.
2. In GitHub repository settings, open **Pages** and set source to **GitHub Actions**.
3. Workflow file `deploy-pages.yml` auto-deploys `docs/` on each push to `main`.
4. Published URL format:
  - `https://harikrishnan120a.github.io/smith-chart-visualiser/`

Notes:
- Dash server deployment (`app.py`) and GitHub Pages deployment (`docs/`) are both supported.
- Use Dash for full Python-backed local development; use Pages for zero-backend sharing/demo links.

## Usage Flow
1. Enter load impedance R and X (or use sliders).
2. Set Z0, frequency, and line length.
3. Switch between impedance and admittance views if needed.
4. Observe chart point movement and calculated metrics.
5. Open matching assistant tab for guided steps.
6. Check recommendations in the right panel.
7. Use quiz mode for practice.
8. Export results and chart for reports or presentations.

## Engineering Formulas Used
- z = ZL / Z0
- Gamma = (z - 1) / (z + 1)
- z = (1 + Gamma) / (1 - Gamma)
- y = 1 / z
- VSWR = (1 + |Gamma|) / (1 - |Gamma|)
- Return Loss = -20 log10(|Gamma|)
- Line rotation: Gamma_in = Gamma_L * exp(-j * 4 * pi * l / lambda)

## Input Validation
- Negative resistance is clipped to 0 ohm.
- Non-positive Z0 defaults to 50 ohm.
- Non-positive frequency defaults to 1000 MHz.
- Negative line length is clipped to 0.
- Velocity factor is constrained to (0, 1].

## Sample Test Values
- Case 1: ZL = 25 + j40 ohm, Z0 = 50 ohm, f = 1000 MHz, l = 0.08 lambda
- Case 2: ZL = 100 - j30 ohm, Z0 = 50 ohm, f = 1800 MHz, l = 0.12 lambda
- Case 3: ZL = 75 + j0 ohm, Z0 = 50 ohm, f = 900 MHz, l = 0.05 lambda
- Case 4: ZL = 30 - j60 ohm, Z0 = 50 ohm, f = 2400 MHz, l = 0.16 lambda

## Notes for Academic Demo
- The recommendation engine is intentionally rule-based and educational.
- Suggested component values are first-pass estimates, not guaranteed final hardware values.
- The app is ideal for mini-project and viva explanation with both conceptual and practical outputs.

## Viva / Project Explanation Points
1. Why normalization is required before using a Smith Chart.
2. How Gamma represents mismatch in both magnitude and phase.
3. Why moving along a lossless line keeps |Gamma| constant.
4. How VSWR and return loss relate to real RF system quality.
5. Difference between impedance and admittance views.
6. Why matching can be done using series-shunt, L-match, or stub methods.
7. Limits of rule-based recommendations compared to full optimization tools.

## Future Enhancements
1. Add lossy line model (attenuation and complex propagation constant).
2. Add full automatic matching optimizer (single/double stub synthesis).
3. Add frequency sweep mode with bandwidth plots.
4. Add Touchstone (S-parameter) import for measured devices.
5. Add PDF report generation with embedded chart and calculations.
6. Add collaborative classroom mode and quiz scoring leaderboard.

## License
This project is intended for educational and academic demonstration use.
