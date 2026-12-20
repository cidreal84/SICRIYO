# SICRIYO

Biologically grounded computational neuroscience, built from single neurons upward.

**Long-term aim:** study how simulated neural networks process sensory (touch-like) signals.

![Single Hodgkin-Huxley action potential](experiments/output/01_single_spike.png)

## Milestones

- **Milestone 1 - Neuron Laboratory:** single-compartment Hodgkin-Huxley (HH) neuron, two independent
  integrators, spike analysis, plots, a validation test suite, and an interactive PySide6 GUI.
- **Milestone 2 (initial slice):** two HH neurons joined by a directed, spike-triggered exponential
  conductance synapse.
- **Milestone 3 (initial slice):** multi-neuron networks with synaptic currents summed per cell.
- **Milestone 4 (first reduced-order slice):** a press-hold-release indentation mapped to SA-I-like and
  RA-I-like input currents that drive HH cells.

> **Scientific scope:** a single-neuron model is not a model of a brain, or even of a touch receptor.
> See `docs/architecture.md` and `docs/equations.md` for every assumption, simplification and limitation.

## What has been checked

- The HH implementation matches the original paper (Hodgkin & Huxley, 1952): rate functions agree to
  rounding error, the Table 3 constants convert exactly, and the Table 4 spike properties are reproduced
  with a largest difference of 0.8 %.
- Network runners are checked against the single-cell and pair runners (traces agree within 1e-10 mV).
- **Not yet verified:** the 68 Hz firing rate at 10 uA/cm^2, the firing-onset current and the
  depolarisation-block regime have not been compared with an independent simulator (NEURON or Brian2).
  The touch mappings use illustrative gains, not values fitted to a named afferent dataset.

Full tables, discrepancies and caveats: `docs/validation.md`.

## Setup (macOS, Python 3.11+)

    python3 -m venv .venv && source .venv/bin/activate
    pip install -e ".[dev]"

## Run

    pytest                                        # validation suite
    python experiments/01_hh_action_potential.py  # figures -> experiments/output/
    python experiments/02_current_frequency.py    # -> experiments/output/02_current_frequency/
    python experiments/03_coupled_neurons.py      # -> experiments/output/03_coupled_neurons/
    python experiments/04_synaptic_delay.py       # -> experiments/output/04_synaptic_delay/
    python experiments/05_multineuron_network.py  # -> experiments/output/05_multineuron_network/
    python experiments/06_network_dynamics.py     # -> experiments/output/06_network_dynamics/
    python experiments/07_touch_indentation.py    # -> experiments/output/07_touch_indentation/
    python experiments/08_sai_vs_rai.py           # -> experiments/output/08_sai_vs_rai/

## Neuron Laboratory (interactive GUI)

    pip install -e ".[gui]"          # adds PySide6
    python -m gui                    # or: sicriyo-lab (neurotouch-lab is kept as an alias)

Controls: applied current, g_Na, g_K, g_L, C_m, initial voltage, duration, RK4 time step;
Run / Stop / Reset / Restore defaults / Export CSV. Graphs: V(t), ionic currents, gates m, h, n.
Results: resting voltage, max/min voltage, spike count, simulated duration.
Definitions and limits: `docs/interface.md`. The Qt-free logic lives in `src/interface/` and is
unit-tested; `tests/test_gui_smoke.py` exercises the window offscreen (skipped without PySide6).

## Multi-neuron network (Milestone 3 initial slice)

`simulation.network.simulate_network` advances multiple HH cells and directed synapses on one
shared RK4 grid. Inputs can be broadcast to all cells or supplied per cell; multiple incoming
synaptic currents are summed. Results include cell states, per-edge conductance/current traces,
per-cell spike times, and total synaptic current per cell. `experiments/05_multineuron_network.py`
first compares five independent cells to the single-cell runner, then demonstrates one edge and
two inputs converging on one cell. `experiments/06_network_dynamics.py` probes recurrent propagation,
excitatory/inhibitory interaction, input timing, threshold summation, timestep sensitivity and ring size.

![Multi-neuron network activity](experiments/output/05_multineuron_network/network_activity.png)

## Touch input (Milestone 4, first reduced-order slice)

`simulation.touch` defines a smooth press-hold-release indentation and transparent SA-I-like and
RA-I-like current mappings.

- `experiments/07_touch_indentation.py` feeds an SA-I-like current into a two-cell network and records
  the indentation, input current, cell voltages, synaptic conductance and spike times.
- `experiments/08_sai_vs_rai.py` drives two independent HH cells with the same indentation, one
  SA-I-like (static + dynamic) and one RA-I-like (dynamic only). With the default illustrative gains,
  the SA-I-like cell fires 2 spikes during the hold phase and the RA-I-like cell fires none.

The gains are illustrative demonstration values, not fitted biological constants, and the neuron is
still the squid HH model. This exercises the stimulus-to-network path without claiming a validated
human-touch model. The next research step is to fit the mapping to a named afferent dataset.

## Repository layout

| Path | Role |
|------|------|
| `src/biology/` | Parameter sets, units, gating kinetics (the *biology*; no solver code) |
| `src/neurons/` | Neuron models: state + right-hand side of the ODEs (no time stepping) |
| `src/simulation/` | Stimuli, integrators, run driver, spike analysis, network and touch simulation |
| `src/interface/` | Qt-free logic behind the Neuron Laboratory GUI |
| `src/gui/` | PySide6 Neuron Laboratory window |
| `src/visualization/` | Matplotlib figures (return `Figure`, never call `show`) |
| `tests/` | Pytest validation |
| `experiments/` | Runnable scripts that produce figures and CSV/JSON outputs |
| `docs/` | `architecture.md`, `equations.md`, `validation.md`, `interface.md`, `research/` |

Units everywhere: ms, mV, uF/cm^2, mS/cm^2, uA/cm^2, degC.

## License

Copyright (c) 2026 Kevin (`cidreal84`). All rights reserved.

**SICRIYO** (formerly *NeuroTouch*) is source-available under a custom limited-use license:

- **Permitted:** viewing, running, and modifying the code for personal, educational, or non-commercial
  research purposes.
- **Restricted:** commercial use, redistribution, and distribution of modified versions require prior
  written permission from the copyright holder.

See `LICENSE` for full terms.
