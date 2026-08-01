"""CLI demos for Meridian adapter integration."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow running as module from lab root
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from practice.meridian_adapter import LabMeridianAdapter, SUPPORTED_HOOKS  # noqa: E402
from practice.meridian_adapter.tracer_bridge import demo_block_sanctioned, govern_scenario  # noqa: E402


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="Meridian 7-hook lab adapter demos")
    p.add_argument("--mode", default="stub", choices=["stub", "live"])
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("proof")
    g = sub.add_parser("govern-tracer")
    g.add_argument("--scenario", default="happy")
    sub.add_parser("demo-sanction")
    sub.add_parser("hooks")

    args = p.parse_args(argv)
    if args.cmd == "hooks":
        print(json.dumps({"supported_hooks": SUPPORTED_HOOKS}, indent=2))
        return
    if args.cmd == "proof":
        adapter = LabMeridianAdapter(mode=args.mode)
        print(json.dumps(adapter.adapter_proof(), indent=2))
        return
    if args.cmd == "govern-tracer":
        result = govern_scenario(args.scenario, mode=args.mode)
        print(json.dumps(result, indent=2))
        return
    if args.cmd == "demo-sanction":
        print(json.dumps(demo_block_sanctioned(mode=args.mode), indent=2))
        return
    raise SystemExit(args.cmd)


if __name__ == "__main__":
    main()
