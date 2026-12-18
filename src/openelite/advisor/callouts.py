"""Notable bodies, after Elite Observatory's default explorer criteria, with the thresholds recorded in
docs/sweeps/3-voice-overlays-assistants.md. Only the criteria that a body's own scan, or the scanned bodies
of the system, decide are here; the ones that need orbits compared across bodies (close binaries, shepherd
moons, nested moons, close rings) are not.
"""

from __future__ import annotations

from openelite.journal.state import Body, CommanderState

G = 9.81
HIGH_G = 29.4  # m/s2, about 3 g
LARGE_RADIUS_M = 18_000_000
SMALL_RADIUS_M = 300_000
HIGH_ECCENTRICITY = 0.9
FAST_S = 8 * 3600
DIVERSE_LIFE = 7  # more than this many biological signals
# The raw materials of the premium FSD injection synthesis.
PREMIUM = ("carbon", "germanium", "arsenic", "niobium", "yttrium", "polonium")


def body_notes(b: Body) -> list[str]:
    notes: list[str] = []
    if b.landable:
        if b.terraform_state in ("Terraformable", "Terraforming"):
            notes.append("landable and terraformable")
        if b.rings:
            notes.append("landable with rings")
        if b.atmosphere and b.atmosphere.strip().lower() not in ("none", "no atmosphere"):
            notes.append(f"landable with an atmosphere ({b.atmosphere})")
        if b.surface_gravity > HIGH_G:
            notes.append(f"high gravity ({b.surface_gravity / G:.1f} g)")
        if b.radius > LARGE_RADIUS_M:
            notes.append(f"large for a landable ({b.radius / 1000:,.0f} km radius)")
        premium = [m for m in PREMIUM if b.materials.get(m)]
        if len(premium) >= 5:
            notes.append(f"{len(premium)} of the 6 premium jump boost materials")
    if b.planet_class and 0 < b.radius < SMALL_RADIUS_M:
        notes.append(f"small ({b.radius / 1000:,.0f} km radius)")
    if b.eccentricity > HIGH_ECCENTRICITY:
        notes.append(f"high eccentricity ({b.eccentricity:.2f})")
    if b.rotation_period and abs(b.rotation_period) < FAST_S and not b.tidal_lock:
        notes.append(f"fast rotation ({abs(b.rotation_period) / 3600:.1f} h)")
    if b.orbital_period and b.orbital_period < FAST_S:
        notes.append(f"fast orbit ({b.orbital_period / 3600:.1f} h)")
    if b.bio_signals > DIVERSE_LIFE:
        notes.append(f"diverse life ({b.bio_signals} biological signals)")
    return notes


def premium_system(state: CommanderState) -> dict[str, str] | None:
    """Each premium material and a landable body that has it, when the scanned bodies hold all six."""
    where: dict[str, str] = {}
    for b in state.bodies.values():
        if not b.landable:
            continue
        for m in PREMIUM:
            if m not in where and b.materials.get(m):
                where[m] = b.body_name
    return where if len(where) == len(PREMIUM) else None
