# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""A bench session: a table of swings, run one after another through the controller's serial port,
each one's log kept as it came, and a table of how the arm followed.

    python -m servoshaker plan                              # the table that would be run
    python -m servoshaker run --port COM5 --out runs/first  # run it; one .log per swing
    python -m servoshaker report runs/first                 # gain and lag from the shaft sensor

The report needs an angle sensor in the logs. Without one the logs still hold what a video needs
(``checks.camera_response``): each swing's frequency, amplitude and the time it ran.
"""

from __future__ import annotations

import csv
import time
from pathlib import Path

import numpy as np

from . import checks, log
from .kinematics import servo_limits

AMPLITUDES_DEG = (3.0, 5.0, 10.0)
FREQUENCIES_HZ = (0.2, 0.5, 1.0, 2.0, 3.0, 5.0, 7.0, 10.0)


def default_plan(amplitudes_deg=AMPLITUDES_DEG, frequencies_hz=FREQUENCIES_HZ, max_peak_dps: float = 300.0, cycles: float = 30.0,
                 min_s: float = 10.0, max_s: float = 60.0) -> list:
    """Swings as (amplitude_deg, frequency_hz, seconds), slowest first within each amplitude, smallest
    amplitude first. Swings the sketch would refuse for speed (2 pi f A above ``max_peak_dps``) are left
    out. Each runs ``cycles`` cycles, but at least ``min_s`` and at most ``max_s`` seconds."""
    plan = []
    for a in amplitudes_deg:
        for f in frequencies_hz:
            if servo_limits(a, f)["peak_rate_dps"] <= max_peak_dps:
                plan.append((float(a), float(f), float(min(max(cycles / f, min_s), max_s))))
    return plan


def _open(port: str, baud: int):
    import serial

    return serial.Serial(port, baud, timeout=0.05)


def run_plan(port: str, plan, out_dir, baud: int = 115200, slope_us_per_deg: float | None = None, log_every: int | None = None,
             pause_s: float = 2.0, link=None, say=print) -> list:
    """Run every swing of ``plan`` and write ``NN_<amplitude>deg_<frequency>hz.log`` into ``out_dir``:
    the sketch's first line, then everything it printed for that swing. Returns the files written.

    The port is opened once (an Arduino Mega restarts when it is opened, and the servo goes to the
    centre). ``slope_us_per_deg`` and ``log_every`` are sent first when given. A swing the sketch
    refuses is noted in its file and the session goes on. Ctrl-C sends ``stop`` before leaving.
    ``link``: an already open port-like object (``read``, ``write``, ``close``), for tests.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    link = link or _open(port, baud)
    files = []

    def read_until(marks, seconds):
        text, until = "", time.monotonic() + seconds
        while time.monotonic() < until and not any(m in text for m in marks):
            text += link.read(4096).decode("ascii", "replace")
        return text

    try:
        first = read_until(["open-servo-shaker"], 5.0)
        first += read_until(["\n"], 0.5) if not first.endswith("\n") else ""
        info = next((line for line in first.splitlines() if "open-servo-shaker" in line), "")
        if not info:
            raise RuntimeError("the controller did not answer: wrong port, or another program holds it")
        say(info)
        for command in ([f"slope {slope_us_per_deg:g}"] if slope_us_per_deg else []) + ([f"log {int(log_every)}"] if log_every else []):
            link.write((command + "\n").encode("ascii"))
            say(read_until(["\n"], 1.0).strip())
        for n, (amplitude, hz, seconds) in enumerate(plan, 1):
            link.write(f"swing {amplitude:g} {hz:g} {seconds:g}\n".encode("ascii"))
            text = read_until(["# done", "# refused"], seconds + 3.0 / hz + 5.0)
            text += read_until(["\n"], 0.5) if not text.endswith("\n") else ""
            path = out_dir / f"{n:02d}_{amplitude:g}deg_{hz:g}hz.log"
            path.write_text(info + "\n" + text, encoding="ascii", errors="replace")
            files.append(path)
            ended = "refused" if "# refused" in text else "done" if "# done" in text else "NO END SEEN"
            say(f"{n:2d}/{len(plan)}  {amplitude:g} deg at {hz:g} Hz for {seconds:g} s: {ended}")
            time.sleep(pause_s)
    except KeyboardInterrupt:
        link.write(b"stop\n")
        say("stopped")
    finally:
        link.close()
    return files


