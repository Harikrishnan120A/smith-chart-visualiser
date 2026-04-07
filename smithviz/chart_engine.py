"""Plotly Smith Chart rendering logic."""

from __future__ import annotations

import math
from typing import Iterable, List

import plotly.graph_objects as go

RESISTANCE_GRID = [0.0, 0.2, 0.5, 1.0, 2.0, 5.0]
REACTANCE_GRID = [0.2, 0.5, 1.0, 2.0, 5.0]

PALETTES = {
    "light": {
        "bg": "#f4f8fb",
        "panel": "#ffffff",
        "grid": "#90a4ae",
        "grid_soft": "#b0bec5",
        "text": "#1f2933",
        "accent": "#00796b",
        "accent_alt": "#f57f17",
        "match": "#1e88e5",
        "path": "#6a1b9a",
        "click": "#d81b60",
    },
    "dark": {
        "bg": "#0f1720",
        "panel": "#16212d",
        "grid": "#6f8796",
        "grid_soft": "#51687a",
        "text": "#e6edf3",
        "accent": "#1dd3b0",
        "accent_alt": "#ffb703",
        "match": "#64b5f6",
        "path": "#f28482",
        "click": "#ffd166",
    },
}


def _sample_circle(center: complex, radius: float, samples: int = 720) -> List[complex]:
    points: List[complex] = []
    for idx in range(samples + 1):
        theta = 2.0 * math.pi * idx / samples
        points.append(center + radius * complex(math.cos(theta), math.sin(theta)))
    return points


def _clip_to_unit_circle(points: Iterable[complex], tolerance: float = 1.0008) -> List[complex]:
    clipped: List[complex] = []
    previous_inside = False

    for point in points:
        inside = abs(point) <= tolerance
        if inside:
            clipped.append(point)
        else:
            if previous_inside:
                clipped.append(complex(float("nan"), float("nan")))
            else:
                clipped.append(complex(float("nan"), float("nan")))
        previous_inside = inside

    return clipped


def _complex_to_xy(points: Iterable[complex]) -> tuple[list[float], list[float]]:
    x_values: list[float] = []
    y_values: list[float] = []
    for point in points:
        x_values.append(point.real)
        y_values.append(point.imag)
    return x_values, y_values


def _mode_transform(gamma_value: complex, mode: str) -> complex:
    return -gamma_value if mode == "admittance" else gamma_value


def _draw_grid(fig: go.Figure, palette: dict[str, str]) -> None:
    boundary = _sample_circle(0j, 1.0, samples=720)
    bx, by = _complex_to_xy(boundary)
    fig.add_trace(
        go.Scatter(
            x=bx,
            y=by,
            mode="lines",
            line={"color": palette["grid"], "width": 2.2},
            name="|Gamma| = 1",
            showlegend=False,
            hoverinfo="skip",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[-1.0, 1.0],
            y=[0.0, 0.0],
            mode="lines",
            line={"color": palette["grid_soft"], "width": 1.0, "dash": "dot"},
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[0.0, 0.0],
            y=[-1.0, 1.0],
            mode="lines",
            line={"color": palette["grid_soft"], "width": 1.0, "dash": "dot"},
            showlegend=False,
            hoverinfo="skip",
        )
    )

    for resistance in RESISTANCE_GRID:
        center = complex(resistance / (resistance + 1.0), 0.0)
        radius = 1.0 / (resistance + 1.0)
        points = _clip_to_unit_circle(_sample_circle(center, radius, samples=720))
        px, py = _complex_to_xy(points)
        fig.add_trace(
            go.Scatter(
                x=px,
                y=py,
                mode="lines",
                line={"color": palette["grid_soft"], "width": 1.0},
                showlegend=False,
                hoverinfo="skip",
            )
        )

        label_gamma = (complex(resistance, 0.0) - 1.0) / (complex(resistance, 0.0) + 1.0)
        fig.add_trace(
            go.Scatter(
                x=[label_gamma.real],
                y=[0.03],
                mode="text",
                text=[f"r={resistance:g}"],
                textfont={"color": palette["text"], "size": 10},
                showlegend=False,
                hoverinfo="skip",
            )
        )

    for reactance in REACTANCE_GRID:
        for sign in (1.0, -1.0):
            x_value = sign * reactance
            center = complex(1.0, 1.0 / x_value)
            radius = 1.0 / abs(x_value)
            points = _clip_to_unit_circle(_sample_circle(center, radius, samples=900))
            px, py = _complex_to_xy(points)
            fig.add_trace(
                go.Scatter(
                    x=px,
                    y=py,
                    mode="lines",
                    line={"color": palette["grid_soft"], "width": 1.0},
                    showlegend=False,
                    hoverinfo="skip",
                )
            )

            label_point = (complex(1.0, x_value) - 1.0) / (complex(1.0, x_value) + 1.0)
            label = f"{'+' if x_value > 0 else '-'}j{reactance:g}"
            fig.add_trace(
                go.Scatter(
                    x=[label_point.real],
                    y=[label_point.imag],
                    mode="text",
                    text=[label],
                    textfont={"color": palette["text"], "size": 10},
                    showlegend=False,
                    hoverinfo="skip",
                )
            )


