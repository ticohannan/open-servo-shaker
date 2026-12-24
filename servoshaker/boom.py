# Copyright (c) 2026, Tico Hannan. BSD 3-Clause License, see LICENSE.
"""The arm as a beam: will it ring inside the test range, and how hard does the swing bend it?

A straight arm of rectangular section, clamped at the horn, with the sensor as a point mass at its
end. These are first estimates from beam formulas, for choosing a section and a length; a printed
part with holes, infill and a clamp is softer than the formula's solid bar, and its real first
frequency comes from a tap test (the sensor on the arm records it) or a finite element model.
"""

from __future__ import annotations

import numpy as np

from .kinematics import G

# Stiffness (Pa), density (kg/m³) and strength (Pa). All *assumed*: typical handbook values. Printed
# plastic depends on the print (direction, infill, temperature) and can be well below these.
MATERIALS = {
    "aluminium 6061-T6": {"e_pa": 68.9e9, "density": 2700.0, "strength_pa": 276e6},
    "PLA, printed solid": {"e_pa": 3.0e9, "density": 1240.0, "strength_pa": 40e6},
    "PETG, printed solid": {"e_pa": 2.0e9, "density": 1270.0, "strength_pa": 40e6},
}


def boom(length_m: float, along_swing_m: float, across_m: float, material: str | dict, tip_mass_kg: float) -> dict:
    """A beam's numbers. ``along_swing_m``: the section's size in the direction the arm swings (the
    stiff direction should be this one); ``across_m``: its size along the shaft. ``material``: a name
    from ``MATERIALS`` or a dict with ``e_pa`` and ``density``.

    Returns ``mass_kg``, ``inertia_kgm2`` about the shaft (beam and tip mass), ``bending_hz`` (first
    bending frequency in the swing's direction, clamped at the horn: Rayleigh's estimate, the tip mass
    plus 33/140 of the beam's on a spring of 3EI/L³) and ``bending_hz_across`` (the same along the shaft).
    """
    m = MATERIALS[material] if isinstance(material, str) else material
    mass = m["density"] * length_m * along_swing_m * across_m

    def first(stiff, thin):
        second_moment = thin * stiff**3 / 12.0
        return float(np.sqrt(3 * m["e_pa"] * second_moment / (length_m**3 * (tip_mass_kg + 33.0 / 140.0 * mass))) / (2 * np.pi))

    return {"mass_kg": float(mass), "inertia_kgm2": float(tip_mass_kg * length_m**2 + mass * length_m**2 / 3.0),
            "bending_hz": first(along_swing_m, across_m), "bending_hz_across": first(across_m, along_swing_m)}


def swing_load(length_m: float, along_swing_m: float, across_m: float, material: str | dict, tip_mass_kg: float,
               amplitude_deg: float, frequency_hz: float) -> dict:
    """What a swing asks of the arm and the servo at its turning points (shaft vertical).

    ``torque_nm`` and ``torque_kgcm`` at the shaft; ``stress_pa`` in the beam's outer fibre at the horn;
    ``tip_flex_m``, how far the tip bends from the straight arm under that load (static estimate), and
    ``tip_flex_deg``, the same as an angle seen from the shaft: an error in the angle a shaft sensor
    reports for the tip; and ``margin``, strength over stress, when the material gives a strength.
    The static estimate holds while the swing is well below ``bending_hz``: near it the arm rings and
    flexes far more.
    """
    m = MATERIALS[material] if isinstance(material, str) else material
    b = boom(length_m, along_swing_m, across_m, material, tip_mass_kg)
    alpha = np.radians(amplitude_deg) * (2 * np.pi * frequency_hz) ** 2          # rad/s² at the turning point
    torque = b["inertia_kgm2"] * alpha
    second_moment = across_m * along_swing_m**3 / 12.0
    stress = torque * (along_swing_m / 2.0) / second_moment
    # tip force alpha*L*m_tip, plus the beam's own load rising in proportion to the distance from the shaft
    flex = alpha * length_m**4 * (tip_mass_kg / 3.0 + 11.0 / 120.0 * b["mass_kg"]) / (m["e_pa"] * second_moment)
    out = {"torque_nm": float(torque), "torque_kgcm": float(torque / G * 100.0), "stress_pa": float(stress), "tip_flex_m": float(flex),
           "tip_flex_deg": float(np.degrees(flex / length_m)), "bending_hz": b["bending_hz"]}
    if "strength_pa" in m:
        out["margin"] = float(m["strength_pa"] / stress) if stress else float("inf")
    return out
