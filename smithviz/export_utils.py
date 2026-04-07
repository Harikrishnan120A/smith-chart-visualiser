"""Export helpers for JSON reports and chart image output."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict

import plotly.io as pio


def build_export_payload(calc_payload: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "project": "Interactive Smith Chart Visualizer (Advanced + Unique)",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "result": calc_payload,
    }


def serialize_export_payload(calc_payload: Dict[str, Any]) -> str:
    export_object = build_export_payload(calc_payload)
    return json.dumps(export_object, indent=2, ensure_ascii=True)


def figure_to_png_bytes(figure: Dict[str, Any] | Any) -> bytes:
    """Export figure as PNG. Requires kaleido dependency."""
    return pio.to_image(figure, format="png", width=1400, height=1100, scale=2)
