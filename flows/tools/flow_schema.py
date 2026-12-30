"""Rules for the flow data files in flows/data/. Used by build_flows.py and runnable on its own.

    python3 flows/tools/flow_schema.py            # validate every data file
    python3 flows/tools/flow_schema.py NAME...    # validate some files, by file name in flows/data
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

MATURITY = {"Proven", "Emerging", "Experimental"}
ANCHORS = {"departure", "arrival", "business"}
COSTLIER = {"false_positive", "false_negative", "balanced"}
WORKLOADS = {None, "delay", "noshow", "agent", "optimiser"}
ID_RE = re.compile(r"^(0[1-9]|1[0-3])-uc[1-5]$")
# Names that must never appear in the flows: list them one per line in flows/.private-names (that
# file is git-ignored, so the list itself never reaches the public repo). Vendor product names stay
# out too; the flows name systems by type.
_PRIVATE = DATA_DIR.parent / ".private-names"
_NAMES = [n.strip() for n in _PRIVATE.read_text(encoding="utf-8").splitlines()] if _PRIVATE.exists() else []
_NAMES = [re.escape(n) for n in _NAMES if n and not n.startswith("#")]
BANNED = re.compile("|".join(_NAMES), re.IGNORECASE) if _NAMES else None

TOP_FIELDS = {
    "id": str, "uc": str, "name": str, "anchor": str, "maturity": str, "wave": int,
    "risk_tier": int, "summary": str, "trigger": str, "decision_owner": str, "actors": list,
    "systems": list, "technique": str, "stages": list, "human_in_loop": str, "fallback": str,
    "kpis": list, "wrong_decision": dict, "guardrails": list, "links_to": list,
}
STAGE_FIELDS = {
    "id": str, "milestone": str, "horizon": str, "actor": str, "event": str, "systems": list,
    "data_in": list, "features_known": list, "not_yet_known": list, "gate": dict,
    "writes_back": list,
}
LIMITS = {"milestone": 28, "horizon": 24, "event": 48, "name": 60}
LIST_CAPS = {"systems": 3, "data_in": 4, "features_known": 6, "not_yet_known": 4, "writes_back": 2}
ITEM_MAX = 70


def _check_text(where: str, value: str, errors: list[str]) -> None:
    if BANNED is not None and BANNED.search(value):
        errors.append(f"{where}: names a private or real company name: {value!r}")


def _check_list(where: str, items: list, cap: int | None, errors: list[str], min_len: int = 0) -> None:
    if len(items) < min_len:
        errors.append(f"{where}: needs at least {min_len} items")
    if cap is not None and len(items) > cap:
        errors.append(f"{where}: at most {cap} items, has {len(items)}")
    for item in items:
        if not isinstance(item, str) or not item.strip():
            errors.append(f"{where}: every item must be non-empty text")
            continue
        if len(item) > ITEM_MAX:
            errors.append(f"{where}: item over {ITEM_MAX} characters: {item!r}")
        _check_text(where, item, errors)


def _check_stage(uid: str, anchor: str, stage: dict, errors: list[str]) -> None:
    where = f"{uid}/{stage.get('id', '?')}"
    for field, kind in STAGE_FIELDS.items():
        if not isinstance(stage.get(field), kind):
            errors.append(f"{where}: field {field!r} missing or not {kind.__name__}")
    if errors and any(e.startswith(where) for e in errors):
        return
    for field, limit in LIMITS.items():
        if field in stage and len(stage[field]) > limit:
            errors.append(f"{where}: {field} over {limit} characters: {stage[field]!r}")
    for field in ("actor", "event", "milestone", "horizon"):
        _check_text(f"{where}.{field}", stage[field], errors)
    for field, cap in LIST_CAPS.items():
        _check_list(f"{where}.{field}", stage[field], cap, errors, 1 if field in ("systems", "data_in", "features_known", "writes_back") else 0)
    window = stage.get("window_min")
    if anchor == "business":
        if window is not None and not (isinstance(window, list) and len(window) == 2):
            errors.append(f"{where}: window_min must be null or [start, end]")
    elif not (isinstance(window, list) and len(window) == 2 and all(isinstance(v, int) for v in window)
              and window[0] < window[1]):
        errors.append(f"{where}: window_min must be [start, end] in minutes with start < end")
    model = stage.get("model")
    if model is not None:
        if not isinstance(model, dict) or not all(isinstance(model.get(k), str) and model.get(k) for k in ("target", "technique", "score")):
            errors.append(f"{where}: model must be null or have target, technique and score")
        else:
            for k in ("target", "technique", "score"):
                if len(model[k]) > ITEM_MAX:
                    errors.append(f"{where}: model.{k} over {ITEM_MAX} characters")
                _check_text(f"{where}.model.{k}", model[k], errors)
    gate = stage["gate"]
    for k, limit in (("question", 32), ("pass", 34), ("fail", 34)):
        v = gate.get(k)
        if not isinstance(v, str) or not v.strip():
            errors.append(f"{where}: gate.{k} missing")
        elif len(v) > limit:
            errors.append(f"{where}: gate.{k} over {limit} characters: {v!r}")
        else:
            _check_text(f"{where}.gate.{k}", v, errors)


def check_use_case(lob_number: int, uc: dict, errors: list[str]) -> None:
    uid = uc.get("id", "?")
    for field, kind in TOP_FIELDS.items():
        if not isinstance(uc.get(field), kind):
            errors.append(f"{uid}: field {field!r} missing or not {kind.__name__}")
    if any(e.startswith(f"{uid}:") for e in errors):
        return
    if not ID_RE.match(uid) or int(uid[:2]) != lob_number or uid[-1] != uc["uc"][-1]:
        errors.append(f"{uid}: id must be NN-ucK matching the line number and uc")
    if len(uc["name"]) > LIMITS["name"]:
        errors.append(f"{uid}: name over {LIMITS['name']} characters")
    if uc["anchor"] not in ANCHORS:
        errors.append(f"{uid}: anchor must be one of {sorted(ANCHORS)}")
    if uc["maturity"] not in MATURITY:
        errors.append(f"{uid}: maturity must be one of {sorted(MATURITY)}")
    if uc["wave"] not in (1, 2, 3):
        errors.append(f"{uid}: wave must be 1, 2 or 3")
    if uc["risk_tier"] not in (1, 2, 3, 4):
        errors.append(f"{uid}: risk_tier must be 1 to 4")
    if uc.get("workload") not in WORKLOADS:
        errors.append(f"{uid}: workload must be null or one of delay, noshow, agent, optimiser")
    for field in ("summary", "trigger", "decision_owner", "technique", "human_in_loop", "fallback"):
        _check_text(f"{uid}.{field}", uc[field], errors)
        if len(uc[field]) > 220:
            errors.append(f"{uid}: {field} over 220 characters")
    _check_list(f"{uid}.actors", uc["actors"], 5, errors, 2)
    for actor in uc["actors"]:
        if isinstance(actor, str) and ":" not in actor:
            errors.append(f"{uid}.actors: write each actor as 'Role: what they do': {actor!r}")
    _check_list(f"{uid}.systems", uc["systems"], 5, errors, 1)
    _check_list(f"{uid}.guardrails", uc["guardrails"], 4, errors, 1)
    if not 3 <= len(uc["stages"]) <= 5:
        errors.append(f"{uid}: needs 3 to 5 stages")
    if not any(s.get("model") for s in uc["stages"] if isinstance(s, dict)):
        errors.append(f"{uid}: at least one stage must have a model")
    seen = set()
    for stage in uc["stages"]:
        if not isinstance(stage, dict):
            errors.append(f"{uid}: every stage must be an object")
            continue
        if stage.get("id") in seen:
            errors.append(f"{uid}: duplicate stage id {stage.get('id')}")
        seen.add(stage.get("id"))
        _check_stage(uid, uc["anchor"], stage, errors)
    if not 2 <= len(uc["kpis"]) <= 4:
        errors.append(f"{uid}: needs 2 to 4 KPIs")
    for kpi in uc["kpis"]:
        if not (isinstance(kpi, dict) and kpi.get("name") and kpi.get("example")):
            errors.append(f"{uid}: every KPI needs name and example")
        elif len(kpi["name"]) > 40 or len(kpi["example"]) > 60:
            errors.append(f"{uid}: KPI name max 40, example max 60 characters: {kpi}")
    wd = uc["wrong_decision"]
    for k in ("false_positive", "false_negative", "threshold_rule"):
        if not isinstance(wd.get(k), str) or not wd.get(k):
            errors.append(f"{uid}: wrong_decision.{k} missing")
        elif len(wd[k]) > 160:
            errors.append(f"{uid}: wrong_decision.{k} over 160 characters")
    if wd.get("costlier") not in COSTLIER:
        errors.append(f"{uid}: wrong_decision.costlier must be one of {sorted(COSTLIER)}")


def load_all(paths: list[Path] | None = None) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    files = paths or sorted(DATA_DIR.glob("*.json"))
    lobs = []
    for path in files:
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path.name}: cannot read JSON: {exc}")
            continue
        lob = doc.get("lob", {})
        number = lob.get("number")
        if not isinstance(number, int) or not path.name.startswith(f"{number:02d}-"):
            errors.append(f"{path.name}: lob.number must match the file name prefix")
            continue
        for field in ("name", "short", "doc"):
            if not isinstance(lob.get(field), str) or not lob.get(field):
                errors.append(f"{path.name}: lob.{field} missing")
        ucs = doc.get("use_cases", [])
        if len(ucs) != 5 or [u.get("uc") for u in ucs] != ["UC1", "UC2", "UC3", "UC4", "UC5"]:
            errors.append(f"{path.name}: needs exactly UC1 to UC5 in order")
        for uc in ucs:
            check_use_case(number, uc, errors)
        lobs.append(doc)
    if paths is None:
        ids = {u["id"] for d in lobs for u in d.get("use_cases", []) if isinstance(u, dict) and "id" in u}
        for d in lobs:
            for u in d.get("use_cases", []):
                for link in u.get("links_to", []):
                    if link not in ids:
                        errors.append(f"{u.get('id')}: links_to names unknown flow {link!r}")
    return lobs, errors


def main(argv: list[str]) -> int:
    # Only files that already sit in flows/data can be chosen, by name, so no argument can point
    # the check at a path elsewhere on disk.
    known = {p.name: p for p in DATA_DIR.glob("*.json")}
    paths = []
    for arg in argv:
        name = Path(arg).name
        if name not in known:
            print(f"ERROR {name}: not a data file in flows/data")
            return 1
        paths.append(known[name])
    lobs, errors = load_all(paths or None)
    for e in errors:
        print("ERROR", e)
    count = sum(len(d.get("use_cases", [])) for d in lobs)
    print(f"{len(lobs)} line(s) of business, {count} use case(s), {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
