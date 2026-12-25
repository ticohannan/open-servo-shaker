# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""The controller's serial log: reading it from the port, and turning its text into arrays.

The sketch prints lines that start with ``#`` (what it is, what it was told, what it did) and, while it
swings, rows of ``k,cmd_deg,pulse_us,angle_raw``: ``k`` counts servo pulses since the controller
started, so time is k / update_hz on the controller's clock; ``angle_raw`` is the shaft sensor's
reading in counts, or -1 without one.
"""

from __future__ import annotations

import re

import numpy as np

_PAIR = re.compile(r"(\w+)=(\S+)")
_SWING = re.compile(r"#\s*swing\s+([-\d.]+)\s*deg\s+at\s+([-\d.]+)\s*Hz\s+for\s+([-\d.]+)\s*s")


def _value(text: str):
    try:
        return float(text) if re.search(r"[.eE]", text) else int(text)
    except ValueError:
        return text


def parse(text: str) -> dict:
    """The log as ``{"info": {...}, "swings": [...], "notes": [...]}``.

    ``info``: the sketch's first line (``board``, ``update_hz``, ``us_per_deg``, ``angle``, ...). Each
    swing: ``amplitude_deg``, ``frequency_hz``, ``seconds`` as the sketch confirmed them, ``k0``,
    ``k_done`` and ``ran_s`` (the pulse count at which it ended and the time it really ran; absent from a
    log cut short), and arrays ``k``, ``t_s`` (from the swing's first pulse), ``cmd_deg``, ``pulse_us``,
    ``angle_raw``.
    ``notes``: every other ``#`` line.
    """
    info, swings, notes, rows, current = {}, [], [], None, None

    def close():
        if current is not None:
            data = np.array(rows, dtype=float).reshape(-1, 4)
            k = data[:, 0].astype(np.int64)
            rate = float(info.get("update_hz", 0) or 0)
            current.update({"k": k, "t_s": (k - current["k0"]) / rate if rate else np.full(len(k), np.nan), "cmd_deg": data[:, 1],
                            "pulse_us": data[:, 2], "angle_raw": data[:, 3].astype(np.int64)})
            swings.append(current)

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            pairs = {key: _value(value.rstrip(",")) for key, value in _PAIR.findall(line)}
            started = _SWING.match(line)
            if "open-servo-shaker" in line:
                info = {**pairs, "version": (line.split("open-servo-shaker", 1)[1].split() or [""])[0]}
            elif started:
                close()
                rows = []
                current = {"amplitude_deg": float(started[1]), "frequency_hz": float(started[2]), "seconds": float(started[3]),
                           "k0": int(pairs.get("k0", 0)), "log_every": int(pairs.get("every", 1))}
            else:
                if current is not None and "k_done" not in current and re.match(r"#\s*done\b", line) and "k" in pairs:
                    current["k_done"] = int(pairs["k"])
                    rate = float(info.get("update_hz", 0) or 0)
                    current["ran_s"] = (current["k_done"] - current["k0"]) / rate if rate else float("nan")
                notes.append(line.lstrip("# "))
        elif current is not None and line[0].isdigit():
            parts = line.split(",")
            if len(parts) == 4:
                try:
                    rows.append([float(p) for p in parts])
                except ValueError:
                    pass                      # a line cut short when the port was opened or closed
    close()
    return {"info": info, "swings": swings, "notes": notes}


def angle_deg(angle_raw, counts_per_turn: int = 4096, sign: float = 1.0):
    """The shaft sensor's counts as degrees about their own mean, unwrapped across the sensor's zero.
    ``counts_per_turn``: 4096 for a 12-bit magnetic encoder over a full turn; for a potentiometer on an
    analog input use counts over its electrical travel, scaled to a turn (for example 1024 * 360 / 300
    for a 300 degree potentiometer on a 10-bit input). ``sign``: -1 if the sensor counts the other way.

    A reading of -1 is one the sensor did not answer: it comes back as NaN and the rest are unwrapped
    across it. A log in which every reading is -1 has no angle sensor and raises ValueError."""
    raw = np.asarray(angle_raw, dtype=float)
    ok = raw >= 0
    if not ok.any():
        raise ValueError("no angle sensor in this log (angle_raw is -1)")
    deg = np.full(raw.shape, np.nan)
    deg[ok] = sign * 360.0 * np.unwrap(raw[ok] * (2 * np.pi / counts_per_turn)) / (2 * np.pi)
    return deg - np.nanmean(deg)


def steady(swing: dict, cycles_off: float = 1.5) -> np.ndarray:
    """A mask over a swing's rows for the stretch at full amplitude: without the first and last
    ``cycles_off`` cycles (the amplitude grows over the first cycle and shrinks over the last)."""
    edge = cycles_off / swing["frequency_hz"]
    return (swing["t_s"] >= edge) & (swing["t_s"] <= swing["seconds"] - edge)


def capture(port: str, seconds: float, send: str | None = None, baud: int = 115200, ready_s: float = 4.0) -> str:
    """Open the controller's port, wait for its first line (an Arduino Mega restarts when its port is
    opened), send ``send`` (for example ``"swing 5 5 20\\n"``) and return what it prints in ``seconds``.
    Needs pyserial."""
    import time

    import serial

    with serial.Serial(port, baud, timeout=0.05) as link:
        text, until = "", time.monotonic() + ready_s
        while time.monotonic() < until and "open-servo-shaker" not in text:
            text += link.read(4096).decode("ascii", "replace")
        if send:
            link.write(send.encode("ascii"))
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            text += link.read(4096).decode("ascii", "replace")
    return text
