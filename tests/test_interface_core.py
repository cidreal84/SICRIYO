"""Tests for the Qt-free interface core (settings, chunked session, results, CSV, plot)."""
import csv
import math
from dataclasses import replace

import numpy as np

from biology.constants import SQUID_AXON_HH1952
from interface.results import CSV_COLUMNS, export_csv, summarize
from interface.session import SimulationSession
from interface.settings import (
    MAX_STEPS, PARAMETER_SPECS, SimulationSettings, ValidationError, default_settings,
    parameters_from_settings, settings_from_mapping, validate_settings,
)
from neurons.hodgkin_huxley import HodgkinHuxleyNeuron
from simulation.analysis import detect_spikes
from simulation.runner import simulate
from simulation.stimulus import ConstantCurrent
from visualization.lab_plots import draw_lab_figure


def run(**kw):
    chunk = kw.pop("chunk_ms", 20.0)
    return SimulationSession(replace(default_settings(), **kw), chunk_ms=chunk).run()


# ----------------------------------------------------------------- settings
def test_defaults_are_valid_and_match_reference_parameters():
    s = default_settings()
    assert validate_settings(s) == []
    p = SQUID_AXON_HH1952
    assert (s.g_na, s.g_k, s.g_leak, s.c_m) == (p.g_na_max, p.g_k_max, p.g_leak, p.c_m)
    assert abs(s.v_init - HodgkinHuxleyNeuron().resting_state()[0]) < 5e-5   # rest to 4 d.p.
    assert all(spec.minimum <= spec.default <= spec.maximum for spec in PARAMETER_SPECS)


def test_reference_parameters_are_never_mutated():
    before = replace(SQUID_AXON_HH1952)
    s = replace(default_settings(), g_na=100.0, g_k=30.0, g_leak=0.5, c_m=2.0)
    p = parameters_from_settings(s)
    assert p is not SQUID_AXON_HH1952
    assert (p.g_na_max, p.g_k_max, p.g_leak, p.c_m) == (100.0, 30.0, 0.5, 2.0)
    assert (p.e_na, p.e_k, p.e_leak, p.q10) == (before.e_na, before.e_k, before.e_leak, before.q10)
    assert SQUID_AXON_HH1952 == before
    assert SQUID_AXON_HH1952.g_na_max == 120.0


def test_validation_collects_every_problem():
    bad = replace(default_settings(), g_na=-1.0, c_m=float("nan"), dt_ms=1.0)
    errors = validate_settings(bad)
    assert len(errors) == 3
    assert any("Sodium" in e for e in errors) and any("capacitance" in e for e in errors)


def test_validation_rejects_dt_longer_than_duration_and_excessive_steps():
    assert validate_settings(replace(default_settings(), duration_ms=1.0, dt_ms=0.05)) == []
    assert validate_settings(replace(default_settings(), duration_ms=2000.0, dt_ms=0.001)) == []
    assert 2000.0 / 0.001 <= MAX_STEPS
    errs = validate_settings(replace(default_settings(), duration_ms=1.0, dt_ms=0.0005))
    assert errs and "outside" in errs[0]          # below minimum dt


def test_settings_from_mapping_rejects_non_numbers_and_unknown_keys():
    try:
        settings_from_mapping({"i_applied": "abc", "bogus": 1})
    except ValidationError as e:
        assert len(e.errors) == 2
    else:
        raise AssertionError("expected ValidationError")
    ok = settings_from_mapping({"i_applied": "5"})
    assert ok.i_applied == 5.0


# --------------------------------------------------------------- simulation
def test_chunked_run_equals_direct_rk4_simulation():
    s = replace(default_settings(), i_applied=10.0, duration_ms=60.0)
    out = SimulationSession(s, chunk_ms=7.3).run()
    neuron = HodgkinHuxleyNeuron(parameters_from_settings(s))
    from biology import gating
    y0 = np.array([s.v_init, *gating.gate_steady_states(s.v_init)])
    ref = simulate(neuron, ConstantCurrent(10.0), t_stop=60.0, dt=0.01, y0=y0)
    r = out.result
    assert out.completed and r.t.size == ref.t.size == 6001
    # Chunk restarts recompute the step from linspace (differs from dt at ~1e-17), which the
    # steep spike upstroke amplifies to ~4e-10 mV: rounding noise, ~5 orders below RK4's own
    # error at dt = 0.01 ms (~1e-4 mV, docs/validation.md). A single-chunk run matches exactly.
    for name in ("v", "m", "h", "n", "i_na", "i_k", "i_leak", "i_ext"):
        assert np.allclose(getattr(r, name), getattr(ref, name), rtol=0, atol=1e-7), name
    one = SimulationSession(s, chunk_ms=1000.0).run().result
    assert np.array_equal(one.v, ref.v)
    assert np.allclose(r.t, ref.t, atol=1e-9)


def test_result_is_independent_of_chunk_size():
    a = run(duration_ms=50.0, chunk_ms=1.0).result.v
    b = run(duration_ms=50.0, chunk_ms=1000.0).result.v
    assert np.allclose(a, b, rtol=0, atol=1e-7)   # see rounding note above


