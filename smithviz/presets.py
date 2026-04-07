"""Preset cases for quick demonstrations."""

from __future__ import annotations

from typing import Dict

PRESET_CASES: Dict[str, Dict[str, float | str]] = {
    "25 + j40 ohm": {
        "r": 25.0,
        "x": 40.0,
        "z0": 50.0,
        "freq_mhz": 1000.0,
        "line_length": 0.08,
        "line_unit": "wavelengths",
        "velocity_factor": 1.0,
    },
    "100 - j30 ohm": {
        "r": 100.0,
        "x": -30.0,
        "z0": 50.0,
        "freq_mhz": 1800.0,
        "line_length": 0.12,
        "line_unit": "wavelengths",
        "velocity_factor": 0.95,
    },
    "75 + j0 ohm": {
        "r": 75.0,
        "x": 0.0,
        "z0": 50.0,
        "freq_mhz": 900.0,
        "line_length": 0.05,
        "line_unit": "wavelengths",
        "velocity_factor": 1.0,
    },
    "30 - j60 ohm": {
        "r": 30.0,
        "x": -60.0,
        "z0": 50.0,
        "freq_mhz": 2400.0,
        "line_length": 0.16,
        "line_unit": "wavelengths",
        "velocity_factor": 0.8,
    },
}

DEFAULT_CASE = "25 + j40 ohm"


def get_case(name: str) -> Dict[str, float | str]:
    """Return a copy of a preset case for safe mutation."""
    selected = PRESET_CASES.get(name, PRESET_CASES[DEFAULT_CASE])
    return dict(selected)
