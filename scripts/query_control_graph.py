#!/usr/bin/env python3
"""Query the control graph: path from job → risks → controls → frameworks."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict, deque
from pathlib import Path

GRAPH = Path(__file__).resolve().parents[1] / "mappings" / "control-graph.json"


def load():
    return json.loads(GRAPH.read_text())


def index(graph):
    nodes = {n["id"]: n for n in graph["nodes"]}
    out = defaultdict(list)
    inn = defaultdict(list)
    for e in graph["edges"]:
        out[e["source"]].append(e)
        inn[e["target"]].append(e)
    return nodes, out, inn


def neighbors(out, node_id, edge_type=None):
    for e in out.get(node_id, []):
        if edge_type is None or e["type"] == edge_type:
            yield e


def role_brief(job_id: str) -> dict:
    graph = load()
    nodes, out, inn = index(graph)
    if job_id not in nodes:
        raise SystemExit(f"Unknown node {job_id}")
    mapped = [e["target"] for e in neighbors(out, job_id, "maps_to_role")]
    controls = [n for n in mapped if n.startswith("control:")]
    risks = [n for n in mapped if n.startswith("risk:")]
    assets = [n for n in mapped if n.startswith("asset:")]
    frameworks = set()
    for c in controls:
        for e in neighbors(out, c, "binds_to"):
            frameworks.add(e["target"])
    return {
        "job": nodes[job_id],
        "directly_mapped": [nodes[n] for n in mapped],
        "controls": [nodes[c] for c in controls],
        "frameworks_via_controls": [nodes[f] for f in sorted(frameworks)],
        "risks": [nodes[r] for r in risks],
        "assets": [nodes[a] for a in assets],
    }


def control_story(control_id: str) -> dict:
    graph = load()
    nodes, out, inn = index(graph)
    if control_id not in nodes:
        raise SystemExit(f"Unknown node {control_id}")
    mitigates = [e["target"] for e in neighbors(out, control_id, "mitigates")]
    protects = [e["target"] for e in neighbors(out, control_id, "protects")]
    produces = [e["target"] for e in neighbors(out, control_id, "produces")]
    binds = [e["target"] for e in neighbors(out, control_id, "binds_to")]
    validators = [e["source"] for e in inn.get(control_id, []) if e["type"] == "validates"]
    return {
        "control": nodes[control_id],
        "validated_by": [nodes[v] for v in validators],
        "mitigates": [nodes[m] for m in mitigates],
        "protects": [nodes[p] for p in protects],
        "produces": [nodes[p] for p in produces],
        "binds_to": [nodes[b] for b in binds],
    }


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("role")
    r.add_argument("job_id", choices=["job:plaid-grc", "job:zscaler-ai"])
    c = sub.add_parser("control")
    c.add_argument("control_id", choices=["control:CTRL-AI-TRACE-001", "control:CTRL-AI-REDACT-001"])
    sub.add_parser("list")
    args = p.parse_args()
    if args.cmd == "role":
        print(json.dumps(role_brief(args.job_id), indent=2))
    elif args.cmd == "control":
        print(json.dumps(control_story(args.control_id), indent=2))
    elif args.cmd == "list":
        g = load()
        by = defaultdict(list)
        for n in g["nodes"]:
            by[n["type"]].append(n["id"])
        print(json.dumps(by, indent=2))


if __name__ == "__main__":
    main()
