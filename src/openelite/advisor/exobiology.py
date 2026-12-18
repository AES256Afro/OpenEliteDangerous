"""Exobiology: what each species pays, which species a body can carry, what the samples aboard are worth,
how far the next sample must be, and how far the Exobiologist rank is.

Species, habitats and values come from the vendored edcas-client data (kb/vendor/edcas, Apache-2.0, see
kb/vendor/SOURCES.md); colony ranges, rank thresholds and the first-logged rule from kb/exobiology.yaml.
A species fits a body when the body matches any one habitat it was found in (atmosphere type, planet
class, gravity, temperature and pressure ranges, sulphur dioxide share, volcanism kind) and the star rules
allow it. The data lists more species than grow (69% precision) and rarely misses one (99.55% recall),
so the page shows candidates with how often the genus was found on bodies like this one.
"""

from __future__ import annotations

import csv
import json
import math
from functools import lru_cache
from typing import Any

from openelite.journal.state import Body, CommanderState
from openelite.kb.loader import kb_dir, load
from openelite.kb.names import RANK_NAMES

G = 9.80665


@lru_cache(maxsize=1)
def catalogue() -> dict[str, Any]:
    folder = kb_dir() / "vendor" / "edcas"
    data = json.loads((folder / "exobiology.json").read_text(encoding="utf-8"))
    with (folder / "exobio_values.csv").open(encoding="utf-8", newline="") as f:
        values = {r["species"]: int(r["value"]) for r in csv.DictReader(f) if r.get("value")}
    kb = load("exobiology")
    ranges = kb.get("colony_range_m", {})
    fixes = kb.get("names", {})
    genera = dict(data["genera"])
    species: dict[str, dict[str, Any]] = {}
    for s in data["species"]:
        species[s["symbol"]] = {
            **s,
            "name": fixes.get(s["symbol"], s["name"]),
            "genus_name": genera.get(s["genus"], ""),
            "value": values.get(s["symbol"]),
            "colony_m": ranges.get(s["genus"]),
        }
    return {
        "species": species,
        "genera": genera,
        "by_name": {v["name"].lower(): v for v in species.values()},
        "colony_m": ranges,
        "multiplier": int(kb.get("first_logged_multiplier", 5)),
        "rank_profit": [int(x) for x in kb.get("rank_profit", [])],
    }


def species_of(symbol: str = "", name: str = "") -> dict[str, Any] | None:
    """A species by codex symbol, a variant's symbol ($Codex_Ent_Stratum_07_K_Name;) or its English name."""
    cat = catalogue()
    if symbol:
        if symbol in cat["species"]:
            return cat["species"][symbol]
        head, _, _colour = symbol.removesuffix("_Name;").rpartition("_")
        if head and f"{head}_Name;" in cat["species"]:
            return cat["species"][f"{head}_Name;"]
    if name:
        n = name.lower()
        return cat["by_name"].get(n) or cat["by_name"].get(n.split(" - ")[0])
    return None


def star_class(star_type: str) -> str:
    """Giants with their class (K_OrangeGiant to K), dwarfs, Wolf-Rayets and carbon stars by family."""
    t = star_type or ""
    if t[:1] in "OBAFGKM" and (len(t) == 1 or t[1] == "_"):
        return t[:1]
    if t[:1] in ("D", "W", "C") and t:
        return t[:1]
    return t


def volcanism_kind(text: str) -> str:
    v = (text or "").strip().lower()
    if not v or v == "no volcanism":
        return ""
    for prefix in ("major ", "minor "):
        v = v.removeprefix(prefix)
    return v.removesuffix(" volcanism")


