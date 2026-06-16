"""Rotinas de validacao e impressao passo a passo."""

from __future__ import annotations

from typing import Any


def _flatten(prefix: str, obj: Any, out: dict) -> None:
    if isinstance(obj, dict):
        for key, value in obj.items():
            new_prefix = f"{prefix}.{key}" if prefix else str(key)
            _flatten(new_prefix, value, out)
    else:
        out[prefix] = obj


def flatten_result(result: dict) -> dict:
    flat: dict = {}
    _flatten("", result, flat)
    return flat


def _tabularize(rows: list[dict]):
    try:
        import pandas as pd
    except ModuleNotFoundError:
        return rows
    return pd.DataFrame(rows)


def validate_against_reference(result: dict, reference_values: dict, tolerance: float = 1e-3):
    flat = flatten_result(result)
    rows = []
    for name, reference in reference_values.items():
        simulated = flat.get(name)
        if simulated is None:
            rows.append(
                {
                    "variable": name,
                    "reference": reference,
                    "simulated": None,
                    "absolute_error": None,
                    "relative_error_percent": None,
                    "approved": False,
                }
            )
            continue
        absolute_error = abs(simulated - reference)
        relative_error_percent = 0.0 if reference == 0 else 100.0 * absolute_error / abs(reference)
        rows.append(
            {
                "variable": name,
                "reference": reference,
                "simulated": simulated,
                "absolute_error": absolute_error,
                "relative_error_percent": relative_error_percent,
                "approved": absolute_error <= tolerance,
            }
        )
    return _tabularize(rows)


def print_step_by_step(result: dict) -> None:
    print("Estados termodinamicos:")
    for state_name, values in result.get("states", {}).items():
        print(f"  Estado {state_name}: {values}")
    print("\nResumo:")
    for key, value in result.get("summary", {}).items():
        print(f"  {key}: {value}")
    print("\nIntermediarios:")
    for key, value in result.get("intermediate", {}).items():
        print(f"  {key}: {value}")
