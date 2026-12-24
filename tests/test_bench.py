# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""A bench session against a stand-in for the controller's port."""
import pytest

from servoshaker import bench, practice
from servoshaker.__main__ import main


class FakePort:
    """Answers like the sketch: a first line when opened, a swing's rows for each swing command.
    The arm follows less well the faster it swings, and the sketch refuses what is too fast."""

    def __init__(self, angle=True):
        self.out = b"# open-servo-shaker 0.1 board=practice update_hz=299.9850 us_per_deg=11.111 angle=as5600 k=1 late=0\n"
        self.angle, self.sent, self.closed = angle, [], False

    def write(self, data):
        line = data.decode().strip()
        self.sent.append(line)
        words = line.split()
        if words[0] == "swing":
            a, f, s = map(float, words[1:])
            if 2 * 3.14159 * f * a > 300:
                self.out += b"# refused: too fast for the servo at its fastest point\n"
                return
            made = practice.make_swing(amplitude_deg=a, frequency_hz=f, seconds=s, follow=1 / (1 + (f / 12) ** 2) ** 0.5, lag_s=0.02)
            text = made["log"].split("\n", 1)[1]
            if not self.angle:
                text = "\n".join(",".join(row.split(",")[:3] + ["-1"]) if row[:1].isdigit() else row for row in text.splitlines()) + "\n"
            self.out += text.encode()
        else:
            self.out += f"# {line}\n".encode()

    def read(self, n):
        chunk, self.out = self.out[:n], self.out[n:]
        return chunk

    def close(self):
        self.closed = True


def test_default_plan_leaves_out_what_the_sketch_would_refuse():
    plan = bench.default_plan()
    assert (3.0, 10.0, 10.0) in plan and (5.0, 7.0, 10.0) in plan and (0.2, 0.2) not in [(a, f) for a, f, _ in plan]
    assert not any(a == 5.0 and f == 10.0 for a, f, _ in plan) and not any(a == 10.0 and f >= 5.0 for a, f, _ in plan)    # 314 deg/s
    assert (3.0, 0.2, 60.0) in plan and all(10.0 <= s <= 60.0 for _, _, s in plan)


def test_session_and_report(tmp_path):
    port, said = FakePort(), []
    plan = [(5.0, 1.0, 10.0), (5.0, 5.0, 10.0), (5.0, 12.0, 10.0)]            # the last is refused
    files = bench.run_plan("none", plan, tmp_path, slope_us_per_deg=10.4, log_every=3, pause_s=0, link=port, say=said.append)
    assert port.closed and port.sent[:2] == ["slope 10.4", "log 3"] and port.sent[2] == "swing 5 1 10"
    assert [f.name for f in files] == ["01_5deg_1hz.log", "02_5deg_5hz.log", "03_5deg_12hz.log"]
    assert said[-1].endswith("refused") and said[-2].endswith("done")
    rows = bench.summarise(tmp_path)
    assert [r["note"] for r in rows] == ["", "", "refused"] and (tmp_path / "summary.csv").read_text().count("\n") == 4
    assert rows[0]["gain"] == pytest.approx(0.9965, abs=0.005) and rows[1]["gain"] == pytest.approx(0.923, abs=0.005)      # falls with frequency
    assert rows[0]["lag_ms"] == pytest.approx(20.0, abs=0.5) and rows[1]["lag_ms"] == pytest.approx(20.0, abs=0.5)
    assert rows[1]["peak_rate_dps"] == pytest.approx(157.1, abs=0.1) and "refused" in bench.table(rows)
    assert main(["report", str(tmp_path)]) == 0


def test_logs_without_an_angle_sensor_and_a_silent_port(tmp_path):
    bench.run_plan("none", [(5.0, 5.0, 10.0)], tmp_path, pause_s=0, link=FakePort(angle=False), say=lambda _: None)
    (row,) = bench.summarise(tmp_path)
    assert row["note"] == "no angle sensor" and "gain" not in row and row["ran_s"] == pytest.approx(10.0, abs=0.01)

    class Silent(FakePort):
        def read(self, n):
            return b""

    bench_read = bench.time.monotonic
    ticks = iter(range(10_000))
    bench.time.monotonic = lambda: next(ticks)                # no real waiting
    try:
        with pytest.raises(RuntimeError):
            bench.run_plan("none", [(5.0, 5.0, 10.0)], tmp_path / "x", pause_s=0, link=Silent(), say=lambda _: None)
    finally:
        bench.time.monotonic = bench_read


def test_plan_command(capsys):
    assert main(["plan", "--amplitudes", "5", "--frequencies", "1", "5", "10"]) == 0
    printed = capsys.readouterr().out
    assert "swing 5 1 30" in printed and "swing 5 5 10" in printed and "swing 5 10" not in printed and "2 swings" in printed
