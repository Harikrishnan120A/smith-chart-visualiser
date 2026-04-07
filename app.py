"""Interactive Smith Chart Visualizer (Advanced + Unique)."""

from __future__ import annotations

import math
from typing import Any, Dict

from dash import Dash, Input, Output, State, ctx, dcc, html, no_update

from smithviz.chart_engine import build_smith_chart_figure
from smithviz.export_utils import figure_to_png_bytes, serialize_export_payload
from smithviz.math_engine import (
    build_rotation_path,
    build_simple_matching_path,
    finite_or_string,
    format_complex,
    gamma_metrics,
    gamma_to_impedance,
    impedance_to_admittance,
    impedance_to_gamma,
    normalize_impedance,
    rotate_reflection_coefficient,
    sanitize_inputs,
)
from smithviz.presets import DEFAULT_CASE, get_case
from smithviz.quiz_mode import generate_quiz_question
from smithviz.suggestion_engine import build_assistant_steps, suggest_matching_networks
from smithviz.ui_layout import build_layout

app = Dash(__name__, title="Interactive Smith Chart Visualizer")
server = app.server
app.layout = build_layout()


def _to_float(value: Any, fallback: float) -> float:
    try:
        if value is None:
            return fallback
        return float(value)
    except (TypeError, ValueError):
        return fallback


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def _safe_number(value: float) -> float | None:
    if math.isfinite(value):
        return float(value)
    return None


def _metric_row(label: str, value: str, formula: str | None = None) -> html.Div:
    title_children = [html.Span(label, className="metric-label")]
    if formula:
        title_children.append(html.Span(" i ", className="formula-hint", title=formula))

    return html.Div(
        className="metric-row",
        children=[
            html.Div(title_children, className="metric-head"),
            html.Div(value, className="metric-value"),
        ],
    )


@app.callback(
    Output("r-input", "value"),
    Output("x-input", "value"),
    Output("r-slider", "value"),
    Output("x-slider", "value"),
    Output("z0-input", "value"),
    Output("freq-input", "value"),
    Output("line-length-input", "value"),
    Output("velocity-factor-input", "value"),
    Output("line-unit-dropdown", "value"),
    Output("control-message", "children"),
    Input("r-input", "value"),
    Input("x-input", "value"),
    Input("r-slider", "value"),
    Input("x-slider", "value"),
    Input("load-example-btn", "n_clicks"),
    Input("reset-btn", "n_clicks"),
    Input("preset-dropdown", "value"),
    State("z0-input", "value"),
    State("freq-input", "value"),
    State("line-length-input", "value"),
    State("velocity-factor-input", "value"),
    State("line-unit-dropdown", "value"),
)
def sync_controls(
    r_input: Any,
    x_input: Any,
    r_slider: Any,
    x_slider: Any,
    _load_clicks: Any,
    _reset_clicks: Any,
    preset_name: str,
    z0_state: Any,
    freq_state: Any,
    line_state: Any,
    velocity_state: Any,
    line_unit_state: str,
) -> tuple[Any, ...]:
    trigger = ctx.triggered_id
    defaults = get_case(DEFAULT_CASE)

    if trigger == "reset-btn":
        values = get_case(DEFAULT_CASE)
        message = "Reset complete. Default case restored."
        resistance = float(values["r"])
        reactance = float(values["x"])
        z0_value = float(values["z0"])
        freq_value = float(values["freq_mhz"])
        line_value = float(values["line_length"])
        velocity_value = float(values["velocity_factor"])
        line_unit = str(values["line_unit"])
    elif trigger in {"load-example-btn", "preset-dropdown"}:
        values = get_case(preset_name)
        message = f"Loaded preset: {preset_name}."
        resistance = float(values["r"])
        reactance = float(values["x"])
        z0_value = float(values["z0"])
        freq_value = float(values["freq_mhz"])
        line_value = float(values["line_length"])
        velocity_value = float(values["velocity_factor"])
        line_unit = str(values["line_unit"])
    else:
        if trigger == "r-slider":
            resistance = _to_float(r_slider, float(defaults["r"]))
        else:
            resistance = _to_float(r_input, float(defaults["r"]))

        if trigger == "x-slider":
            reactance = _to_float(x_slider, float(defaults["x"]))
        else:
            reactance = _to_float(x_input, float(defaults["x"]))

        z0_value = _to_float(z0_state, float(defaults["z0"]))
        freq_value = _to_float(freq_state, float(defaults["freq_mhz"]))
        line_value = _to_float(line_state, float(defaults["line_length"]))
        velocity_value = _to_float(velocity_state, float(defaults["velocity_factor"]))
        line_unit = line_unit_state or str(defaults["line_unit"])
        message = "Manual control active."

    return (
        resistance,
        reactance,
        _clamp(resistance, 0.0, 200.0),
        _clamp(reactance, -200.0, 200.0),
        z0_value,
        freq_value,
        line_value,
        velocity_value,
        line_unit,
        message,
    )


