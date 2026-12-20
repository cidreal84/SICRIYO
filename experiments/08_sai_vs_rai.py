"""Compare SA-I-like and RA-I-like transduction on the same indentation.

Both currents are reduced-order illustrative mappings driving independent
squid HH model neurons. Run from the project root with:
    python experiments/08_sai_vs_rai.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from neurons.hodgkin_huxley import HodgkinHuxleyNeuron
from simulation.network import simulate_network
from simulation.touch import (
    IndentationProtocol,
    RAITransductionCurrent,
    SAITransductionCurrent,
)


def run_comparison():
    indentation = IndentationProtocol(
        depth_mm=0.4, t_on_ms=5.0, rise_ms=4.0, hold_ms=40.0, fall_ms=4.0,
    )
    sai = SAITransductionCurrent(
        indentation=indentation,
        static_gain_ua_cm2_per_mm=20.0,
        dynamic_gain_ua_cm2_per_mm_per_ms=100.0,
    )
    rai = RAITransductionCurrent(
        indentation=indentation,
        dynamic_gain_ua_cm2_per_mm_per_ms=120.0,
    )
    network = simulate_network(
        [HodgkinHuxleyNeuron(), HodgkinHuxleyNeuron()],
        t_stop=70.0,
        dt=0.01,
        stimuli=[sai, rai],
        connections=[],
    )
    depth = np.asarray([indentation(t) for t in network.t])
    i_sai = np.asarray([sai(t) for t in network.t])
    i_rai = np.asarray([rai(t) for t in network.t])
    return indentation, sai, rai, network, depth, i_sai, i_rai


def _hold_spike_count(spike_times: np.ndarray, indentation: IndentationProtocol) -> int:
    return int(np.sum((spike_times >= indentation.t_hold_ms) & (spike_times < indentation.t_release_ms)))


def main() -> None:
    indentation, sai, rai, result, depth, i_sai, i_rai = run_comparison()
    output_dir = Path(__file__).parent / "output" / "08_sai_vs_rai"
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(4, 1, figsize=(10, 10), sharex=True)
    axes[0].plot(result.t, depth, color="#7655a6")
    axes[0].set_ylabel("Indentation\n(mm)")

    axes[1].plot(result.t, i_sai, label="SA-I-like (static + dynamic)", color="#df8730")
    axes[1].plot(result.t, i_rai, label="RA-I-like (dynamic only)", color="#2b8cbe")
    axes[1].set_ylabel("Input current\n(µA/cm²)")
    axes[1].legend(loc="upper right")

    axes[2].plot(result.t, result.v[:, 0], label="SA-I-like cell", color="#df8730")
    axes[2].plot(result.t, result.v[:, 1], label="RA-I-like cell", color="#2b8cbe", alpha=0.85)
    axes[2].set_ylabel("Voltage (mV)")
    axes[2].legend(loc="upper right")

    for cell_index, (spike_times, color) in enumerate(
        zip(result.spike_times, ("#df8730", "#2b8cbe"))
    ):
        if spike_times.size:
            axes[3].vlines(spike_times, cell_index - 0.3, cell_index + 0.3, color=color, linewidth=1.8)
    axes[3].set_yticks((0, 1), ("SA-I-like", "RA-I-like"))
    axes[3].set_ylabel("Spikes")
    axes[3].set_xlabel("Time (ms)")

    for ax in axes:
        ax.axvspan(indentation.t_hold_ms, indentation.t_release_ms, color="#eeeeee", zorder=0)
        ax.grid(alpha=0.25)

    fig.suptitle("NeuroTouch: illustrative SA-I-like vs RA-I-like touch response")
    fig.tight_layout()
    fig.savefig(output_dir / "sai_vs_rai.png", dpi=160)
    plt.close(fig)

    with (output_dir / "sai_vs_rai.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow((
            "time_ms",
            "indentation_mm",
            "sai_current_uA_cm2",
            "rai_current_uA_cm2",
            "sai_voltage_mV",
            "rai_voltage_mV",
        ))
        writer.writerows(zip(result.t, depth, i_sai, i_rai, result.v[:, 0], result.v[:, 1]))

    summary = {
        "model_scope": "illustrative SA-I-like vs RA-I-like mappings; not biologically calibrated",
        "indentation_depth_mm": indentation.depth_mm,
        "hold_window_ms": [indentation.t_hold_ms, indentation.t_release_ms],
        "sai_static_gain_ua_cm2_per_mm": sai.static_gain_ua_cm2_per_mm,
        "sai_dynamic_gain_ua_cm2_per_mm_per_ms": sai.dynamic_gain_ua_cm2_per_mm_per_ms,
        "rai_dynamic_gain_ua_cm2_per_mm_per_ms": rai.dynamic_gain_ua_cm2_per_mm_per_ms,
        "sai_spike_times_ms": result.spike_times[0].tolist(),
        "rai_spike_times_ms": result.spike_times[1].tolist(),
        "sai_hold_spike_count": _hold_spike_count(result.spike_times[0], indentation),
        "rai_hold_spike_count": _hold_spike_count(result.spike_times[1], indentation),
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Saved SA-I vs RA-I comparison to {output_dir}")


if __name__ == "__main__":
    main()
