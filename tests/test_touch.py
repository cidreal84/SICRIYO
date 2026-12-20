"""Tests for reduced-order touch protocols and transduction currents."""
from __future__ import annotations

import math

import numpy as np
import pytest

from experiments_module import load_experiment
from simulation.touch import (
    IndentationProtocol,
    RAITransductionCurrent,
    SAITransductionCurrent,
)


def test_indentation_protocol_phases_and_continuity() -> None:
    proto = IndentationProtocol(
        depth_mm=0.4, t_on_ms=5.0, rise_ms=4.0, hold_ms=40.0, fall_ms=4.0,
    )
    assert proto.t_hold_ms == 9.0
    assert proto.t_release_ms == 49.0
    assert proto.t_off_ms == 53.0
    assert proto.breakpoints == (5.0, 9.0, 49.0, 53.0)

    # Zero outside active window
    assert proto(0.0) == 0.0
    assert proto(5.0) == 0.0
    assert proto(53.0) == 0.0
    assert proto(60.0) == 0.0

    # Smoothstep midpoint is half depth; hold is exact depth
    assert math.isclose(proto(7.0), 0.2, rel_tol=1e-12)
    assert proto(25.0) == 0.4
    assert math.isclose(proto(51.0), 0.2, rel_tol=1e-12)

    # Analytic peak velocity for cubic smoothstep is 1.5 * depth / ramp
    expected_peak_v = 1.5 * proto.depth_mm / proto.rise_ms
    assert math.isclose(proto.velocity_mm_per_ms(7.0), expected_peak_v, rel_tol=1e-12)
    assert math.isclose(proto.velocity_mm_per_ms(51.0), -expected_peak_v, rel_tol=1e-12)

    # Zero velocity during rest and steady hold
    assert proto.velocity_mm_per_ms(2.0) == 0.0
    assert proto.velocity_mm_per_ms(25.0) == 0.0
    assert proto.velocity_mm_per_ms(58.0) == 0.0

    # Non-finite timestamps return zero safely
    assert proto(float("nan")) == 0.0
    assert proto.velocity_mm_per_ms(float("inf")) == 0.0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"depth_mm": -0.1},
        {"t_on_ms": -1.0},
        {"hold_ms": -1.0},
        {"rise_ms": 0.0},
        {"fall_ms": -2.0},
        {"depth_mm": float("nan")},
        {"rise_ms": float("inf")},
    ],
)
def test_indentation_protocol_validation(kwargs: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        IndentationProtocol(**kwargs)


def test_sai_transduction_current() -> None:
    proto = IndentationProtocol(
        depth_mm=0.4, t_on_ms=5.0, rise_ms=4.0, hold_ms=40.0, fall_ms=4.0,
    )
    sai = SAITransductionCurrent(
        indentation=proto,
        static_gain_ua_cm2_per_mm=20.0,
        dynamic_gain_ua_cm2_per_mm_per_ms=100.0,
    )
    assert sai(2.0) == 0.0
    assert sai(60.0) == 0.0

    # Steady hold has only the static term
    assert math.isclose(sai(25.0), 20.0 * 0.4, rel_tol=1e-12)

    # Mid-press and mid-release combine static depth and dynamic speed
    expected_mid = 20.0 * 0.2 + 100.0 * (1.5 * 0.4 / 4.0)
    assert math.isclose(sai(7.0), expected_mid, rel_tol=1e-12)
    assert math.isclose(sai(51.0), expected_mid, rel_tol=1e-12)

    with pytest.raises(ValueError):
        SAITransductionCurrent(static_gain_ua_cm2_per_mm=-1.0)
    with pytest.raises(ValueError):
        SAITransductionCurrent(dynamic_gain_ua_cm2_per_mm_per_ms=float("nan"))


def test_rai_transduction_current() -> None:
    proto = IndentationProtocol(
        depth_mm=0.4, t_on_ms=5.0, rise_ms=4.0, hold_ms=40.0, fall_ms=4.0,
    )
    rai = RAITransductionCurrent(
        indentation=proto,
        dynamic_gain_ua_cm2_per_mm_per_ms=120.0,
    )
    # Zero before, during steady hold, and after release
    assert rai(2.0) == 0.0
    assert rai(25.0) == 0.0
    assert rai(60.0) == 0.0

    # Equal transient bursts at press and release midpoints
    expected_peak = 120.0 * (1.5 * 0.4 / 4.0)
    assert math.isclose(rai(7.0), expected_peak, rel_tol=1e-12)
    assert math.isclose(rai(51.0), expected_peak, rel_tol=1e-12)

    with pytest.raises(ValueError):
        RAITransductionCurrent(dynamic_gain_ua_cm2_per_mm_per_ms=-5.0)
    with pytest.raises(ValueError):
        RAITransductionCurrent(dynamic_gain_ua_cm2_per_mm_per_ms=float("inf"))


def test_experiment_07_touch_demo_runs_and_propagates() -> None:
    mod = load_experiment("07_touch_indentation.py")
    indentation, transduction, result, depth, current = mod["run_demo"]()
    assert result.v.shape == (result.t.size, 2)
    assert np.all(np.isfinite(result.v))
    assert np.max(depth) == pytest.approx(indentation.depth_mm)
    assert np.max(current) > 0.0
    assert result.spike_times[0].size >= 1
    assert result.spike_times[1].size >= 1
    assert np.max(result.g_syn[:, 0]) > 0.0


def test_experiment_08_sai_vs_rai_contrast() -> None:
    mod = load_experiment("08_sai_vs_rai.py")
    indentation, sai, rai, result, depth, i_sai, i_rai = mod["run_comparison"]()
    assert result.v.shape == (result.t.size, 2)
    assert np.all(np.isfinite(result.v))

    # During steady hold, SA-I-like receives sustained current while RA-I-like receives zero
    hold_mask = (result.t >= indentation.t_hold_ms) & (result.t < indentation.t_release_ms)
    assert np.all(i_sai[hold_mask] > 0.0)
    assert np.all(i_rai[hold_mask] == 0.0)

    # SA-I-like continues firing during hold; RA-I-like fires only on press/release transients
    sai_hold_spikes = mod["_hold_spike_count"](result.spike_times[0], indentation)
    rai_hold_spikes = mod["_hold_spike_count"](result.spike_times[1], indentation)
    assert sai_hold_spikes >= 1
    assert rai_hold_spikes == 0
    assert result.spike_times[1].size >= 2

