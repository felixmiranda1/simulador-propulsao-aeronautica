"""Pacote principal do simulador de propulsao."""

from .constants import *
from .types import (
    ComponentEfficiencies,
    FlightCondition,
    GasProperties,
    JetEngineDesignParams,
    OffDesignControls,
    TurbopropDesignParams,
)
from .jet_engine import (
    simulate_jet_engine_design,
    simulate_jet_engine_off_design,
    sweep_N2_jet_engine,
)
from .turboprop import (
    simulate_turboprop_design,
    simulate_turboprop_off_design,
    sweep_N2_turboprop,
)
from .validation import print_step_by_step, validate_against_reference

__all__ = [
    "ComponentEfficiencies",
    "FlightCondition",
    "GasProperties",
    "JetEngineDesignParams",
    "OffDesignControls",
    "TurbopropDesignParams",
    "simulate_jet_engine_design",
    "simulate_jet_engine_off_design",
    "sweep_N2_jet_engine",
    "simulate_turboprop_design",
    "simulate_turboprop_off_design",
    "sweep_N2_turboprop",
    "print_step_by_step",
    "validate_against_reference",
]