def body_facts(state: CommanderState, body: Body) -> dict[str, Any]:
    stars = [b for b in state.bodies.values() if b.star_type]
    main = next((b for b in stars if b.distance_ls == 0), None) or (min(stars, key=lambda b: b.body_id) if stars else None)
    parent = ""
    for p in body.parents:
        if "Star" in p:
            sb = state.bodies.get(p["Star"])
            parent = sb.star_type if sb else ""
            break
    return {
        "planet_class": body.planet_class,
        "atmosphere": body.atmosphere_type if body.atmosphere_type and body.atmosphere_type != "None" else "None",
        "so2": float(body.atmosphere_composition.get("SulphurDioxide", 0.0)),
        "gravity": body.surface_gravity,
        "temperature": body.surface_temperature,
        "pressure": body.surface_pressure,
        "volcanism": volcanism_kind(body.volcanism),
        "parent_star": star_class(parent),
        "main_star": star_class(main.star_type) if main else "",
        "position": state.location.star_pos or None,
        "bio_signals": body.bio_signals or None,
    }


def _within(rng: list[float] | None, v: float) -> bool:
    return rng is None or rng[0] <= v <= rng[1]


def _holds(h: dict[str, Any], b: dict[str, Any], loose: bool = False) -> bool:
    vol = h.get("volcanism")
    if h["atmosphere"] != b["atmosphere"] or h["body"] != b["planet_class"]:
        return False
    if h.get("so2_min") is not None and b["so2"] < h["so2_min"]:
        return False
    if vol == "none" and b["volcanism"]:
        return False
    if isinstance(vol, list) and b["volcanism"] not in vol:
        return False
    if loose:
        return True
    return (_within(h.get("gravity"), b["gravity"]) and _within(h.get("temperature"), b["temperature"])
            # A pressure the scan does not give cannot rule anything out.
            and (b["pressure"] <= 0 or _within(h.get("pressure"), b["pressure"])))


def _stars_allow(s: dict[str, Any], b: dict[str, Any]) -> bool:
    if b["parent_star"] and b["parent_star"] in (s.get("not_under") or []):
        return False
    only = s.get("only_under")
    if only:
        star = b["main_star"] if only.get("star") == "main" else b["parent_star"]
        return not star or star in only["classes"]
    return True


def _near(s: dict[str, Any], b: dict[str, Any]) -> bool | None:
    """True or False when a place rule applies and the position is known, None when it cannot be told."""
    near = s.get("near")
    if not near:
        return True
    if not b["position"]:
        return None
    return any(math.dist(p, b["position"]) <= near["radius_ly"] for p in near["systems"])


def possible(b: dict[str, Any]) -> list[dict[str, Any]]:
    """Species whose habitats and star rules fit the body, with how often the genus was found on such bodies."""
    out = []
    for s in catalogue()["species"].values():
        if not _stars_allow(s, b):
            continue
        h = next((h for h in s["habitats"] if _holds(h, b)), None)
        if h is None:
            continue
        near = _near(s, b)
        if near is False:
            continue
        share = h.get("share_one") if b["bio_signals"] == 1 else h.get("share")
        out.append({"species": s, "share": share, "place_bound": near is None or bool(s.get("location_bound")), "outside": False})
    return out


def closest(b: dict[str, Any]) -> list[dict[str, Any]]:
    """For a body with signals no species fits: per genus the species that fits in everything but gravity,
    temperature and pressure, nearest to its finds' ranges first."""
    def past(rng: list[float] | None, v: float) -> float:
        if not rng:
            return 0.0
        return max(rng[0] - v, v - rng[1], 0.0) / max(rng[1] - rng[0], 1e-3)

    scored = []
    for s in catalogue()["species"].values():
        if not _stars_allow(s, b):
            continue
        d = [past(h.get("gravity"), b["gravity"]) + past(h.get("temperature"), b["temperature"])
             + (past(h.get("pressure"), b["pressure"]) if b["pressure"] > 0 else 0.0)
             for h in s["habitats"] if _holds(h, b, loose=True)]
        if d:
            scored.append((min(d), -s["finds"], s))
    scored.sort(key=lambda x: (x[0], x[1]))
    out, seen = [], set()
    for _, _, s in scored:
        if s["genus"] not in seen:
            seen.add(s["genus"])
            out.append({"species": s, "share": None, "place_bound": bool(s.get("location_bound") or s.get("near")), "outside": True})
    return out