def test_default_start_with_zero_current_stays_at_rest():
    out = run(i_applied=0.0, duration_ms=100.0)
    assert np.max(np.abs(out.result.v - out.result.v[0])) < 1e-3
    assert summarize(out).spike_count == 0


def test_repetitive_firing_matches_independent_spike_detection():
    out = run(i_applied=10.0, duration_ms=100.0)
    neuron = HodgkinHuxleyNeuron()
    ref = simulate(neuron, ConstantCurrent(10.0), t_stop=100.0, dt=0.01)  # starts from exact rest
    n_ref = detect_spikes(ref.t, ref.v).size
    assert summarize(out).spike_count >= 5
    assert abs(summarize(out).spike_count - n_ref) <= 1   # v_init is rest rounded to 4 d.p.


def test_gates_stay_probabilities_and_values_finite_at_extremes():
    for v0 in (-120.0, 80.0):
        r = run(v_init=v0, i_applied=100.0, duration_ms=30.0).result
        for a in (r.v, r.i_na, r.i_k, r.i_leak):
            assert np.all(np.isfinite(a))
        for g in (r.m, r.h, r.n):
            assert g.min() >= -1e-9 and g.max() <= 1 + 1e-9


def test_removing_sodium_conductance_abolishes_spikes():
    out = run(i_applied=10.0, g_na=0.0, duration_ms=100.0)
    assert summarize(out).spike_count == 0
    assert summarize(out).max_voltage_mv < 0.0


def test_stopping_returns_partial_result_that_is_a_prefix_of_the_full_run():
    s = replace(default_settings(), i_applied=10.0, duration_ms=100.0)
    full = SimulationSession(s, chunk_ms=10.0).run()
    sess = SimulationSession(s, chunk_ms=10.0)
    seen = []

    def on_progress(f):
        seen.append(f)
        if len(seen) == 3:
            sess.cancel()

    part = sess.run(progress=on_progress)
    assert not part.completed and part.steps_done == 3000 and part.steps_total == 10000
    assert part.result.t.size == 3001
    assert np.array_equal(part.result.v, full.result.v[:3001])
    assert summarize(part).simulated_duration_ms == 30.0 and summarize(part).requested_duration_ms == 100.0


def test_progress_reaches_one_and_is_monotonic():
    seen = []
    SimulationSession(replace(default_settings(), duration_ms=40.0), chunk_ms=10.0).run(progress=seen.append)
    assert seen == sorted(seen) and math.isclose(seen[-1], 1.0)


def test_duration_is_a_whole_number_of_steps():
    out = run(duration_ms=10.0, dt_ms=0.003)
    assert out.steps_total == 3333
    assert abs(out.result.t[-1] - 9.999) < 1e-9


# ------------------------------------------------------------------ results
def test_summary_values_come_from_the_data():
    out = run(i_applied=10.0, duration_ms=60.0)
    r, summ = out.result, summarize(out)
    assert summ.max_voltage_mv == float(r.v.max()) and summ.min_voltage_mv == float(r.v.min())
    assert summ.spike_count == detect_spikes(r.t, r.v, 0.0).size
    assert summ.simulated_duration_ms == 60.0 and summ.completed


def test_resting_voltage_uses_the_modified_parameters():
    ref = run(duration_ms=5.0)
    mod = run(duration_ms=5.0, g_leak=1.0)
    assert abs(ref.rest_voltage - HodgkinHuxleyNeuron().resting_state()[0]) < 1e-12
    neuron = HodgkinHuxleyNeuron(parameters_from_settings(replace(default_settings(), g_leak=1.0)))
    assert mod.rest_voltage == neuron.resting_state()[0]
    assert abs(mod.rest_voltage - ref.rest_voltage) > 1.0
    # fixed point: net ionic current is ~0 there
    from biology import gating
    v = mod.rest_voltage
    assert abs(sum(neuron.currents(v, *gating.gate_steady_states(v)))) < 1e-8


def test_csv_export_round_trip(tmp_path):
    out = run(i_applied=10.0, duration_ms=20.0)
    path = export_csv(out.result, tmp_path / "run.csv")
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    assert tuple(rows[0]) == CSV_COLUMNS and len(rows) == out.result.t.size + 1
    data = np.array(rows[1:], dtype=float)
    r = out.result
    for col, arr in enumerate((r.t, r.v, r.m, r.h, r.n, r.i_ext, r.i_na, r.i_k, r.i_leak)):
        assert np.allclose(data[:, col], arr, rtol=1e-9, atol=1e-9)


def test_lab_figure_has_three_panels_and_marks_spikes():
    from matplotlib.figure import Figure
    out = run(i_applied=10.0, duration_ms=50.0)
    fig = draw_lab_figure(Figure(), out.result)
    assert len(fig.axes) == 3
    assert "spike" in fig.axes[0].get_legend().get_texts()[0].get_text()
    draw_lab_figure(fig, out.result)           # redraw reuses the figure
    assert len(fig.axes) == 3
