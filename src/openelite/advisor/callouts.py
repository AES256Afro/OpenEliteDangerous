"""Notable bodies, after Elite Observatory's default explorer criteria (ObservatoryExplorer/DefaultCriteria.cs,
MIT licence, Jonathan Miller), with the thresholds recorded in docs/sweeps/3-voice-overlays-assistants.md.
The criteria that compare a body with its parent or binary partner read the other bodies scanned in the same
system, so they apply once both are scanned, in either order.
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
# Every raw material a planet surface can hold.
SURFACE = ("antimony", "arsenic", "cadmium", "carbon", "chromium", "germanium", "iron", "manganese", "mercury", "molybdenum",
           "nickel", "niobium", "phosphorus", "polonium", "ruthenium", "selenium", "sulphur", "technetium", "tellurium", "tin",
           "tungsten", "vanadium", "yttrium", "zinc", "zirconium")
# Secondary stars of these classes are common and not called out.
COMMON_STARS = {"O", "B", "A", "F", "G", "K", "M", "L", "T", "Y", "TTS"}
STAR_NAMES = {
    "b_bluewhitesupergiant": "B blue-white supergiant", "a_bluewhitesupergiant": "A blue-white supergiant",
    "f_whitesupergiant": "F white supergiant", "g_whitesupergiant": "G white supergiant", "k_orangegiant": "K orange giant",
    "m_redgiant": "M red giant", "m_redsupergiant": "M red supergiant", "aebe": "Herbig Ae/Be star", "n": "neutron star",
    "h": "black hole", "supermassiveblackhole": "supermassive black hole", "x": "exotic star", "rogueplanet": "rogue planet",
    "s": "S-type star", "ms": "MS-type star",
}
CLOSE_ORBIT = 3  # orbit radius under this many parent radii
CLOSE_RING = 10  # gap to a ring under this many body radii
WIDE_RING = 5  # ring wider than this many body radii
CLOSE_BINARY = 0.4  # body radius over this share of its orbit radius, for both partners


def star_name(star_type: str) -> str:
    t = (star_type or "").lower()
    if t in STAR_NAMES:
        return STAR_NAMES[t]
    family = {"w": "Wolf-Rayet star", "c": "carbon star", "d": "white dwarf"}.get(t[:1])
    return family or f"{star_type}-type star"


def _is_ring(b: Body) -> bool:
    name = b.body_name.lower()
    return "belt cluster" in name or name.endswith(" ring")


def _first_parent(b: Body) -> tuple[str, int]:
    return next(iter(b.parents[0].items())) if b.parents and b.parents[0] else ("", -1)


def _partner(b: Body, bodies: dict[int, Body]) -> Body | None:
    kind, pid = _first_parent(b)
    if kind != "Null":
        return None
    others = [o for o in bodies.values() if o is not b and _first_parent(o) == ("Null", pid)]
    return others[0] if len(others) == 1 else None


def _relations(b: Body, bodies: dict[int, Body]) -> list[str]:
    notes: list[str] = []
    kind, pid = _first_parent(b)
    a = b.semi_major_axis
    parent = bodies.get(pid) if kind and kind != "Null" else None
    if parent is not None and parent is not b and a:
        if parent.radius * CLOSE_ORBIT > a:
            notes.append(f"close orbit ({a / 1000:,.0f} km out from a parent of {parent.radius / 1000:,.0f} km radius)")
        rings = [r for r in parent.rings if r.get("OuterRad")]
        if rings and "belt" not in str(rings[-1].get("Name", "")).lower() and float(rings[-1]["OuterRad"]) > a:
            notes.append(f"shepherd moon (orbits inside {parent.body_name}'s rings)")
        for r in rings:
            inner, outer = float(r.get("InnerRad") or 0), float(r["OuterRad"])
            gap = min(abs(a - outer), abs(inner - a)) - b.radius
            if gap < b.radius * CLOSE_RING:
                word = "belt" if "belt" in str(r.get("Name", "")).lower() else "ring"
                notes.append(f"close to a {word} ({max(gap, 0) / 1000:,.0f} km)")
                break
    if kind == "Planet" and len(b.parents) > 1 and "Planet" in b.parents[1]:
        notes.append("nested moon (a moon of a moon)")
    p = _partner(b, bodies)
    if p is not None and a and p.semi_major_axis and b.radius / a > CLOSE_BINARY and p.radius / p.semi_major_axis > CLOSE_BINARY:
        # Closest approach is the two periapses; radii that reach across it touch.
        if p.radius + b.radius >= p.semi_major_axis * (1 - p.eccentricity) + a * (1 - b.eccentricity):
            notes.append(f"colliding binary with {p.body_name}")
        else:
            notes.append(f"close binary with {p.body_name}")
    return notes


def related(b: Body, bodies: dict[int, Body]) -> list[Body]:
    """Bodies whose notes can change when `b` is scanned: its moons and its binary partner."""
    out = [o for o in bodies.values() if o is not b and _first_parent(o)[1] == b.body_id and _first_parent(o)[0] != "Null"]
    p = _partner(b, bodies)
    return out + ([p] if p is not None else [])


def body_notes(b: Body, bodies: dict[int, Body] | None = None) -> list[str]:
    """`bodies` is the scanned bodies of the same system, for the checks against a parent or partner."""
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
    for r in b.rings:
        width = float(r.get("OuterRad") or 0) - float(r.get("InnerRad") or 0)
        if "belt" not in str(r.get("Name", "")).lower() and b.radius and width > b.radius * WIDE_RING:
            short = str(r.get("Name", "")).replace(b.body_name, "").strip() or "ring"
            notes.append(f"wide ring ({short}, {width / 1000:,.0f} km across)")
    if b.star_type and b.body_id > 0 and b.distance_ls > 10 and b.star_type.upper() not in COMMON_STARS:
        notes.append(f"uncommon secondary star ({star_name(b.star_type)}, {b.distance_ls:,.0f} ls)")
    if bodies is not None and not _is_ring(b):
        notes += _relations(b, bodies)
    return notes


def surface_system(state: CommanderState) -> bool:
    """Every raw material a surface can hold is on some scanned body of the system."""
    found = {m for b in state.bodies.values() for m in b.materials}
    return all(m in found for m in SURFACE)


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
