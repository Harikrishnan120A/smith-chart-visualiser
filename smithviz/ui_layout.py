"""Dash layout for the Interactive Smith Chart Visualizer."""

from __future__ import annotations

from dash import dcc, html

from .presets import DEFAULT_CASE, PRESET_CASES, get_case


def build_layout() -> html.Div:
    defaults = get_case(DEFAULT_CASE)

    return html.Div(
        id="app-shell",
        className="theme-light",
        children=[
            dcc.Store(id="calc-store"),
            dcc.Store(id="quiz-answer-store"),
            html.Div(
                className="dashboard-shell",
                children=[
                    html.Header(
                        className="topbar",
                        children=[
                            html.Div(
                                className="brand-block",
                                children=[
                                    html.H1("Interactive Smith Chart Visualizer", className="app-title"),
                                    html.P(
                                        "Advanced educational + engineering dashboard for transmission line matching",
                                        className="app-subtitle",
                                    ),
                                ],
                            ),
                            html.Div(
                                className="topbar-actions",
                                children=[
                                    html.Div(
                                        className="toggle-card",
                                        children=[
                                            html.Label("Theme", className="field-label"),
                                            dcc.RadioItems(
                                                id="theme-toggle",
                                                options=[
                                                    {"label": "Light", "value": "light"},
                                                    {"label": "Dark", "value": "dark"},
                                                ],
                                                value="light",
                                                inline=True,
                                                className="compact-radio",
                                            ),
                                        ],
                                    ),
                                    html.Div(id="status-pill", className="status-pill ok", children="Ready"),
                                ],
                            ),
                        ],
                    ),
                    html.Div(
                        className="main-grid",
                        children=[
                            html.Section(
                                className="panel panel-left",
                                children=[
                                    html.Div(
                                        className="card",
                                        children=[
                                            html.H3("Inputs and Controls", className="card-title"),
                                            html.Div(
                                                className="field-group",
                                                children=[
                                                    html.Label("Preset Cases", className="field-label"),
                                                    dcc.Dropdown(
                                                        id="preset-dropdown",
                                                        options=[
                                                            {"label": name, "value": name}
                                                            for name in PRESET_CASES.keys()
                                                        ],
                                                        value=DEFAULT_CASE,
                                                        clearable=False,
                                                    ),
                                                ],
                                            ),
                                            html.Div(
                                                className="button-row",
                                                children=[
                                                    html.Button("Load Example", id="load-example-btn", className="btn btn-primary"),
                                                    html.Button("Reset", id="reset-btn", className="btn btn-secondary"),
                                                ],
                                            ),
                                            html.Div(
                                                className="field-group",
                                                children=[
                                                    html.Label("Load Resistance R (ohm)", className="field-label"),
                                                    dcc.Input(
                                                        id="r-input",
                                                        type="number",
                                                        value=defaults["r"],
                                                        debounce=True,
                                                        className="number-input",
                                                    ),
                                                    dcc.Slider(
                                                        id="r-slider",
                                                        min=0,
                                                        max=200,
                                                        step=0.5,
                                                        value=defaults["r"],
                                                        tooltip={"placement": "bottom"},
                                                    ),
                                                ],
                                            ),
                                            html.Div(
                                                className="field-group",
                                                children=[
                                                    html.Label("Load Reactance X (ohm)", className="field-label"),
                                                    dcc.Input(
                                                        id="x-input",
                                                        type="number",
                                                        value=defaults["x"],
                                                        debounce=True,
                                                        className="number-input",
                                                    ),
                                                    dcc.Slider(
                                                        id="x-slider",
                                                        min=-200,
                                                        max=200,
                                                        step=0.5,
                                                        value=defaults["x"],
                                                        tooltip={"placement": "bottom"},
                                                    ),
                                                ],
                                            ),
                                            html.Div(
                                                className="two-col",
                                                children=[
                                                    html.Div(
                                                        className="field-group",
                                                        children=[
                                                            html.Label("Characteristic Impedance Z0 (ohm)", className="field-label"),
                                                            dcc.Input(
                                                                id="z0-input",
                                                                type="number",
                                                                value=defaults["z0"],
                                                                debounce=True,
                                                                className="number-input",
                                                            ),
                                                        ],
                                                    ),
                                                    html.Div(
                                                        className="field-group",
                                                        children=[
                                                            html.Label("Frequency (MHz)", className="field-label"),
                                                            dcc.Input(
                                                                id="freq-input",
                                                                type="number",
                                                                value=defaults["freq_mhz"],
                                                                debounce=True,
                                                                className="number-input",
                                                            ),
                                                        ],
                                                    ),
                                                ],
                                            ),
                                            html.Div(
                                                className="two-col",
                                                children=[
                                                    html.Div(
                                                        className="field-group",
                                                        children=[
                                                            html.Label("Line Length", className="field-label"),
                                                            dcc.Input(
                                                                id="line-length-input",
                                                                type="number",
                                                                value=defaults["line_length"],
                                                                debounce=True,
                                                                className="number-input",
                                                            ),
                                                        ],
                                                    ),
                                                    html.Div(
                                                        className="field-group",
                                                        children=[
                                                            html.Label("Length Unit", className="field-label"),
                                                            dcc.Dropdown(
                                                                id="line-unit-dropdown",
                                                                options=[
                                                                    {"label": "Wavelengths", "value": "wavelengths"},
                                                                    {"label": "Meters", "value": "meters"},
                                                                ],
                                                                value=defaults["line_unit"],
                                                                clearable=False,
                                                            ),
                                                        ],
                                                    ),
                                                ],
                                            ),
                                            html.Div(
                                                className="field-group",
                                                children=[
                                                    html.Label("Velocity Factor (0 to 1)", className="field-label"),
                                                    dcc.Input(
                                                        id="velocity-factor-input",
                                                        type="number",
                                                        value=defaults["velocity_factor"],
                                                        debounce=True,
                                                        className="number-input",
                                                    ),
                                                ],
                                            ),
                                            html.Div(
                                                className="field-group",
                                                children=[
                                                    html.Label("Display Mode", className="field-label"),
                                                    dcc.RadioItems(
                                                        id="mode-toggle",
                                                        options=[
                                                            {"label": "Impedance", "value": "impedance"},
                                                            {"label": "Admittance", "value": "admittance"},
                                                        ],
                                                        value="impedance",
                                                        inline=True,
                                                        className="compact-radio",
                                                    ),
                                                ],
                                            ),
                                            html.Div(
                                                className="button-row",
                                                children=[
                                                    html.Button("Export Result", id="export-result-btn", className="btn btn-secondary"),
                                                    html.Button("Export Chart Image", id="export-chart-btn", className="btn btn-primary"),
                                                ],
                                            ),
                                            html.Div(id="control-message", className="control-message"),
                                        ],
                                    ),
                                ],
                            ),
                            html.Section(
                                className="panel panel-center",
                                children=[
                                    html.Div(
                                        className="card card-chart",
                                        children=[
                                            html.Div(
                                                className="card-title-row",
                                                children=[
                                                    html.H3("Interactive Smith Chart", className="card-title"),
                                                    html.Span("Click any point to inspect normalized z, y, and Gamma", className="hint-chip"),
                                                ],
                                            ),
                                            dcc.Graph(
                                                id="smith-chart",
                                                animate=True,
                                                config={
                                                    "displaylogo": False,
                                                    "modeBarButtonsToRemove": ["select2d", "lasso2d"],
                                                    "toImageButtonOptions": {
                                                        "filename": "interactive_smith_chart",
                                                        "format": "png",
                                                    },
                                                },
                                                className="smith-graph",
                                            ),
                                        ],
                                    ),
                                    html.Div(
                                        className="card learning-card",
                                        children=[
                                            dcc.Tabs(
                                                id="learning-tabs",
                                                value="assistant",
                                                children=[
                                                    dcc.Tab(
                                                        label="Matching Assistant",
                                                        value="assistant",
                                                        children=[
                                                            html.Div(id="assistant-steps", className="assistant-steps")
                                                        ],
                                                    ),
                                                    dcc.Tab(
                                                        label="Theory Panel",
                                                        value="theory",
                                                        children=[
                                                            html.Div(
                                                                className="theory-panel",
                                                                children=[
                                                                    html.P(
                                                                        "Core formulas used by the simulator:",
                                                                        className="theory-intro",
                                                                    ),
                                                                    html.Div(
                                                                        className="formula-grid",
                                                                        children=[
                                                                            html.Div("z = ZL / Z0", className="formula-card"),
                                                                            html.Div("Gamma = (z - 1) / (z + 1)", className="formula-card"),
                                                                            html.Div("VSWR = (1 + |Gamma|) / (1 - |Gamma|)", className="formula-card"),
                                                                            html.Div("Return Loss = -20 log10(|Gamma|)", className="formula-card"),
                                                                        ],
                                                                    ),
                                                                    html.Details(
                                                                        children=[
                                                                            html.Summary("How to read movement on the chart"),
                                                                            html.P(
                                                                                "Rotating around the center keeps |Gamma| constant and represents moving along a lossless line. "
                                                                                "Moving toward the center lowers mismatch and improves return loss.",
                                                                            ),
                                                                        ]
                                                                    ),
                                                                ],
                                                            )
                                                        ],
                                                    ),
                                                    dcc.Tab(
                                                        label="Quiz Mode",
                                                        value="quiz",
                                                        children=[
                                                            html.Div(
                                                                className="quiz-panel",
                                                                children=[
                                                                    html.P(id="quiz-question", className="quiz-question"),
                                                                    dcc.RadioItems(id="quiz-options", className="quiz-options"),
                                                                    html.Div(
                                                                        className="button-row",
                                                                        children=[
                                                                            html.Button(
                                                                                "Generate Quiz",
                                                                                id="generate-quiz-btn",
                                                                                className="btn btn-secondary",
                                                                            ),
                                                                            html.Button(
                                                                                "Check Answer",
                                                                                id="check-quiz-btn",
                                                                                className="btn btn-primary",
                                                                            ),
                                                                        ],
                                                                    ),
                                                                    html.Div(id="quiz-feedback", className="quiz-feedback"),
                                                                ],
                                                            )
                                                        ],
                                                    ),
                                                ],
                                            )
                                        ],
                                    ),
                                ],
                            ),
                            html.Section(
                                className="panel panel-right",
                                children=[
                                    html.Div(
                                        className="card",
                                        children=[
                                            html.H3("Calculated Values", className="card-title"),
                                            html.Div(id="calc-values", className="metric-list"),
                                        ],
                                    ),
                                    html.Div(
                                        className="card",
                                        children=[
                                            html.H3("Matching Recommendations", className="card-title"),
                                            html.Div(id="recommendations-panel", className="recommendations-panel"),
                                        ],
                                    ),
                                    html.Div(
                                        className="card",
                                        children=[
                                            html.H3("Comparison Panel", className="card-title"),
                                            html.Div(id="comparison-panel", className="comparison-panel"),
                                        ],
                                    ),
                                    html.Div(
                                        className="card",
                                        children=[
                                            html.H3("Point Inspector", className="card-title"),
                                            html.Div(id="click-inspector", className="click-inspector"),
                                        ],
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
            dcc.Download(id="download-result"),
            dcc.Download(id="download-chart"),
        ],
    )
