"""CLI for evidence lake collection cycles.

Examples:
  PYTHONPATH=. python3 -m practice.evidence_lake cycle
  PYTHONPATH=. python3 -m practice.evidence_lake cycle --collector assurance_graph
  PYTHONPATH=. python3 -m practice.evidence_lake export-trust
"""

from __future__ import annotations

import argparse
import json
import sys

from practice.evidence_lake.collectors import COLLECTORS
from practice.evidence_lake.lake import EvidenceLake, ROOT
from practice.evidence_lake.scheduler import run_collection_cycle


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("cycle", help="Run collectors + evaluate controls/KSIs + export Trust Center")
    c.add_argument(
        "--collector",
        action="append",
        dest="collectors",
        choices=sorted(COLLECTORS),
        help="Limit to one or more collectors (repeatable)",
    )
    c.add_argument("--no-export", action="store_true", help="Skip academy/public/trust export")

    sub.add_parser("export-trust", help="Copy latest trust snapshot into academy/public/trust")
    sub.add_parser("list-runs", help="Print recent collection runs")
    sub.add_parser("show-eval", help="Print latest control evaluation")

    args = p.parse_args(argv)
    lake = EvidenceLake()

    if args.cmd == "cycle":
        result = run_collection_cycle(
            collectors=args.collectors,
            export_trust=not args.no_export,
        )
        print(json.dumps(result, indent=2))
        summary = result.get("evaluation_summary") or {}
        if summary.get("fail", 0) > 0:
            return 2
        return 0

    if args.cmd == "export-trust":
        path = lake.export_trust_center(ROOT / "academy" / "public" / "trust")
        print(path)
        return 0

    if args.cmd == "list-runs":
        print(json.dumps(lake.list_runs(limit=30), indent=2))
        return 0

    if args.cmd == "show-eval":
        ev = lake.latest_evaluation()
        if not ev:
            print("no evaluation yet", file=sys.stderr)
            return 1
        print(json.dumps(ev, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
