"""Rule-based matching recommendations and educational assistant steps."""

from __future__ import annotations

import math
from typing import List

from .math_engine import format_complex


def suggest_matching_networks(
    load_impedance: complex,
    z0_ohm: float,
    frequency_mhz: float,
    y_normalized: complex,
    gamma_magnitude: float,
) -> List[str]:
    suggestions: List[str] = []
    freq_hz = frequency_mhz * 1e6

    if load_impedance.imag > 0.25:
        capacitor_f = 1.0 / (2.0 * math.pi * max(freq_hz, 1.0) * load_impedance.imag)
        suggestions.append(
            f"Series capacitor candidate: approximately {capacitor_f * 1e12:.2f} pF to cancel +jX."
        )
    elif load_impedance.imag < -0.25:
        inductor_h = abs(load_impedance.imag) / (2.0 * math.pi * max(freq_hz, 1.0))
        suggestions.append(
            f"Series inductor candidate: approximately {inductor_h * 1e9:.2f} nH to cancel -jX."
        )
    else:
        suggestions.append("Series reactance is already close to zero; focus on resistive transformation.")

    if math.isfinite(y_normalized.imag) and abs(y_normalized.imag) > 0.03:
        susceptance_siemens = y_normalized.imag / z0_ohm
        if y_normalized.imag > 0:
            inductor_h = 1.0 / (2.0 * math.pi * max(freq_hz, 1.0) * abs(susceptance_siemens))
            suggestions.append(
                f"Shunt inductor candidate: approximately {inductor_h * 1e9:.2f} nH to neutralize +jB."
            )
        else:
            capacitor_f = abs(susceptance_siemens) / (2.0 * math.pi * max(freq_hz, 1.0))
            suggestions.append(
                f"Shunt capacitor candidate: approximately {capacitor_f * 1e12:.2f} pF to neutralize -jB."
            )

    resistance_ratio = load_impedance.real / max(z0_ohm, 1e-9)
    if resistance_ratio < 0.5 or resistance_ratio > 2.0:
        suggestions.append(
            "L-section network is recommended because resistance is far from Z0."
        )

    if gamma_magnitude > 0.2:
        suggestions.append(
            "Single-stub matching is a strong candidate; tune stub length and position on the constant-SWR circle."
        )
    else:
        suggestions.append("Load is already fairly close to match; fine trimming may be enough.")

    suggestions.append(
        "These are starting points for design exploration, not guaranteed final hardware values."
    )
    return suggestions


def build_assistant_steps(
    load_impedance: complex,
    z0_ohm: float,
    z_load_normalized: complex,
    gamma_load: complex,
    gamma_input: complex,
    z_input_normalized: complex,
    line_length_lambda: float,
    line_unit: str,
) -> List[str]:
    unit_label = "lambda" if line_unit == "wavelengths" else "m"

    steps = [
        f"Normalize the load: z = ZL / Z0 = {format_complex(z_load_normalized, 3)}.",
        f"Plot Gamma(load) = {format_complex(gamma_load, 4)} on the Smith Chart.",
        (
            "Move along the transmission line by "
            f"{line_length_lambda:.4f} lambda equivalent ({line_unit}: {unit_label})."
        ),
        f"New input point gives z_in = {format_complex(z_input_normalized, 3)} (normalized).",
        (
            "Cancel the reactive part first (series or shunt), then transform resistance toward 1 + j0 "
            "using an L-section or stub strategy."
        ),
        f"Matched target is always Z0 = {z0_ohm:.2f} ohm where Gamma approaches 0.",
    ]

    if abs(load_impedance.imag) > 0.0:
        direction = "downward (capacitive compensation)" if load_impedance.imag > 0 else "upward (inductive compensation)"
        steps.append(f"On the chart, start by moving {direction} to reach the real axis.")

    return steps
