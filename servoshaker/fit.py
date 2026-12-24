# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Fits used by the checks: sines at a known frequency, the frequency itself, a circle, a time offset."""

from __future__ import annotations

import numpy as np


def harmonics(t, x, frequency_hz: float, orders=(1, 2, 3)) -> dict:
    """Least-squares fit of a mean and of sines at multiples of ``frequency_hz`` to ``x`` (n,) or (n, channels).

    Returns ``mean``, ``amplitude`` and ``phase_rad`` (each amplitude and phase shaped (orders, channels);
    the fitted part of order k is amplitude * sin(2 pi k f t + phase)) and ``residual_rms``.
    """
    t = np.asarray(t, dtype=float)
    x = np.asarray(x, dtype=float)
    x = x[:, None] if x.ndim == 1 else x
    columns = [np.ones_like(t)]
    for k in orders:
        columns += [np.sin(2 * np.pi * k * frequency_hz * t), np.cos(2 * np.pi * k * frequency_hz * t)]
    design = np.stack(columns, axis=1)
    coef, *_ = np.linalg.lstsq(design, x, rcond=None)
    s, c = coef[1::2], coef[2::2]
    return {"mean": coef[0], "amplitude": np.hypot(s, c), "phase_rad": np.arctan2(c, s), "orders": list(orders),
            "residual_rms": np.sqrt(((x - design @ coef) ** 2).mean(axis=0))}


def find_frequency(t, x, guess_hz: float, span: float = 0.1, steps: int = 201) -> float:
    """The frequency near ``guess_hz`` (within ±``span`` as a share) at which a sine fits ``x`` best."""
    t, x = np.asarray(t, dtype=float), np.asarray(x, dtype=float)
    x = x - x.mean()
    best = (0.0, guess_hz)
    for _ in range(2):                       # a coarse pass, then a fine one around its best
        for f in np.linspace(best[1] * (1 - span), best[1] * (1 + span), steps):
            power = np.abs(np.exp(-2j * np.pi * f * t) @ x)
            if power > best[0]:
                best = (power, f)
        span /= steps / 4
    return float(best[1])


def fit_circle(x, y) -> tuple[float, float, float]:
    """Centre and radius of the circle through points (algebraic least squares)."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    a = np.stack([2 * x, 2 * y, np.ones_like(x)], axis=1)
    (cx, cy, c), *_ = np.linalg.lstsq(a, x * x + y * y, rcond=None)
    return float(cx), float(cy), float(np.sqrt(max(c + cx * cx + cy * cy, 0.0)))


def time_offset_ms(phase_a_rad: float, phase_b_rad: float, frequency_hz: float) -> float:
    """How much later A saw the same swing than B, from the two fitted phases (both counted from the same
    instant). Good to a small share of a cycle, and blind to whole cycles: only for clocks already known
    to agree within half a period."""
    diff = (phase_b_rad - phase_a_rad + np.pi) % (2 * np.pi) - np.pi
    return float(diff / (2 * np.pi * frequency_hz) * 1000.0)


def flash_edges(t, brightness, gap_s: float = 0.5) -> list:
    """The times at which a light came on, from its brightness in each frame of a video (the mean of
    the pixels around the sync LED).

    The first frame that is brighter than dark caught the light for part of its exposure; how bright it
    is against a fully lit frame says for what share, and the light is placed that share of a frame
    period before the frame's time. This is exact for a camera that exposes for the whole frame period
    and stamps a frame at the end of its exposure; a shorter exposure or another stamp moves the answer
    by up to one frame period, which is the uncertainty to carry. Flashes closer than ``gap_s`` to the
    one before are dropped."""
    t, b = np.asarray(t, dtype=float), np.asarray(brightness, dtype=float)
    if len(t) < 4 or np.ptp(b) <= 0:
        return []
    low, high = np.percentile(b, 10), np.percentile(b, 99.5)
    if high - low < 6 * np.std(b[b <= np.percentile(b, 50)]) or high <= low:
        return []
    level = (b - low) / (high - low)
    out = []
    for i in np.flatnonzero((level[:-1] < 0.15) & (level[1:] >= 0.15)) + 1:
        # this frame's share of light, plus the frame before when that one caught the very start
        share = float(np.clip(level[i], 0.0, 1.0) + np.clip(level[i - 1], 0.0, 1.0))
        at = float(t[i] - share * (t[i] - t[i - 1]))
        if not out or at - out[-1] >= gap_s:
            out.append(at)
    return out
