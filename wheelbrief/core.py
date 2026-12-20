"""Offline, exact-pin checks. This module never imports any inspected package."""

import gzip
import json
import re
from datetime import date
from pathlib import Path

DATA = json.loads(
    gzip.decompress(Path(__file__).with_name("data.json.gz").read_bytes())
)
SCOPE = "Recorded direct wheel metadata only. Dependencies, installation and native libraries unchecked."
PIN = re.compile(r"([A-Za-z0-9][A-Za-z0-9_.-]*)==([0-9]+(?:[.][0-9]+){1,3})")


def coverage():
    return dict(
        snapshot=DATA["snapshot"],
        scope=SCOPE,
        systems=DATA["systems"],
        end_of_life=DATA["lifecycle"]["versions"],
        versions={name: list(v) for name, v in DATA["releases"].items()},
    )


def parse(pins):
    if type(pins) != list or not 1 <= len(pins) <= 20:
        raise ValueError("Supply one to twenty exact pins.")
    parsed = {}
    for pin in pins:
        match = PIN.fullmatch(pin) if isinstance(pin, str) and len(pin) <= 120 else None
        if not match:
            raise ValueError("Expected package==version. No files, URLs or ranges.")
        name = re.sub(r"[-_.]+", "-", match[1].lower())
        if name in parsed:
            raise ValueError("Duplicate package. Use compare for upgrades.")
        parsed[name] = match[2]
    return parsed


def assess(pins, systems, through, proof=False):
    selected = parse(pins)
    if (
        not isinstance(systems, list)
        or not 1 <= len(systems) <= 4
        or any(s not in DATA["systems"] for s in systems)
    ):
        raise ValueError("Choose one to four system IDs from coverage.")
    if type(through) != str or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", through):
        raise ValueError("Use an ISO through date (YYYY-MM-DD).")
    horizon = date.fromisoformat(through)
    unknown = []
    rows = {}
    for name, v in selected.items():
        pin = name + "==" + v
        row = DATA["releases"].get(name, {}).get(v)
        if row:
            rows[pin] = row
        else:
            unknown.append(pin)
    result = dict(
        snapshot=DATA["snapshot"],
        scope=SCOPE,
        systems=sorted(set(systems)),
        through=through,
        checked=sorted(rows),
        unknown=sorted(unknown),
        eligible=[],
        gaps={},
        excluded_by_date=[],
    )
    if proof:
        result["proof"] = {
            pin: dict(url=r["source"], observed=r["at"], artifacts={})
            for pin, r in rows.items()
        }
        result["lifecycle"] = DATA["lifecycle"]
    for i, py in reversed(list(enumerate(DATA["python"]))):
        end = DATA["lifecycle"]["versions"][py]
        if not end or date.fromisoformat(end) <= horizon:
            result["excluded_by_date"].append(py)
            continue
        gaps = {}
        for s in result["systems"]:
            for pin, row in rows.items():
                n = row["matches"][s][i]
                if n is None:
                    gaps.setdefault(s, []).append(pin)
                if proof:
                    result["proof"][pin]["artifacts"].setdefault(py, {})[s] = (
                        None if n is None else row["files"][n]
                    )
        if gaps:
            result["gaps"][py] = gaps
        elif not unknown:
            result["eligible"].append(py)
    result["status"] = (
        "incomplete"
        if unknown
        else ("candidate" if result["eligible"] else "no_candidate")
    )
    return result


def compare(before, after, systems, through):
    if parse(before).keys() != parse(after).keys():
        raise ValueError("Pin the same package names on both sides.")
    old, new = [assess(p, systems, through) for p in (before, after)]
    if old["unknown"] or new["unknown"]:
        return dict(
            status="incomplete",
            unknown=sorted(set(old["unknown"] + new["unknown"])),
            snapshot=DATA["snapshot"],
        )

    def missing(r):
        return {
            (py, s, p.split("==")[0]): p
            for py, g in r["gaps"].items()
            for s, pins in g.items()
            for p in pins
        }

    def diff(x, y):
        return [
            dict(python=k[0], system=k[1], pin=x[k])
            for k in sorted(x.keys() - y.keys())
        ]

    a, b = missing(old), missing(new)
    return dict(
        status="compared",
        scope=SCOPE,
        snapshot=DATA["snapshot"],
        through=through,
        before=old["eligible"],
        after=new["eligible"],
        new_gaps=diff(b, a),
        resolved_gaps=diff(a, b),
    )
