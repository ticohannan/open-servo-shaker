# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""Writes docs/arm-analysis.md and its plots: stiffness, deflection, stress and strain of the arms.

    python tools/arm_analysis.py

The arms come from ARM_VARIANTS in cad/design.py and the materials from servoshaker.boom. Beam
formulas for a solid rectangular bar clamped at the shaft with the load as a point mass at its end.
Needs matplotlib. Run it (or tools/build_docs.py) after changing an arm or adding a variant.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cad"))

import design  # noqa: E402
from servoshaker import boom as B  # noqa: E402

G = 9.80665
TIP_KG = 0.030            # assumed: sensor, adapter plate, screws and the moving part of the cable
STALL_NM = {"5 V": 29 * G / 100, "7.4 V": 35 * G / 100}   # documented: DS3235 sheet, 29 and 35 kg-cm
PUSH_N = 10.0             # assumed: a careless push on the tip along the shaft
HOLE_FACTOR = 3.0         # assumed: stress raised at a hole, the usual first allowance
DEFAULT = "PLA, printed solid"
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]

CASES = [
    ("goal", "Goal swing, ±5° at 5 Hz", "along the swing"),
    ("top", "Top of the range, ±3° at 10 Hz", "along the swing"),
    ("limit", "Fastest the sketch accepts: 300 °/s at 30 Hz (±1.6°)", "along the swing"),
    ("stall", "Arm blocked, servo at stall on 5 V (29 kg·cm)", "along the swing"),
    ("sag", "Its own weight and the sensor's, shaft upright", "along the shaft"),
    ("push", "A 10 N push on the tip along the shaft", "along the shaft"),
]


def case(key: str, length: float, along: float, across: float, material: str, tip: float = TIP_KG) -> dict:
    """Stress (Pa) at the shaft, tip deflection (m), strain and margin for one load case. Sizes in metres."""
    m = B.MATERIALS[material]
    beam = B.boom(length, along, across, material, tip)
    i_swing, i_shaft = across * along**3 / 12, along * across**3 / 12
    if key in ("goal", "top", "limit"):
        amplitude, hz = {"goal": (5.0, 5.0), "top": (3.0, 10.0), "limit": (np.degrees(np.radians(300.0) / (2 * np.pi * 30.0)), 30.0)}[key]
        load = B.swing_load(length, along, across, material, tip, amplitude, hz)
        ratio = hz / beam["bending_hz"]
        grow = 1.0 / (1.0 - ratio**2) if ratio < 0.95 else float("nan")       # the arm near its own frequency
        stress, flex = load["stress_pa"] * grow, load["tip_flex_m"] * grow
    elif key == "stall":
        torque = STALL_NM["5 V"]
        stress, flex = torque * (along / 2) / i_swing, torque * length**2 / (3 * m["e_pa"] * i_swing)
    elif key == "sag":
        w_tip, w_beam = tip * G, beam["mass_kg"] * G
        stress = (w_tip * length + w_beam * length / 2) * (across / 2) / i_shaft
        flex = (w_tip / 3 + w_beam / 8) * length**3 / (m["e_pa"] * i_shaft)
    else:
        stress, flex = PUSH_N * length * (across / 2) / i_shaft, PUSH_N * length**3 / (3 * m["e_pa"] * i_shaft)
    return {"stress_pa": float(stress), "flex_m": float(flex), "strain": float(stress / m["e_pa"]), "margin": float(m["strength_pa"] / stress),
            "flex_deg": float(np.degrees(flex / length))}


def _axes(ax, xlabel: str, ylabel: str) -> None:
    ax.set_xlabel(xlabel, color=MUTED)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(True, which="major", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, length=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)