@app.callback(
    Output("app-shell", "className"),
    Output("smith-chart", "figure"),
    Output("calc-values", "children"),
    Output("recommendations-panel", "children"),
    Output("comparison-panel", "children"),
    Output("assistant-steps", "children"),
    Output("click-inspector", "children"),
    Output("status-pill", "children"),
    Output("status-pill", "className"),
    Output("calc-store", "data"),
    Input("r-input", "value"),
    Input("x-input", "value"),
    Input("z0-input", "value"),
    Input("freq-input", "value"),
    Input("line-length-input", "value"),
    Input("velocity-factor-input", "value"),
    Input("line-unit-dropdown", "value"),
    Input("mode-toggle", "value"),
    Input("theme-toggle", "value"),
    Input("smith-chart", "clickData"),
)
def update_dashboard(
    resistance_ohm: Any,
    reactance_ohm: Any,
    z0_ohm: Any,
    frequency_mhz: Any,
    line_length: Any,
    velocity_factor: Any,
    line_unit: str,
    mode: str,
    theme: str,
    click_data: Dict[str, Any] | None,
) -> tuple[Any, ...]:
    (r_value, x_value, z0_value, freq_value, line_value, velocity_value), warnings = sanitize_inputs(
        resistance_ohm,
        reactance_ohm,
        z0_ohm,
        frequency_mhz,
        line_length,
        velocity_factor,
    )

    mode_value = mode if mode in {"impedance", "admittance"} else "impedance"
    theme_value = theme if theme in {"light", "dark"} else "light"

    load_impedance = complex(r_value, x_value)
    z_load_norm = normalize_impedance(load_impedance, z0_value)
    gamma_load = impedance_to_gamma(z_load_norm)

    gamma_input, phase_shift_deg, line_length_lambda = rotate_reflection_coefficient(
        gamma_load,
        line_value,
        freq_value,
        line_unit,
        velocity_value,
    )

    z_input_norm = gamma_to_impedance(gamma_input)
    y_input_norm = impedance_to_admittance(z_input_norm)
    metrics = gamma_metrics(gamma_input)

    rotation_path = build_rotation_path(gamma_load, phase_shift_deg)
    matching_segments = build_simple_matching_path(z_input_norm)

    click_gamma_impedance = None
    if click_data and click_data.get("points"):
        point = click_data["points"][0]
        x_coord = point.get("x")
        y_coord = point.get("y")
        if isinstance(x_coord, (int, float)) and isinstance(y_coord, (int, float)):
            clicked_gamma = complex(float(x_coord), float(y_coord))
            click_gamma_impedance = -clicked_gamma if mode_value == "admittance" else clicked_gamma
            if abs(click_gamma_impedance) > 1.1:
                click_gamma_impedance = None

    figure = build_smith_chart_figure(
        gamma_load=gamma_load,
        gamma_input=gamma_input,
        rotation_path=rotation_path,
        matching_segments=matching_segments,
        mode=mode_value,
        theme=theme_value,
        click_gamma=click_gamma_impedance,
    )

    suggestions = suggest_matching_networks(
        load_impedance=load_impedance,
        z0_ohm=z0_value,
        frequency_mhz=freq_value,
        y_normalized=y_input_norm,
        gamma_magnitude=float(metrics["magnitude"]),
    )

    assistant_steps = build_assistant_steps(
        load_impedance=load_impedance,
        z0_ohm=z0_value,
        z_load_normalized=z_load_norm,
        gamma_load=gamma_load,
        gamma_input=gamma_input,
        z_input_normalized=z_input_norm,
        line_length_lambda=line_length_lambda,
        line_unit=line_unit,
    )

    calc_rows = [
        _metric_row("Load impedance ZL", f"{format_complex(load_impedance, 3)} ohm"),
        _metric_row("Normalized load zL", format_complex(z_load_norm, 4), "z = ZL / Z0"),
        _metric_row("Input normalized z_in", format_complex(z_input_norm, 4)),
        _metric_row("Admittance y_in", format_complex(y_input_norm, 4)),
        _metric_row("Gamma (cartesian)", str(metrics["cartesian"]), "Gamma = (z - 1) / (z + 1)"),
        _metric_row("Gamma (polar)", str(metrics["polar"])),
        _metric_row("|Gamma|", finite_or_string(float(metrics["magnitude"]), 4)),
        _metric_row("Angle(Gamma)", f"{finite_or_string(float(metrics['angle_deg']), 2)} deg"),
        _metric_row("VSWR", finite_or_string(float(metrics["vswr"]), 3), "VSWR = (1 + |Gamma|) / (1 - |Gamma|)"),
        _metric_row(
            "Return loss",
            f"{finite_or_string(float(metrics['return_loss_db']), 2)} dB",
            "Return Loss = -20 log10(|Gamma|)",
        ),
        _metric_row("Line rotation", f"{phase_shift_deg:.2f} deg"),
    ]

    if warnings:
        calc_rows.insert(
            0,
            html.Div(
                className="warning-block",
                children="Input validation: " + " ".join(warnings),
            ),
        )

    recommendations_block = html.Ul([html.Li(item) for item in suggestions], className="recommendation-list")

    comparison_block = html.Table(
        className="comparison-table",
        children=[
            html.Tbody(
                [
                    html.Tr([html.Th("Original load"), html.Td(f"{format_complex(load_impedance, 3)} ohm")]),
                    html.Tr([html.Th("Normalized load"), html.Td(format_complex(z_load_norm, 4))]),
                    html.Tr([html.Th("After line"), html.Td(format_complex(z_input_norm, 4))]),
                    html.Tr([html.Th("Ideal matched"), html.Td("1.0000 + j0.0000 (normalized)")]),
                    html.Tr([html.Th("Target in ohm"), html.Td(f"{z0_value:.3f} + j0.000 ohm")]),
                ]
            )
        ],
    )

    assistant_block = html.Ol([html.Li(step) for step in assistant_steps], className="assistant-list")

    if click_gamma_impedance is not None:
        clicked_z = gamma_to_impedance(click_gamma_impedance)
        clicked_y = impedance_to_admittance(clicked_z)
        clicked_metrics = gamma_metrics(click_gamma_impedance)
        click_block = html.Div(
            children=[
                _metric_row("Clicked Gamma", format_complex(click_gamma_impedance, 4)),
                _metric_row("Clicked z", format_complex(clicked_z, 4)),
                _metric_row("Clicked y", format_complex(clicked_y, 4)),
                _metric_row("Clicked VSWR", finite_or_string(float(clicked_metrics["vswr"]), 3)),
            ]
        )
    else:
        click_block = html.Div(
            "Click inside the Smith Chart to inspect any point and its derived impedance/admittance.",
            className="empty-state",
        )

    status_text = "Simulation healthy" if not warnings else "Input adjusted"
    status_class = "status-pill ok" if not warnings else "status-pill warn"

    vswr_numeric = float(metrics["vswr"]) if math.isfinite(float(metrics["vswr"])) else 1e9
    return_loss_numeric = (
        float(metrics["return_loss_db"]) if math.isfinite(float(metrics["return_loss_db"])) else 120.0
    )

    calc_payload = {
        "r_ohm": r_value,
        "x_ohm": x_value,
        "z0_ohm": z0_value,
        "frequency_mhz": freq_value,
        "line_length": line_value,
        "line_unit": line_unit,
        "velocity_factor": velocity_value,
        "line_length_lambda": line_length_lambda,
        "mode": mode_value,
        "z_load_norm": {
            "real": _safe_number(z_load_norm.real),
            "imag": _safe_number(z_load_norm.imag),
            "display": format_complex(z_load_norm, 6),
        },
        "z_input_norm": {
            "real": _safe_number(z_input_norm.real),
            "imag": _safe_number(z_input_norm.imag),
            "display": format_complex(z_input_norm, 6),
        },
        "y_input_norm": {
            "real": _safe_number(y_input_norm.real),
            "imag": _safe_number(y_input_norm.imag),
            "display": format_complex(y_input_norm, 6),
        },
        "gamma": {
            "real": _safe_number(gamma_input.real),
            "imag": _safe_number(gamma_input.imag),
            "magnitude": _safe_number(float(metrics["magnitude"])),
            "angle_deg": _safe_number(float(metrics["angle_deg"])),
            "cartesian": str(metrics["cartesian"]),
            "polar": str(metrics["polar"]),
        },
        "vswr": vswr_numeric,
        "return_loss_db": return_loss_numeric,
        "phase_shift_deg": phase_shift_deg,
        "suggestions": suggestions,
        "warnings": warnings,
    }

    theme_class = "theme-dark" if theme_value == "dark" else "theme-light"

    return (
        theme_class,
        figure,
        calc_rows,
        recommendations_block,
        comparison_block,
        assistant_block,
        click_block,
        status_text,
        status_class,
        calc_payload,
    )