def build_smith_chart_figure(
    gamma_load: complex,
    gamma_input: complex,
    rotation_path: List[complex],
    matching_segments: List[List[complex]],
    mode: str,
    theme: str,
    click_gamma: complex | None,
) -> go.Figure:
    palette = PALETTES.get(theme, PALETTES["light"])
    fig = go.Figure()

    _draw_grid(fig, palette)

    transformed_rotation = [_mode_transform(point, mode) for point in rotation_path]
    if transformed_rotation:
        rx, ry = _complex_to_xy(transformed_rotation)
        fig.add_trace(
            go.Scatter(
                x=rx,
                y=ry,
                mode="lines",
                line={"color": palette["path"], "width": 2.0, "dash": "dot"},
                name="Line rotation",
                hovertemplate="Rotation path<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>",
            )
        )

    for index, segment in enumerate(matching_segments):
        transformed_segment = [_mode_transform(point, mode) for point in segment]
        sx, sy = _complex_to_xy(transformed_segment)
        fig.add_trace(
            go.Scatter(
                x=sx,
                y=sy,
                mode="lines",
                line={"color": palette["match"], "width": 2.3, "dash": "dash"},
                name=f"Match step {index + 1}",
                showlegend=index == 0,
                hovertemplate="Matching path<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>",
            )
        )

    transformed_load = _mode_transform(gamma_load, mode)
    transformed_input = _mode_transform(gamma_input, mode)

    fig.add_trace(
        go.Scatter(
            x=[transformed_load.real],
            y=[transformed_load.imag],
            mode="markers+text",
            marker={"size": 12, "color": palette["accent"], "line": {"color": palette["panel"], "width": 1.5}},
            text=["Load"],
            textposition="top center",
            name="Load point",
            hovertemplate="Load point<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[transformed_input.real],
            y=[transformed_input.imag],
            mode="markers+text",
            marker={"size": 12, "color": palette["accent_alt"], "line": {"color": palette["panel"], "width": 1.5}},
            text=["After line"],
            textposition="bottom center",
            name="Input point",
            hovertemplate="Input point<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>",
        )
    )

    counterpart = -gamma_input
    transformed_counterpart = _mode_transform(counterpart, mode)
    counterpart_label = "Impedance point" if mode == "admittance" else "Admittance point"
    fig.add_trace(
        go.Scatter(
            x=[transformed_counterpart.real],
            y=[transformed_counterpart.imag],
            mode="markers+text",
            marker={"size": 10, "symbol": "diamond", "color": palette["match"]},
            text=[counterpart_label],
            textposition="middle right",
            name=counterpart_label,
            hovertemplate=counterpart_label + "<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>",
        )
    )

    if click_gamma is not None:
        transformed_click = _mode_transform(click_gamma, mode)
        fig.add_trace(
            go.Scatter(
                x=[transformed_click.real],
                y=[transformed_click.imag],
                mode="markers+text",
                marker={"size": 13, "symbol": "x", "color": palette["click"]},
                text=["Inspect"],
                textposition="middle left",
                name="Clicked point",
                hovertemplate="Clicked point<br>Re=%{x:.4f}<br>Im=%{y:.4f}<extra></extra>",
            )
        )

    mode_label = "Admittance view" if mode == "admittance" else "Impedance view"

    fig.update_layout(
        paper_bgcolor=palette["bg"],
        plot_bgcolor=palette["panel"],
        font={"family": "IBM Plex Sans, Segoe UI, sans-serif", "color": palette["text"]},
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
        transition={"duration": 350, "easing": "cubic-in-out"},
        legend={"orientation": "h", "y": -0.07},
        annotations=[
            {
                "x": -0.98,
                "y": 0.97,
                "xref": "x",
                "yref": "y",
                "text": mode_label,
                "showarrow": False,
                "font": {"size": 11, "color": palette["text"]},
                "bgcolor": palette["panel"],
                "bordercolor": palette["grid_soft"],
                "borderwidth": 1,
                "borderpad": 4,
            }
        ],
    )

    fig.update_xaxes(
        range=[-1.05, 1.05],
        showgrid=False,
        zeroline=False,
        showticklabels=False,
        scaleanchor="y",
        scaleratio=1,
    )
    fig.update_yaxes(
        range=[-1.05, 1.05],
        showgrid=False,
        zeroline=False,
        showticklabels=False,
    )

    return fig
