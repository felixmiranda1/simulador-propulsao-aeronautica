"""Funcoes genericas de graficos."""

from __future__ import annotations

import matplotlib.pyplot as plt


def plot_performance_vs_N2(df, y_columns, title=None):
    fig, ax = plt.subplots(figsize=(8, 5))
    for column in y_columns:
        ax.plot(df["N2"], df[column], marker="o", label=column)
    ax.set_xlabel("N2 [-]")
    ax.set_ylabel("Valor")
    ax.grid(True, alpha=0.3)
    ax.legend()
    if title:
        ax.set_title(title)
    fig.tight_layout()
    return fig, ax


def plot_normalized_performance_vs_N2(df, y_columns, reference_N2=1.0):
    fig, ax = plt.subplots(figsize=(8, 5))
    for column in y_columns:
        ax.plot(df["N2"], df[column], marker="o", label=column)
    ax.axhline(1.0, color="black", linestyle="--", linewidth=1)
    ax.axvline(reference_N2, color="gray", linestyle=":", linewidth=1)
    ax.set_xlabel("N2 [-]")
    ax.set_ylabel("Valor normalizado [-]")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return fig, ax


def plot_states_temperature(result):
    states = result["states"]
    x = []
    y = []
    for key, value in states.items():
        if "T" in value:
            x.append(key)
            y.append(value["T"])
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x, y, marker="o")
    ax.set_xlabel("Estado")
    ax.set_ylabel("Temperatura total [K]")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig, ax


def plot_states_pressure(result):
    states = result["states"]
    x = []
    y = []
    for key, value in states.items():
        if "P" in value:
            x.append(key)
            y.append(value["P"])
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x, y, marker="o")
    ax.set_xlabel("Estado")
    ax.set_ylabel("Pressao total [Pa]")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig, ax