@app.callback(
    Output("quiz-question", "children"),
    Output("quiz-options", "options"),
    Output("quiz-options", "value"),
    Output("quiz-answer-store", "data"),
    Output("quiz-feedback", "children"),
    Output("quiz-feedback", "className"),
    Input("generate-quiz-btn", "n_clicks"),
    Input("check-quiz-btn", "n_clicks"),
    Input("calc-store", "data"),
    State("quiz-options", "value"),
    State("quiz-answer-store", "data"),
)
def update_quiz(
    _generate_clicks: Any,
    _check_clicks: Any,
    calc_payload: Dict[str, Any] | None,
    selected_option: str | None,
    stored_answer: Dict[str, str] | None,
) -> tuple[Any, ...]:
    trigger = ctx.triggered_id

    if trigger == "check-quiz-btn":
        if not stored_answer:
            return no_update, no_update, no_update, no_update, "Generate a quiz first.", "quiz-feedback warn"
        if not selected_option:
            return no_update, no_update, no_update, no_update, "Choose an option before checking.", "quiz-feedback warn"

        is_correct = selected_option == stored_answer.get("answer")
        if is_correct:
            feedback = "Correct. " + stored_answer.get("explanation", "")
            css_class = "quiz-feedback success"
        else:
            feedback = "Not correct. " + stored_answer.get("explanation", "")
            css_class = "quiz-feedback warn"

        return no_update, no_update, no_update, no_update, feedback, css_class

    question_data = generate_quiz_question(calc_payload)
    options = [{"label": option, "value": option} for option in question_data["options"]]
    answer_payload = {
        "answer": str(question_data["answer"]),
        "explanation": str(question_data["explanation"]),
    }

    return (
        str(question_data["question"]),
        options,
        None,
        answer_payload,
        "New quiz ready.",
        "quiz-feedback info",
    )


@app.callback(
    Output("download-result", "data"),
    Input("export-result-btn", "n_clicks"),
    State("calc-store", "data"),
    prevent_initial_call=True,
)
def export_result(_clicks: Any, calc_payload: Dict[str, Any] | None):
    if not calc_payload:
        return no_update

    serialized = serialize_export_payload(calc_payload)
    return dcc.send_string(serialized, "smith_chart_result.json")


@app.callback(
    Output("download-chart", "data"),
    Input("export-chart-btn", "n_clicks"),
    State("smith-chart", "figure"),
    prevent_initial_call=True,
)
def export_chart(_clicks: Any, figure: Dict[str, Any] | None):
    if not figure:
        return no_update

    try:
        image_bytes = figure_to_png_bytes(figure)
        return dcc.send_bytes(image_bytes, "smith_chart.png")
    except Exception as export_error:  # pragma: no cover - runtime dependency check
        return dcc.send_string(
            "Chart export failed. Ensure kaleido is installed. Details: " + str(export_error),
            "smith_chart_export_error.txt",
        )


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)