def _brief(p: dict[str, Any]) -> dict[str, Any]:
    s = p["species"]
    return {"symbol": s["symbol"], "name": s["name"], "genus": s["genus_name"], "genus_symbol": s["genus"],
            "value": s["value"], "colony_m": s["colony_m"], "share": p["share"], "place_bound": p["place_bound"],
            "outside": p["outside"]}


def body_view(state: CommanderState, body: Body, known: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Candidates per genus for one body, the value range they span, and what is already done there."""
    facts = body_facts(state, body)
    cands = possible(facts)
    if body.genus_symbols:
        cands = [c for c in cands if c["species"]["genus"] in body.genus_symbols]
        missing = [g for g in body.genus_symbols if not any(c["species"]["genus"] == g for c in cands)]
        if missing:
            cands += [c for c in closest(facts) if c["species"]["genus"] in missing]
    elif not cands and body.bio_signals:
        cands = closest(facts)
    by_genus: dict[str, list[dict[str, Any]]] = {}
    for c in cands:
        by_genus.setdefault(c["species"]["genus"], []).append(_brief(c))
    genera = []
    for g, items in by_genus.items():
        items.sort(key=lambda x: -(x["value"] or 0))
        vals = [x["value"] for x in items if x["value"]]
        share = max((x["share"] for x in items if x["share"] is not None), default=None)
        genera.append({"genus_symbol": g, "genus": items[0]["genus"], "species": items, "low": min(vals, default=0),
                       "high": max(vals, default=0), "share": share, "confirmed": g in body.genus_symbols,
                       "colony_m": items[0]["colony_m"]})
    genera.sort(key=lambda g: (not g["confirmed"], -(g["share"] if g["share"] is not None else -1), -g["high"]))
    known_names = []
    for k in known or []:
        s = species_of(k.get("codex", ""), k.get("subtype", ""))
        known_names.append({"name": k.get("subtype", ""), "genus": k.get("type", ""), "value": (s or {}).get("value") or k.get("value") or 0, "symbol": (s or {}).get("symbol", "")})
    n = body.bio_signals or len(body.genus_symbols) or 0
    if known_names:
        low = high = sum(k["value"] for k in known_names)
    elif body.genus_symbols:
        low, high = sum(g["low"] for g in genera), sum(g["high"] for g in genera)
    else:
        # n signals are n different genera: the cheapest and dearest n of the candidate genera bound the sum.
        lows, highs = sorted(g["low"] for g in genera), sorted((g["high"] for g in genera), reverse=True)
        low, high = sum(lows[:n]), sum(highs[:n])
    done = {u["species_symbol"] for u in state.unsold_organic if u.get("body_id") == body.body_id and u.get("system_address") == state.bodies_system_address}
    first = None if body.was_footfalled is None else not body.was_footfalled
    if known_names and first is None:
        first = False  # someone scanned species here and shared them, so they were first
    return {
        "body": body.body_name, "body_id": body.body_id, "distance_ls": round(body.distance_ls),
        "planet_class": body.planet_class, "atmosphere": facts["atmosphere"], "gravity_g": round(body.surface_gravity / G, 3),
        "temperature": round(body.surface_temperature), "pressure_atm": round(body.surface_pressure / 101325, 4),
        "volcanism": facts["volcanism"], "landable": body.landable, "signals": body.bio_signals, "mapped": bool(body.genus_symbols),
        "genera": genera, "known": known_names, "low": low, "high": high, "first_footfall": first,
        "done": sorted(done), "multiplier": catalogue()["multiplier"],
    }


def _distance_m(a: list[float], b: list[float], radius: float) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(h)))


def sampling(state: CommanderState) -> dict[str, Any] | None:
    """The species in the sampler: its stage, colony range, and how far you are from each earlier sample."""
    cur = state.organic_current
    if not cur or not cur.get("species_symbol"):
        return None
    s = species_of(cur["species_symbol"], cur.get("species", ""))
    colony = (s or {}).get("colony_m") or catalogue()["colony_m"].get(cur.get("genus_symbol", ""))
    st = state.status
    here = None
    if st.get("Latitude") is not None and st.get("PlanetRadius") and (st.get("BodyName") or "") == cur.get("body"):
        here = [float(st["Latitude"]), float(st["Longitude"])]
    dists = []
    for p in cur.get("samples") or []:
        dists.append(None if not p or here is None else round(_distance_m(p, here, p[2])))
    known = [d for d in dists if d is not None]
    ok = None if colony is None or not dists or len(known) < len(dists) else all(d >= colony for d in known)
    return {
        "species": (s or {}).get("name") or cur.get("species", ""), "variant": cur.get("variant", ""),
        "genus": (s or {}).get("genus_name") or cur.get("genus", ""), "body": cur.get("body", ""), "system": cur.get("system", ""),
        "stage": int(cur.get("stage") or 0), "colony_m": colony, "value": (s or {}).get("value"),
        "distances": dists, "far_enough": ok, "positioned": here is not None,
    }


def unsold(state: CommanderState) -> dict[str, Any]:
    mult = catalogue()["multiplier"]
    rows, base, best, unknown = [], 0, 0, 0
    for u in state.unsold_organic:
        s = species_of(u.get("species_symbol", ""), u.get("species", ""))
        v = (s or {}).get("value")
        first = u.get("first_footfall")
        if v is None:
            unknown += 1
        else:
            base += v
            best += v * (mult if first is not False else 1)
        rows.append({"system": u.get("system", ""), "body": u.get("body", ""), "species": (s or {}).get("name") or u.get("species", ""),
                     "genus": (s or {}).get("genus_name") or u.get("genus", ""), "variant": u.get("variant", ""), "value": v,
                     "first_footfall": first, "timestamp": u.get("timestamp", "")})
    return {"rows": rows, "base": base, "best": best, "unknown": unknown, "multiplier": mult}


def rank(state: CommanderState) -> dict[str, Any]:
    r = int(state.ranks.get("Exobiologist", 0) or 0)
    pct = float(state.progress.get("Exobiologist", 0) or 0)
    th = catalogue()["rank_profit"]
    names = RANK_NAMES["Exobiologist"]
    out: dict[str, Any] = {"rank": r, "name": names[r] if r < len(names) else str(r), "progress": pct, "next": None, "to_next": None}
    if r + 1 < len(th):
        span = th[r + 1] - th[r]
        out.update(next=names[r + 1], to_next=round(span * (100 - pct) / 100), span=span)
    return out


def species_table() -> list[dict[str, Any]]:
    out = []
    for s in catalogue()["species"].values():
        hs = sorted(s["habitats"], key=lambda h: -h["finds"])
        atm: list[str] = []
        bodies: list[str] = []
        for h in hs:
            if h["atmosphere"] not in atm:
                atm.append(h["atmosphere"])
            if h["body"] not in bodies:
                bodies.append(h["body"])
        grav = [x for h in hs if h.get("gravity") for x in h["gravity"]]
        temp = [x for h in hs if h.get("temperature") for x in h["temperature"]]
        needs = []
        vols = [h.get("volcanism") for h in hs]
        if vols and all(isinstance(v, list) for v in vols):
            needs.append("volcanism: " + ", ".join(sorted({k for v in vols for k in v})))
        elif vols and all(v == "none" for v in vols):
            needs.append("no volcanism")
        if hs and all(h.get("so2_min") is not None for h in hs):
            needs.append("sulphur dioxide in the air")
        if s.get("only_under"):
            needs.append("main star " + ", ".join(s["only_under"]["classes"]))
        if s.get("not_under"):
            needs.append("never around " + ", ".join(s["not_under"]))
        if s.get("near"):
            needs.append(f"within {s['near']['radius_ly']:.0f} ly of known sites")
        elif s.get("location_bound"):
            needs.append("only in some places")
        out.append({
            "symbol": s["symbol"], "name": s["name"], "genus": s["genus_name"], "value": s["value"], "colony_m": s["colony_m"],
            "finds": s["finds"], "atmospheres": atm, "bodies": bodies,
            "gravity_g": [round(min(grav) / G, 3), round(max(grav) / G, 3)] if grav else None,
            "temperature": [round(min(temp)), round(max(temp))] if temp else None, "needs": needs,
        })
    out.sort(key=lambda x: (x["genus"], -(x["value"] or 0), x["name"]))
    return out


def system_view(state: CommanderState, known: dict[str, list[dict[str, Any]]] | None = None) -> list[dict[str, Any]]:
    """Bodies in the current system with biological signals (or a genus list), dearest first."""
    known = known or {}
    rows = []
    for b in state.bodies.values():
        if b.star_type or not (b.bio_signals or b.genus_symbols or known.get(b.body_name)):
            continue
        rows.append(body_view(state, b, known.get(b.body_name)))
    rows.sort(key=lambda r: (-r["high"], r["distance_ls"]))
    return rows


def view(state: CommanderState, known: dict[str, list[dict[str, Any]]] | None = None) -> dict[str, Any]:
    return {
        "system": state.location.system,
        "odyssey": state.session.odyssey,
        "sampling": sampling(state),
        "unsold": unsold(state),
        "rank": rank(state),
        "bodies": system_view(state, known),
        "bodies_scanned": len([b for b in state.bodies.values() if not b.star_type]),
        "system_body_count": state.system_body_count,
    }


def gaps(state: CommanderState) -> dict[str, Any]:
    """Species the journals on this PC never show analysed, dearest first, and what the codex in them holds."""
    cat = catalogue()["species"]
    logged = state.species_logged
    rows = []
    for sym, s in cat.items():
        rec = logged.get(sym) or {}
        if rec.get("analysed"):
            continue
        rows.append({"symbol": sym, "name": s["name"], "genus": s["genus_name"], "value": s["value"] or 0, "seen": bool(rec.get("seen")),
                     "finds": s.get("finds") or 0})
    rows.sort(key=lambda r: (-r["value"], r["name"]))
    by_cat: dict[str, int] = {}
    regions = set()
    for c in state.codex.values():
        by_cat[c["category"]] = by_cat.get(c["category"], 0) + 1
        if c["region"]:
            regions.add(c["region"])
    return {
        "total": len(cat), "analysed": sum(1 for sym in cat if (logged.get(sym) or {}).get("analysed")), "rows": rows,
        "since": state.journal_since, "codex": dict(sorted(by_cat.items(), key=lambda kv: -kv[1])), "regions": sorted(regions),
    }


def never_logged(state: CommanderState, bv: dict[str, Any]) -> list[dict[str, Any]]:
    """Candidates on a body (from body_view) in its confirmed genera that the journals never show analysed."""
    logged = state.species_logged
    out = []
    for g in bv["genera"]:
        if not g["confirmed"]:
            continue
        for s in g["species"]:
            if not (logged.get(s["symbol"]) or {}).get("analysed"):
                out.append(s)
    return sorted(out, key=lambda s: -(s["value"] or 0))


def nearest_known(cache: Any, reference: str, name: str, size: int = 5) -> dict[str, Any]:
    """The nearest bodies where commanders logged a species and shared it (Spansh body search on landmarks)."""
    # Imported here so the species data does not pull the HTTP client in at import time.
    from openelite.sources import spansh

    s = species_of(name=name)
    if not s:
        raise ValueError(f"No species called {name}.")
    raw, env = spansh.search_bodies(cache, reference, {"landmarks": [{"subtype": s["name"]}]}, [{"distance": {"direction": "asc"}}], size=size)
    rows = []
    for b in raw:
        marks = [m for m in b.get("landmarks") or [] if m.get("subtype") == s["name"]]
        rows.append({
            "body": b.get("name", ""), "system": b.get("system_name", ""), "distance_ly": round(float(b.get("distance") or 0), 1),
            "distance_ls": round(float(b.get("distance_to_arrival") or 0)), "gravity_g": round(float(b.get("gravity") or 0), 2),
            "variants": sorted({m.get("variant", "") for m in marks if m.get("variant")}),
            "where": [{"lat": round(float(m["latitude"]), 2), "lon": round(float(m["longitude"]), 2)} for m in marks[:3] if m.get("latitude") is not None],
        })
    return {"reference": reference, "species": s["name"], "value": s["value"], "rows": rows,
            "spansh_url": spansh.bodies_page_url(str(env.get("search_reference") or ""))}
