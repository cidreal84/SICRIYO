"""Reduced-order touch input protocols and current mapping.

This module turns a prescribed indentation depth into applied current for the
existing Hodgkin-Huxley model. It is a transparent demonstration layer, not a
mechanical skin or a biologically calibrated mechanotransduction model.
"""
from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class IndentationProtocol:
    """Smooth press-hold-release indentation, with depth in mm and time in ms."""

    depth_mm: float = 0.4
    t_on_ms: float = 5.0
    rise_ms: float = 4.0
    hold_ms: float = 40.0
    fall_ms: float = 4.0

    def __post_init__(self) -> None:
        for name in ("depth_mm", "t_on_ms", "rise_ms", "hold_ms", "fall_ms"):
            if not math.isfinite(getattr(self, name)):
                raise ValueError(f"{name} must be finite")
        if self.depth_mm < 0.0:
            raise ValueError("depth_mm must be non-negative")
        if self.t_on_ms < 0.0 or self.hold_ms < 0.0:
            raise ValueError("onset and hold duration must be non-negative")
        if self.rise_ms <= 0.0 or self.fall_ms <= 0.0:
            raise ValueError("rise_ms and fall_ms must be positive")

    @property
    def t_hold_ms(self) -> float:
        return self.t_on_ms + self.rise_ms

    @property
    def t_release_ms(self) -> float:
        return self.t_hold_ms + self.hold_ms

    @property
    def t_off_ms(self) -> float:
        return self.t_release_ms + self.fall_ms

    @property
    def breakpoints(self) -> tuple[float, ...]:
        return (self.t_on_ms, self.t_hold_ms, self.t_release_ms, self.t_off_ms)

    @staticmethod
    def _smoothstep(u: float) -> float:
        return u * u * (3.0 - 2.0 * u)

    @staticmethod
    def _smoothstep_slope(u: float) -> float:
        return 6.0 * u * (1.0 - u)

    def __call__(self, t_ms: float) -> float:
        """Return indentation depth at time ``t_ms`` in millimetres."""
        t = float(t_ms)
        if not math.isfinite(t) or t < self.t_on_ms or t >= self.t_off_ms:
            return 0.0
        if t < self.t_hold_ms:
            u = (t - self.t_on_ms) / self.rise_ms
            return self.depth_mm * self._smoothstep(u)
        if t < self.t_release_ms:
            return self.depth_mm
        u = (t - self.t_release_ms) / self.fall_ms
        return self.depth_mm * (1.0 - self._smoothstep(u))

    def velocity_mm_per_ms(self, t_ms: float) -> float:
        """Return indentation velocity; negative values indicate release."""
        t = float(t_ms)
        if not math.isfinite(t):
            return 0.0
        if self.t_on_ms < t < self.t_hold_ms:
            u = (t - self.t_on_ms) / self.rise_ms
            return self.depth_mm * self._smoothstep_slope(u) / self.rise_ms
        if self.t_release_ms < t < self.t_off_ms:
            u = (t - self.t_release_ms) / self.fall_ms
            return -self.depth_mm * self._smoothstep_slope(u) / self.fall_ms
        return 0.0


@dataclass(frozen=True)
class SAITransductionCurrent:
    """Illustrative SA-I-like current from static depth and dynamic speed.

    ``static_gain`` is in uA/cm^2/mm; ``dynamic_gain`` is in
    uA/cm^2/(mm/ms). Defaults are chosen for a visible demonstration in the
    squid HH cell and must not be read as physiological measurements.
    """

    indentation: IndentationProtocol = IndentationProtocol()
    static_gain_ua_cm2_per_mm: float = 20.0
    dynamic_gain_ua_cm2_per_mm_per_ms: float = 100.0

    def __post_init__(self) -> None:
        for name in ("static_gain_ua_cm2_per_mm", "dynamic_gain_ua_cm2_per_mm_per_ms"):
            value = getattr(self, name)
            if not math.isfinite(value) or value < 0.0:
                raise ValueError(f"{name} must be finite and non-negative")

    def __call__(self, t_ms: float) -> float:
        """Return depolarising-positive input current density in uA/cm^2."""
        depth = self.indentation(t_ms)
        speed = abs(self.indentation.velocity_mm_per_ms(t_ms))
        return (
            self.static_gain_ua_cm2_per_mm * depth
            + self.dynamic_gain_ua_cm2_per_mm_per_ms * speed
        )


@dataclass(frozen=True)
class RAITransductionCurrent:
    """Illustrative RA-I-like current driven only by indentation speed.

    Produces transient depolarising bursts during press and release and zero
    current during a steady hold. ``dynamic_gain_ua_cm2_per_mm_per_ms`` is in
    uA/cm^2/(mm/ms). Defaults are illustrative demonstration values for the
    squid HH cell, not physiological measurements.
    """

    indentation: IndentationProtocol = IndentationProtocol()
    dynamic_gain_ua_cm2_per_mm_per_ms: float = 120.0

    def __post_init__(self) -> None:
        value = self.dynamic_gain_ua_cm2_per_mm_per_ms
        if not math.isfinite(value) or value < 0.0:
            raise ValueError("dynamic_gain_ua_cm2_per_mm_per_ms must be finite and non-negative")

    def __call__(self, t_ms: float) -> float:
        """Return depolarising-positive input current density in uA/cm^2."""
        speed = abs(self.indentation.velocity_mm_per_ms(t_ms))
        return self.dynamic_gain_ua_cm2_per_mm_per_ms * speed