def plots(out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "none", "svg.hashsalt": "open-servo-shaker", "text.color": INK})
    plain = FuncFormatter(lambda v, _: f"{v:g}")
    lengths = np.linspace(0.04, 0.30, 131)
    drawn = [v for v in design.ARM_VARIANTS if v["status"] == "drawn"]
    along, across = drawn[0]["along"] / 1000, drawn[0]["across"] / 1000
    section = f"{drawn[0]['along']:g} × {drawn[0]['across']:g} mm"

    # 1. first bending frequency against length, by material, in both directions
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.2), sharey=True)
    for ax, key, title in ((axs[0], "bending_hz", "Bending along the swing"), (axs[1], "bending_hz_across", "Bending along the shaft")):
        for colour, material in zip(SERIES, B.MATERIALS):
            hz = [B.boom(x, along, across, material, TIP_KG)[key] for x in lengths]
            ax.plot(lengths * 1000, hz, color=colour, linewidth=2, label=material)
            short = material.split(",")[0].split(" ")[0]
            ax.annotate(short, (lengths[-1] * 1000, hz[-1]), xytext=(4, {"PLA": 5, "PETG": -5}.get(short, 0)), textcoords="offset points", va="center", fontsize=9, color=INK)
        ax.axhline(100, color=MUTED, linewidth=1, linestyle=(0, (4, 3)), label="100 Hz: wanted for a 10 Hz swing")
        for v in drawn:
            hz = B.boom(v["length"] / 1000, along, across, v["material"], TIP_KG)[key]
            ax.plot([v["length"]], [hz], "o", color=SERIES[1], markersize=7, markeredgecolor="white", markeredgewidth=1.5, zorder=5)
            ax.annotate(f"{v['name']}: {hz:.0f} Hz", (v["length"], hz), xytext=(8, 6), textcoords="offset points", fontsize=8.5, color=INK)
        ax.set_yscale("log")
        ax.yaxis.set_major_formatter(plain)
        ax.set_xlim(40, 330)
        ax.set_title(title, fontsize=10.5, loc="left", color=INK)
        _axes(ax, "Length, shaft to sensor (mm)", "First bending frequency (Hz)" if ax is axs[0] else "")
    axs[0].legend(frameon=False, fontsize=9, loc="lower left")
    fig.suptitle(f"How high the arm rings: a solid {section} bar with 30 g at its tip", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout()
    fig.savefig(out / "arm_frequency.svg")
    plt.close(fig)

    # 2 and 3. deflection and stress against length for each load case, default material
    for name, field, scale, ylabel, title in (
            ("arm_deflection", "flex_m", 1000.0, "Tip deflection (mm)", f"How far the tip bends: {DEFAULT}, {section}"),
            ("arm_stress", "stress_pa", 1e-6, "Stress at the shaft (MPa)", f"How hard each load case bends the arm: {DEFAULT}, {section}")):
        fig, ax = plt.subplots(figsize=(9.6, 4.6))
        for colour, (key, label, _) in zip(SERIES, CASES):
            y = np.array([case(key, x, along, across, DEFAULT)[field] * scale for x in lengths])
            ax.plot(lengths * 1000, y, color=colour, linewidth=2, label=label)
        if field == "stress_pa":
            strength = B.MATERIALS[DEFAULT]["strength_pa"] / 1e6
            for level, text in ((strength, f"strength taken for {DEFAULT}: {strength:g} MPa"), (strength / HOLE_FACTOR, f"a third of it: allowance for the holes at the horn")):
                ax.axhline(level, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
                ax.annotate(text, (298, level), xytext=(0, 4 if level == strength else -11), textcoords="offset points", fontsize=8.5, color=MUTED, ha="right")
        ax.set_yscale("log")
        ax.yaxis.set_major_formatter(plain)
        ax.set_xlim(40, 300)
        for v in drawn:
            ax.axvline(v["length"], color=GRID, linewidth=1)
            ax.annotate(v["name"], (v["length"], ax.get_ylim()[0]), xytext=(3, 4), textcoords="offset points", fontsize=8.5, color=MUTED)
        ax.set_title(title, fontsize=11.5, loc="left", color=INK)
        _axes(ax, "Length, shaft to sensor (mm)", ylabel)
        ax.legend(frameon=False, fontsize=8.5, loc="center left", bbox_to_anchor=(1.01, 0.5))
        fig.tight_layout()
        fig.savefig(out / f"{name}.svg")
        plt.close(fig)


def _n(x: float, digits: int = 2) -> str:
    return "n/a" if not np.isfinite(x) else f"{x:.{digits}g}" if abs(x) < 100 else f"{x:.0f}"


def page() -> str:
    drawn = [v for v in design.ARM_VARIANTS if v["status"] == "drawn"]
    rows = ["# The arm: stiffness, deflection, stress",
            "",
            "How high each arm rings, how far its tip bends and how hard it is stressed, for the arms that are drawn and for the alternatives set beside them. "
            "This page and its plots are written by `tools/arm_analysis.py` from the arm table in `cad/design.py` and the materials in `servoshaker/boom.py`: "
            "when an arm changes or a variant is added, the page is made again and the repository's checks fail until it has been.",
            "",
            "**Everything here is *calculated* from beam formulas with *assumed* handbook material values. Nothing has been printed or measured.** "
            "The formulas take a solid rectangular bar clamped at the shaft with the load as a point mass at its end. A real printed arm with holes, a pad and a "
            "bolted horn is softer and weaker than that; a tap test with the sensor mounted gives the real first frequency.",
            "",
            "## 1. What is taken as given",
            "",
            "| Material | Stiffness E | Density | Strength | Label |",
            "| --- | --- | --- | --- | --- |"]
    for name, m in B.MATERIALS.items():
        rows.append(f"| {name}{' (the default)' if name == DEFAULT else ''} | {m['e_pa'] / 1e9:g} GPa | {m['density']:g} kg/m³ | {m['strength_pa'] / 1e6:g} MPa | *assumed*, handbook |")
    rows += ["",
             "Printed plastic depends on the print: direction of the lines, infill, temperature. An arm printed flat has its lines along its length, the strong way for every case below. "
             "Between layers it can be half as strong.",
             "",
             "| Also taken as given | Value | Label |",
             "| --- | --- | --- |",
             f"| Mass at the tip: sensor, adapter plate, screws, moving part of the cable | {TIP_KG * 1000:g} g | *assumed*; weigh it |",
             f"| Servo's stall torque | {STALL_NM['5 V']:.2f} N·m at 5 V (29 kg·cm), {STALL_NM['7.4 V']:.2f} N·m at 7.4 V (35 kg·cm) | *documented*: DS3235 data sheet |",
             f"| A push on the tip | {PUSH_N:g} N | *assumed* |",
             f"| Stress raised at a hole | × {HOLE_FACTOR:g} | *assumed*: the usual first allowance. Not in the stresses below; compare margins with it |",
             "| Section | The bar only; the tip's pad, the magnet's boss and the horn's holes are left out | |",
             "",
             "## 2. Load cases",
             "",
             "| Case | Bends the arm | Where it comes from |",
             "| --- | --- | --- |",
             "| Goal swing, ±5° at 5 Hz | Along the swing | The arm's own acceleration at each turning point |",
             "| Top of the range, ±3° at 10 Hz | Along the swing | The same |",
             "| Fastest the sketch accepts, 300 °/s at 30 Hz | Along the swing | The same, at the firmware's limits; close to some arms' own frequency, where the bending grows |",
             "| Arm blocked, servo at stall | Along the swing | The arm held or run into something while the servo pushes with all it has. **The case that sets strength** |",
             "| Own weight, shaft upright | Along the shaft, the thin way | Gravity on sensor and arm |",
             "| A 10 N push on the tip | Along the shaft, the thin way | Handling |",
             "",
             "For the three swings the static bending is multiplied by 1 / (1 − (f / f₁)²), f₁ being the arm's first bending frequency: near f₁ the arm rings and the static estimate no longer holds.",
             "",
             "## 3. How high the arm rings",
             "",
             "![First bending frequency against length for PLA, PETG and aluminium, along the swing and along the shaft](img/arm_frequency.svg)",
             "",
             "The arm is stiff along the swing and soft along the shaft: the thin direction rings three times lower. A swing does not drive that direction directly, but the servo's own vibration and any tilt of the stand do.",
             "",
             "## 4. How far the tip bends",
             "",
             "![Tip deflection against length for each load case](img/arm_deflection.svg)",
             "",
             "Seen from the shaft, tip deflection along the swing is an error in the angle that a shaft encoder reports for the sensor. The table in section 6 gives it in degrees.",
             "",
             "## 5. How hard the arm is stressed",
             "",
             "![Stress at the shaft against length for each load case](img/arm_stress.svg)",
             "",
             "Swinging barely loads the arm. The stall case does not depend on length: the servo's torque is the bending moment at the shaft whatever the arm. The push on the tip grows with length and is what a long thin arm has to fear.",
             "",
             "## 6. Every arm, every case",
             ""]
    for v in design.ARM_VARIANTS:
        length, along, across = v["length"] / 1000, v["along"] / 1000, v["across"] / 1000
        beam = B.boom(length, along, across, v["material"], TIP_KG)
        tag = "drawn: " + f"[`cad/specs/{v['spec']}.json`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/specs/{v['spec']}.json), [turn it](viewer/?part={v['spec']})" if v["status"] == "drawn" else "alternative, not drawn"
        rows += [f"### {v['name']}",
                 "",
                 f"{v['length']:g} mm, {v['along']:g} × {v['across']:g} mm, {v['material']} ({tag}). Bar's mass {beam['mass_kg'] * 1000:.0f} g. "
                 f"Rings first at **{beam['bending_hz']:.0f} Hz** along the swing and {beam['bending_hz_across']:.0f} Hz along the shaft.",
                 "",
                 "| Case | Stress | Strain | Strength / stress | Tip bends | As an angle |",
                 "| --- | --- | --- | --- | --- | --- |"]
        for key, label, _ in CASES:
            c = case(key, length, along, across, v["material"])
            rows.append(f"| {label} | {_n(c['stress_pa'] / 1e6)} MPa | {_n(c['strain'] * 100)} % | {_n(c['margin'])} | {_n(c['flex_m'] * 1000)} mm | {_n(c['flex_deg'])}° |")
        rows.append("")
    rows += ["## 7. Reading it",
             ""]
    d100 = next(v for v in drawn if v["length"] == 100.0) if any(v["length"] == 100.0 for v in drawn) else drawn[0]
    L, a, t = d100["length"] / 1000, d100["along"] / 1000, d100["across"] / 1000
    stall, push, goal = (case(k, L, a, t, d100["material"]) for k in ("stall", "push", "goal"))
    hz = B.boom(L, a, t, d100["material"], TIP_KG)["bending_hz"]
    rows += [f"- **The {d100['length']:g} mm arm as drawn** rings at {hz:.0f} Hz, above the 100 Hz wanted. At the goal swing its tip bends {goal['flex_m'] * 1e6:.0f} µm, "
             f"{goal['flex_deg']:.3f}° seen from the shaft: far below the encoder's 0.088° step.",
             f"- **Strength is set by the stall case**: {stall['stress_pa'] / 1e6:.1f} MPa, {stall['margin']:.1f} times under the strength taken, and {stall['margin'] / HOLE_FACTOR:.1f} times under it "
             f"with the allowance for holes. The strength of a printed part is a guess until one has been broken: do not let the arm run into a stop, and look the arm over after it has been blocked.",
             f"- **A {PUSH_N:g} N push on the tip** stresses the thin direction about as much ({push['stress_pa'] / 1e6:.1f} MPa) and bends the tip {push['flex_m'] * 1000:.1f} mm.",
             "- **Longer arms need a deeper section or metal.** The frequency falls with length to the power 1.5 for a given tip mass; the tables show which alternatives stay above 100 Hz.",
             "- **Not covered:** the horn's screws and the plastic around them, fatigue over many swings, creep of a loaded printed part, heat from the servo, and the thin direction's response to the servo's own vibration.",
             ""]
    rows += fe_section()
    return "\n".join(rows)


def fe_summaries() -> list:
    """Each finite-element study under cad/sim/ as a short summary.json beside its study.json.

    A study is run with CalculiX through the kit (cad/README.md); the run leaves results_ccx.json, which
    is large and names local paths, so only the summary is kept. The summary records which part spec it
    was run on, and the page says so when the part has changed since."""
    import hashlib
    import json
    out = []
    for study_file in sorted((ROOT / "cad" / "sim").glob("*/study.json")):
        study = json.loads(study_file.read_text(encoding="utf-8"))
        spec = (study_file.parent / study["part"]["spec"]).resolve()
        spec_hash = hashlib.sha256(spec.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16]
        results, summary_file = study_file.parent / "results_ccx.json", study_file.parent / "summary.json"
        if results.exists():
            got = json.loads(results.read_text(encoding="utf-8"))
            cases = {}
            for sid, s in got["studies"].items():
                cases[sid] = [{"size_mm": level["size_mm"], "elements": level["elements"],
                               "regions": {name: {"von_mises_max_mpa": round(r["von_mises_mpa"]["max"], 3), "von_mises_p99_mpa": round(r["von_mises_mpa"]["p99"], 3),
                                                  "disp_mean_mm": round(r["disp_mm"]["mean"], 4), "disp_max_mm": round(r["disp_mm"]["max"], 4)}
                                           for name, r in level["regions"].items()}} for level in s["ladder"] if level.get("run") == "ok"]
            fresh = {"study": study["name"], "part": spec.name, "part_hash": spec_hash, "solver": got.get("solver"), "element": "C3D10", "cases": cases}
            old = json.loads(summary_file.read_text(encoding="utf-8")) if summary_file.exists() else None
            # only straight after a run: results older than the part's spec belong to an earlier part
            if old != fresh and results.stat().st_mtime >= spec.stat().st_mtime:
                summary_file.write_text(json.dumps(fresh, indent=1) + "\n", encoding="utf-8")
        if summary_file.exists():
            summary = json.loads(summary_file.read_text(encoding="utf-8"))
            out.append({"study": study, "summary": summary, "current": summary["part_hash"] == spec_hash, "folder": study_file.parent.name})
    return out


def fe_section() -> list:
    rows = ["## 8. Finite-element check at the horn's holes", ""]
    found = fe_summaries()
    if not found:
        return rows + ["No study has been run.", ""]
    for f in found:
        study, summary = f["study"], f["summary"]
        material = study["material"]["custom"]
        rows += [f"### {study['name']}", "",
                 f"{study['brief']['question']}", "",
                 f"*Simulated*: CalculiX, second-order tetrahedra, on the solid of `cad/specs/{summary['part']}`, linear and isotropic with E = {material['e_mpa'] / 1000:g} GPa "
                 f"and Poisson's ratio {material['nu']:g} (*assumed*). The arm is held rigidly at the walls of the four horn holes below their counterbores, which is harsher than screws and a clamped face. "
                 f"Study: [`cad/sim/{f['folder']}/study.json`](https://github.com/ticohannan/open-servo-shaker/blob/main/cad/sim/{f['folder']}/study.json).", ""]
        if not f["current"]:
            rows += ["**The arm has changed since this study was run: the numbers below belong to the earlier arm. Run the study again.**", ""]
        rows += ["| Case | Mesh size | Elements | Peak stress at the holes | Peak stress on the outer faces | Tip moves |", "| --- | --- | --- | --- | --- | --- |"]
        for sid, levels in summary["cases"].items():
            note = study["load_cases"][sid]["loads"][0]
            for level in levels:
                r = level["regions"]
                rows.append(f"| {sid}: {note['n']:g} N on the tip's end face | {level['size_mm']:g} mm | {level['elements']} | {r['horn_holes']['von_mises_max_mpa']:.1f} MPa | "
                            f"{r['skin']['von_mises_max_mpa']:.1f} MPa | {r['tip_end']['disp_mean_mm']:.2f} mm |")
        rows.append("")
        strength = material.get("yield_mpa")
        last = {sid: levels[-1]["regions"] for sid, levels in summary["cases"].items() if levels}
        if strength and last:
            parts = [f"{sid}: {r['horn_holes']['von_mises_max_mpa']:.1f} MPa, {strength / r['horn_holes']['von_mises_max_mpa']:.1f} times under the {strength:g} MPa taken" for sid, r in last.items()]
            moved = max(abs(levels[-1]["regions"]["horn_holes"]["von_mises_max_mpa"] / levels[-2]["regions"]["horn_holes"]["von_mises_max_mpa"] - 1)
                        for levels in summary["cases"].values() if len(levels) > 1)
            settled = ("The peak changes little between the last two meshes, so it is a property of the model and not of the mesh. " if moved < 0.05 else
                       f"The peak is still rising with a finer mesh (by up to {moved * 100:.0f} % at the last step): it sits on the edge of a rigidly held wall, "
                       "where this model has a sharp corner and no settled value. Read it as the order of the stress there, not as a number. ")
            rows += ["At the finest mesh the peak at the holes is " + "; ".join(parts) + ". " + settled +
                     "Set these beside the beam stresses of section 6 for the same arm: the ratio is what the holes add, in place of the factor of " + f"{HOLE_FACTOR:g}" + " allowed there. "
                     "The loads act on the tip's end face, 16 mm beyond the sensor's place, so the force for the stall case is the stall torque over that longer arm.", "",
                     "Not in this model: the layers of a printed part, the screws and the horn's face, the magnet's boss as a notch, and anything that changes with time.", ""]
    return rows


def main() -> None:
    out = ROOT / "docs" / "img"
    out.mkdir(parents=True, exist_ok=True)
    plots(out)
    (ROOT / "docs" / "arm-analysis.md").write_text(page(), encoding="utf-8")
    print("wrote docs/arm-analysis.md and 3 plots")


if __name__ == "__main__":
    main()
