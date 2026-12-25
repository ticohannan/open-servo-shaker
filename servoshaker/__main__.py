# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""python -m servoshaker plan | run | report: see servoshaker.bench."""

from __future__ import annotations

import argparse

from . import bench


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="servoshaker", description="Run a table of swings on the servo shaker and report how the arm followed.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "run"):
        p = sub.add_parser(name, help="show the table of swings" if name == "plan" else "run the table through the controller's port")
        p.add_argument("--amplitudes", type=float, nargs="+", default=list(bench.AMPLITUDES_DEG), metavar="DEG")
        p.add_argument("--frequencies", type=float, nargs="+", default=list(bench.FREQUENCIES_HZ), metavar="HZ")
        p.add_argument("--cycles", type=float, default=30.0, help="cycles per swing (at least 10 s, at most 60 s)")
        if name == "run":
            p.add_argument("--port", required=True, help="for example COM5 or /dev/ttyACM0")
            p.add_argument("--out", required=True, help="folder for the logs")
            p.add_argument("--slope", type=float, help="pulse width per degree in us, if measured")
            p.add_argument("--log-every", type=int, help="print every n-th pulse (the sketch starts with 3)")
    p = sub.add_parser("report", help="gain and lag of each swing in a folder of logs")
    p.add_argument("folder")
    p.add_argument("--counts-per-turn", type=int, default=4096, help="of the shaft sensor (4096 for an AS5600 over I2C)")
    p.add_argument("--sign", type=float, default=1.0, help="-1 if the sensor counts the other way")
    p.add_argument("--plot", metavar="FILE", help="also draw gain and lag against frequency (.svg or .png; needs matplotlib)")
    args = parser.parse_args(argv)

    if args.command == "report":
        rows = bench.summarise(args.folder, args.counts_per_turn, args.sign)
        print(bench.table(rows))
        if args.plot:
            bench.plot(rows, args.plot)
            print("wrote", args.plot)
        return 0
    plan = bench.default_plan(args.amplitudes, args.frequencies, cycles=args.cycles)
    if args.command == "plan":
        total = sum(s for _, _, s in plan)
        for a, f, s in plan:
            print(f"swing {a:g} {f:g} {s:g}")
        print(f"# {len(plan)} swings, {total / 60:.1f} minutes of swinging")
        return 0
    bench.run_plan(args.port, plan, args.out, slope_us_per_deg=args.slope, log_every=args.log_every)
    print(bench.table(bench.summarise(args.out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
