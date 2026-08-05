"""CLI: map lab controls via SCF API → SOC2 / 800-53 / FedRAMP / ISO 42001 / AI RMF / AIUC-1."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from practice.scf_mapper import (
    CACHE_DIR,
    DEFAULT_MAP,
    ROOT,
    build_satisfaction_report,
    fetch_scf_control,
    load_lab_map,
    write_report,
)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("map", help="Resolve all lab controls through SCF and write report")
    m.add_argument("--offline", action="store_true", help="Use mappings/scf-cache only")
    m.add_argument(
        "--out",
        type=Path,
        default=ROOT / "mappings" / "framework-satisfaction.json",
        help="Output satisfaction report",
    )
    m.add_argument("--map-file", type=Path, default=DEFAULT_MAP)

    c = sub.add_parser("cache-hubs", help="Prefetch SCF hub controls into local cache")
    c.add_argument("--map-file", type=Path, default=DEFAULT_MAP)
    c.add_argument(
        "--force",
        action="store_true",
        help="Re-fetch from API even when a cache file exists",
    )

    s = sub.add_parser("show", help="Print one lab control satisfaction block")
    s.add_argument("lab_control_id")
    s.add_argument("--offline", action="store_true")
    s.add_argument("--map-file", type=Path, default=DEFAULT_MAP)

    args = p.parse_args(argv)
    lab_map = load_lab_map(args.map_file)

    if args.cmd == "cache-hubs":
        hubs = sorted({h for e in lab_map["lab_controls"] for h in e.get("scf_hubs") or []})
        ok = 0
        for hub in hubs:
            fetch_scf_control(
                hub,
                base=lab_map.get("scf_api_base"),
                force=args.force,
            )
            ok += 1
            print(f"cached {hub}")
        print(f"cached {ok} hubs → {CACHE_DIR / 'controls'}")
        return 0

    if args.cmd == "map":
        report = build_satisfaction_report(lab_map, offline=args.offline)
        path = write_report(report, args.out)
        print(json.dumps(report["summary"], indent=2))
        print(f"wrote {path}")
        if report["summary"]["scf_hubs_errors"]:
            return 2
        return 0

    if args.cmd == "show":
        entry = next((e for e in lab_map["lab_controls"] if e["id"] == args.lab_control_id), None)
        if not entry:
            print(f"unknown lab control: {args.lab_control_id}", file=sys.stderr)
            return 1
        from practice.scf_mapper import resolve_lab_control

        block = resolve_lab_control(
            entry,
            base=lab_map.get("scf_api_base"),
            offline=args.offline,
        )
        print(json.dumps(block, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
