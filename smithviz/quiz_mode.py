"""Quiz mode helpers for classroom demonstrations."""

from __future__ import annotations

import math
import random
from typing import Dict, List


def _build_numeric_options(correct_value: float, spread: float, precision: int) -> tuple[list[str], str]:
    candidates = [
        correct_value,
        correct_value * (1.0 + spread),
        max(0.01, correct_value * (1.0 - spread)),
        correct_value * (1.0 + spread * 1.8),
    ]

    labels = [f"{value:.{precision}f}" for value in candidates]
    unique_labels = list(dict.fromkeys(labels))
    correct_label = f"{correct_value:.{precision}f}"

    random.shuffle(unique_labels)
    return unique_labels, correct_label


def generate_quiz_question(calc_payload: Dict | None) -> Dict[str, object]:
    if not calc_payload:
        return {
            "question": "Generate calculations first to unlock quiz mode.",
            "options": ["Run the simulator"],
            "answer": "Run the simulator",
            "explanation": "Quiz mode uses live simulation values.",
        }

    rng = random.Random()
    question_pool = ["vswr", "return_loss", "compensation"]
    selected = rng.choice(question_pool)

    if selected == "vswr":
        vswr = float(calc_payload.get("vswr", 1.0))
        if not math.isfinite(vswr) or vswr > 50.0:
            selected = "return_loss"
        else:
            labels, answer = _build_numeric_options(vswr, spread=0.18, precision=2)
            return {
                "question": "For the current load, what is the closest VSWR value?",
                "options": labels,
                "answer": answer,
                "explanation": "VSWR = (1 + |Gamma|) / (1 - |Gamma|).",
            }

    if selected == "return_loss":
        return_loss = float(calc_payload.get("return_loss_db", 0.0))
        labels, answer = _build_numeric_options(max(0.01, return_loss), spread=0.25, precision=2)
        return {
            "question": "What is the closest return loss in dB for this case?",
            "options": labels,
            "answer": answer,
            "explanation": "Return Loss = -20 log10(|Gamma|). Higher is better.",
        }

    reactance = float(calc_payload.get("x_ohm", 0.0))
    if reactance > 0.1:
        answer = "Series capacitor"
    elif reactance < -0.1:
        answer = "Series inductor"
    else:
        answer = "No major series reactance needed"

    options = [
        "Series capacitor",
        "Series inductor",
        "No major series reactance needed",
        "Increase Z0 only",
    ]
    random.shuffle(options)

    return {
        "question": "Which first series component is the best starting point?",
        "options": options,
        "answer": answer,
        "explanation": "Positive X suggests capacitive cancellation, negative X suggests inductive cancellation.",
    }
