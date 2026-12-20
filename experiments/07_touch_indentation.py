"""Press-hold-release touch input through a two-cell SICRIYO network.

The indentation-to-current gains are illustrative, not fit to biological data.
Run from the project root with ``python experiments/07_touch_indentation.py``.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from neurons.hodgkin_huxley import HodgkinHuxleyNeuron
from simulation.network import DirectedConnection, ExponentialSynapse, simulate_network
from simulation.touch import IndentationProtocol, SAITransductionCurrent


def run_demo():
    indentation = IndentationProtocol(
        depth_mm=0.4, t_on_ms=5.0, rise_ms=4.0, hold_ms=40.0, fall_ms=4.0,
    )
    transduction = SAITransductionCurrent(
        indentation=indentation,
        static_gain_ua_cm2_per_mm=20.0,
        dynamic_gain_ua_cm2_per_mm_per_ms=100.0,
    )
    network = simulate_network(
        [HodgkinHuxleyNeuron(), HodgkinHuxleyNeuron()],
        t_stop=70.0,
        dt=0.01,
        stimuli=[transduction, None],
        connections=[DirectedConnection(
            0, 1, ExponentialSynapse.excitatory(
                weight=0.3, delay_ms=1.0, rise_tau_ms=0.4, tau_ms=3.0,
            ),
        )],
    )
    depth = np.asarray([indentation(t) for t in network.t])
    current = np.asarray([transduction(t) for t in network.t])
    return indentation, transduction, network, depth, current


def main() -> None:
    indentation, transduction, result, depth, current = run_demo()
    output_dir = Path(__file__).parent / "output" / "07_touch_indentation"
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(4, 1, figsize=(10, 10), sharex=True)
    axes[0].plot(result.t, depth, color="#7655a6")
    axes[0].set_ylabel("Indentation\n(mm)")
    axes[1].plot(result.t, current, color="#df8730")
    axes[1].set_ylabel("Input current\n(µA/cm²)")
    axes[2].plot(result.t, result.v[:, 0], label="Cell 0: touch input")
    axes[2].plot(result.t, result.v[:, 1], label="Cell 1: synaptic target")
    axes[2].set_ylabel("Voltage (mV)")
    axes[2].legend(loc="upper right")
    for cell_index, spike_times in enumerate(result.spike_times):
        if spike_times.size:
            axes[3].vlines(spike_times, cell_index - 0.3, cell_index + 0.3)
    axes[3].set_yticks((0, 1), ("Cell 0", "Cell 1"))
    axes[3].set_ylabel("Spikes")
    axes[3].set_xlabel("Time (ms)")
    for ax in axes:
        ax.grid(alpha=0.25)
    fig.suptitle("SICRIYO: illustrative indentation-to-network response")
    fig.tight_layout()
    fig.savefig(output_dir / "touch_indentation.png", dpi=160)
    plt.close(fig)

    with (output_dir / "touch_indentation.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(("time_ms", "indentation_mm", "touch_current_uA_cm2",
                         "cell0_voltage_mV", "cell1_voltage_mV", "synaptic_conductance_mS_cm2"))
        writer.writerows(zip(result.t, depth, current, result.v[:, 0], result.v[:, 1],
                             result.g_syn[:, 0]))
    summary = {
        "model_scope": "illustrative SA-I-like mapping; not biologically calibrated",
        "indentation_depth_mm": indentation.depth_mm,
        "static_gain_ua_cm2_per_mm": transduction.static_gain_ua_cm2_per_mm,
        "dynamic_gain_ua_cm2_per_mm_per_ms": transduction.dynamic_gain_ua_cm2_per_mm_per_ms,
        "cell0_spike_times_ms": result.spike_times[0].tolist(),
        "cell1_spike_times_ms": result.spike_times[1].tolist(),
        "synapse_weight_mS_cm2": result.connections[0].synapse.weight,
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Saved touch-input demonstration to {output_dir}")


if __name__ == "__main__":
    main()
