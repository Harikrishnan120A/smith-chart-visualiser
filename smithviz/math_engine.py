"""Math utilities for Smith Chart calculations."""

from __future__ import annotations

import cmath
import math
from typing import Dict, List, Tuple

SPEED_OF_LIGHT = 299_792_458.0
EPSILON = 1e-12


def _safe_float(value: float | int | str | None, fallback: float) -> float:
    try:
        if value is None:
            return fallback
        return float(value)
    except (TypeError, ValueError):
        return fallback


def sanitize_inputs(
    resistance_ohm: float | int | str | None,
    reactance_ohm: float | int | str | None,
    z0_ohm: float | int | str | None,
    frequency_mhz: float | int | str | None,
    line_length: float | int | str | None,
    velocity_factor: float | int | str | None,
) -> Tuple[Tuple[float, float, float, float, float, float], List[str]]:
    """Validate and coerce user inputs into engineering-safe ranges."""
    warnings: List[str] = []

    r_value = _safe_float(resistance_ohm, 50.0)
    if r_value < 0.0:
        warnings.append("Resistance cannot be negative; clipped to 0 ohm.")
        r_value = 0.0

    x_value = _safe_float(reactance_ohm, 0.0)

    z0_value = _safe_float(z0_ohm, 50.0)
    if z0_value <= 0.0:
        warnings.append("Characteristic impedance Z0 must be positive; reset to 50 ohm.")
        z0_value = 50.0

    freq_value = _safe_float(frequency_mhz, 1000.0)
    if freq_value <= 0.0:
        warnings.append("Frequency must be positive; reset to 1000 MHz.")
        freq_value = 1000.0

    length_value = _safe_float(line_length, 0.0)
    if length_value < 0.0:
        warnings.append("Line length cannot be negative; clipped to 0.")
        length_value = 0.0

    velocity_value = _safe_float(velocity_factor, 1.0)
    if velocity_value <= 0.0:
        warnings.append("Velocity factor must be > 0; reset to 1.0.")
        velocity_value = 1.0
    if velocity_value > 1.0:
        warnings.append("Velocity factor above 1.0 is non-physical; clipped to 1.0.")
        velocity_value = 1.0

    return (
        r_value,
        x_value,
        z0_value,
        freq_value,
        length_value,
        velocity_value,
    ), warnings


def normalize_impedance(load_impedance: complex, z0_ohm: float) -> complex:
    """z = ZL / Z0"""
    return load_impedance / z0_ohm


def impedance_to_gamma(z_normalized: complex) -> complex:
    """Gamma = (z - 1) / (z + 1)."""
    denominator = z_normalized + 1.0
    if abs(denominator) < EPSILON:
        return complex(1.0, 0.0)
    return (z_normalized - 1.0) / denominator


def gamma_to_impedance(gamma: complex) -> complex:
    """z = (1 + Gamma) / (1 - Gamma)."""
    denominator = 1.0 - gamma
    if abs(denominator) < EPSILON:
        return complex(float("inf"), float("inf"))
    return (1.0 + gamma) / denominator


def impedance_to_admittance(z_normalized: complex) -> complex:
    """y = 1 / z for normalized values."""
    if abs(z_normalized) < EPSILON:
        return complex(float("inf"), float("inf"))
    return 1.0 / z_normalized


def gamma_metrics(gamma: complex) -> Dict[str, float | str]:
    magnitude = abs(gamma)
    angle_deg = math.degrees(cmath.phase(gamma))

    if magnitude >= 1.0 - EPSILON:
        vswr = float("inf")
    else:
        vswr = (1.0 + magnitude) / max(EPSILON, (1.0 - magnitude))

    if magnitude < EPSILON:
        return_loss_db = float("inf")
    else:
        return_loss_db = -20.0 * math.log10(magnitude)

    sign = "+" if gamma.imag >= 0 else "-"
    cartesian = f"{gamma.real:.4f} {sign} j{abs(gamma.imag):.4f}"
    polar = f"{magnitude:.4f} angle {angle_deg:.2f} deg"

    return {
        "magnitude": magnitude,
        "angle_deg": angle_deg,
        "vswr": vswr,
        "return_loss_db": return_loss_db,
        "cartesian": cartesian,
        "polar": polar,
    }


def rotate_reflection_coefficient(
    gamma_load: complex,
    line_length: float,
    frequency_mhz: float,
    line_unit: str,
    velocity_factor: float,
) -> Tuple[complex, float, float]:
    """Rotate Gamma along a lossless transmission line.

    Gamma_in = Gamma_L * exp(-j * 4 * pi * l / lambda)
    """
    freq_hz = max(EPSILON, frequency_mhz * 1e6)

    if line_unit == "meters":
        wavelength = (SPEED_OF_LIGHT * velocity_factor) / freq_hz
        line_length_lambda = line_length / max(EPSILON, wavelength)
    else:
        line_length_lambda = line_length

    phase_shift_rad = -4.0 * math.pi * line_length_lambda
    rotated = gamma_load * cmath.exp(1j * phase_shift_rad)

    return rotated, math.degrees(phase_shift_rad), line_length_lambda


def build_rotation_path(gamma_load: complex, phase_shift_deg: float, steps: int = 120) -> List[complex]:
    """Generate intermediate points for smooth animation along constant |Gamma|."""
    phase_shift_rad = math.radians(phase_shift_deg)
    total_steps = max(2, steps)
    points: List[complex] = []

    for idx in range(total_steps + 1):
        ratio = idx / total_steps
        points.append(gamma_load * cmath.exp(1j * phase_shift_rad * ratio))

    return points


def build_simple_matching_path(z_normalized: complex, steps: int = 80) -> List[List[complex]]:
    """Build a conceptual two-step matching path for educational visualization.

    Step 1: Cancel reactance at constant resistance (series compensation).
    Step 2: Move along the real axis toward z = 1 (resistive transform).
    """
    if math.isinf(z_normalized.real) or math.isinf(z_normalized.imag):
        return []

    r_start = max(0.01, z_normalized.real)
    x_start = z_normalized.imag
    half_steps = max(3, steps // 2)

    segment_reactive: List[complex] = []
    for idx in range(half_steps + 1):
        ratio = idx / half_steps
        x_value = x_start * (1.0 - ratio)
        segment_reactive.append(impedance_to_gamma(complex(r_start, x_value)))

    segment_resistive: List[complex] = []
    for idx in range(half_steps + 1):
        ratio = idx / half_steps
        r_value = r_start + (1.0 - r_start) * ratio
        segment_resistive.append(impedance_to_gamma(complex(r_value, 0.0)))

    return [segment_reactive, segment_resistive]


def format_complex(value: complex, decimals: int = 4) -> str:
    if math.isinf(value.real) or math.isinf(value.imag):
        return "Infinity"
    sign = "+" if value.imag >= 0 else "-"
    return f"{value.real:.{decimals}f} {sign} j{abs(value.imag):.{decimals}f}"


def finite_or_string(value: float, decimals: int = 4) -> str:
    if math.isinf(value):
        return "Infinity"
    return f"{value:.{decimals}f}"