def summarise(out_dir, counts_per_turn: int = 4096, sign: float = 1.0) -> list:
    """One row per swing in ``out_dir``: what was asked, the frequency made, and, where the log has a
    shaft sensor's readings, ``gain``, ``lag_ms``, ``lag_deg``, ``third_order`` and ``residual_deg``
    (``checks.response`` over the stretch at full amplitude) and ``missed``, the number of readings the
    sensor did not answer in that stretch, and ``filter``, the angle sensor's filter setting as the log's
    first line gives it (lags measured with different settings differ by the filter's own delay). Also written as ``summary.csv`` there."""
    out_dir = Path(out_dir)
    rows = []
    for path in sorted(out_dir.glob("*.log")):
        parsed = log.parse(path.read_text(encoding="ascii", errors="replace"))
        refused = any(note.startswith("refused") for note in parsed["notes"])
        for swing in parsed["swings"] or ([None] if refused else []):
            row = {"file": path.name, "note": "refused" if swing is None else "", "filter": parsed["info"].get("filter", "")}
            if swing is not None:
                row.update({"amplitude_deg": swing["amplitude_deg"], "frequency_hz": swing["frequency_hz"], "ran_s": swing.get("ran_s", float("nan")),
                            "peak_rate_dps": servo_limits(swing["amplitude_deg"], swing["frequency_hz"])["peak_rate_dps"]})
                keep = log.steady(swing)
                if "k_done" not in swing:
                    row["note"] = "cut short"
                elif keep.sum() < 16:
                    row["note"] = "too short to fit"
                elif (swing["angle_raw"] < 0).all():
                    row["note"] = "no angle sensor"
                else:
                    row["missed"] = int((swing["angle_raw"][keep] < 0).sum())       # readings the sensor did not answer
                    if row["missed"] > 0.2 * keep.sum():
                        row["note"] = "too many missed readings"
                    else:
                        got = checks.response(swing["t_s"][keep], swing["cmd_deg"][keep],
                                              log.angle_deg(swing["angle_raw"][keep], counts_per_turn, sign), swing["frequency_hz"])
                        row.update({k: got[k] for k in ("gain", "lag_ms", "lag_deg", "third_order", "residual_deg")})
                        row["note"] = f"{row['missed']} missed" if row["missed"] else ""
            rows.append(row)
    columns = ["file", "amplitude_deg", "frequency_hz", "ran_s", "peak_rate_dps", "gain", "lag_ms", "lag_deg", "third_order", "residual_deg", "missed", "filter", "note"]
    with open(out_dir / "summary.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def table(rows) -> str:
    """The rows of ``summarise`` as text."""
    def cell(row, key, form):
        value = row.get(key)
        return form.format(value) if isinstance(value, (int, float)) and not np.isnan(value) else "-"

    lines = [f"{'deg':>5} {'Hz':>7} {'deg/s':>6} {'gain':>6} {'lag ms':>7} {'lag deg':>8} {'3rd':>6} {'resid deg':>9}  note"]
    for r in rows:
        lines.append(f"{cell(r, 'amplitude_deg', '{:.1f}'):>5} {cell(r, 'frequency_hz', '{:.3f}'):>7} {cell(r, 'peak_rate_dps', '{:.0f}'):>6} "
                     f"{cell(r, 'gain', '{:.3f}'):>6} {cell(r, 'lag_ms', '{:.1f}'):>7} {cell(r, 'lag_deg', '{:.1f}'):>8} "
                     f"{cell(r, 'third_order', '{:.3f}'):>6} {cell(r, 'residual_deg', '{:.3f}'):>9}  {r.get('note', '')}")
    return "\n".join(lines)


def plot(rows, path, title: str = "How the arm followed the command") -> None:
    """The rows of ``summarise`` as two panels against frequency, gain above and lag below, one line per
    amplitude. Written to ``path`` (.svg or .png). Needs matplotlib."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    good = [r for r in rows if isinstance(r.get("gain"), float) and not np.isnan(r["gain"])]
    if not good:
        raise ValueError("no swing in these rows has a gain: no angle sensor, or nothing ran to its end")
    ink, muted, grid = "#191919", "#666666", "#e4e4e4"
    colours = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
    amplitudes = sorted({r["amplitude_deg"] for r in good})
    if len(amplitudes) > len(colours):
        raise ValueError(f"more than {len(colours)} amplitudes: plot them in groups")
    fig, axes = plt.subplots(2, 1, figsize=(7.6, 6.4), sharex=True)
    for ax, key, label in ((axes[0], "gain", "Gain: measured swing / commanded"), (axes[1], "lag_ms", "Lag behind the command (ms)")):
        for colour, amplitude in zip(colours, amplitudes):
            pts = sorted((r["frequency_hz"], r[key]) for r in good if r["amplitude_deg"] == amplitude)
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "-o", color=colour, linewidth=2, markersize=6, markeredgecolor="white", markeredgewidth=1.2,
                    label=f"±{amplitude:g}°")
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.set_ylabel(label, color=muted)
        ax.grid(True, which="major", color=grid, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=muted, length=0)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(grid)
    axes[0].axhline(1.0, color=muted, linewidth=1, linestyle=(0, (4, 3)))
    axes[0].legend(frameon=False, fontsize=9, title="Commanded swing", title_fontsize=9)
    axes[1].set_xlabel("Swing frequency (Hz)", color=muted)
    axes[0].set_title(title, loc="left", fontsize=11.5, color=ink)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
