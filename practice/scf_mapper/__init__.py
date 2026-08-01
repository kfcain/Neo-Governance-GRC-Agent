"""Resolve lab controls through the Secure Controls Framework (SCF) static API.

API: https://hackidle.github.io/scf-api/ (ethanolivertroy / hackIDLE)
Attribution: SCF CC BY-ND 4.0 — https://securecontrolsframework.com
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MAP = ROOT / "mappings" / "lab-control-scf.json"
CACHE_DIR = ROOT / "mappings" / "scf-cache"
DEFAULT_BASE = "https://hackidle.github.io/scf-api/api"

FRAMEWORK_KEYS = (
    "general-aicpa-tsc-2017",
    "general-nist-800-53-r5-2",
    "usa-federal-gsa-fedramp-5-mod",
)


def load_lab_map(path: Path = DEFAULT_MAP) -> dict[str, Any]:
    return json.loads(path.read_text())


def _http_get_json(url: str, timeout: float = 60.0) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "ai-grc-governance-lab/scf-mapper"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compact_control(raw: dict[str, Any]) -> dict[str, Any]:
    cross = raw.get("crosswalks") or {}
    return {
        "control_id": raw.get("control_id"),
        "title": raw.get("title"),
        "family": raw.get("family"),
        "description": raw.get("description"),
        "scf_question": raw.get("scf_question"),
        "evidence_requests": raw.get("evidence_requests") or [],
        "crosswalks": {k: cross.get(k) or [] for k in FRAMEWORK_KEYS},
    }


def fetch_scf_control(control_id: str, base: str = DEFAULT_BASE, use_cache: bool = True) -> dict[str, Any]:
    """Fetch a control from SCF API and cache a compact offline copy."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / "controls" / f"{control_id}.json"
    if use_cache and cache_path.exists():
        return json.loads(cache_path.read_text())
    data = _http_get_json(f"{base}/controls/{control_id}.json")
    compact = compact_control(data)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(compact, indent=2) + "\n")
    return compact


def resolve_lab_control(
    entry: dict[str, Any],
    *,
    base: str = DEFAULT_BASE,
    use_cache: bool = True,
    offline: bool = False,
) -> dict[str, Any]:
    hubs: list[dict[str, Any]] = []
    soc2: set[str] = set()
    nist: set[str] = set()
    fedramp: set[str] = set()

    for hub_id in entry.get("scf_hubs") or []:
        try:
            if offline:
                cache_path = CACHE_DIR / "controls" / f"{hub_id}.json"
                if not cache_path.exists():
                    hubs.append({"control_id": hub_id, "error": "offline_cache_miss"})
                    continue
                compact = json.loads(cache_path.read_text())
            else:
                compact = fetch_scf_control(hub_id, base=base, use_cache=use_cache)
            hubs.append(compact)
            cw = compact.get("crosswalks") or {}
            soc2.update(cw.get("general-aicpa-tsc-2017") or [])
            nist.update(cw.get("general-nist-800-53-r5-2") or [])
            fedramp.update(cw.get("usa-federal-gsa-fedramp-5-mod") or [])
        except urllib.error.HTTPError as exc:
            hubs.append({"control_id": hub_id, "error": f"http_{exc.code}"})
        except Exception as exc:  # noqa: BLE001 — surface resolver errors in report
            hubs.append({"control_id": hub_id, "error": str(exc)})

    return {
        "lab_control": entry["id"],
        "title": entry.get("title"),
        "scf_hubs": hubs,
        "framework_bindings": {
            "SOC2_TSC_2017": sorted(soc2),
            "NIST_800_53_R5": sorted(nist),
            "FedRAMP_Rev5_Moderate": sorted(fedramp),
            "FedRAMP_20x_KSI": list(entry.get("ksi") or []),
            "FedRAMP_CR26": list(entry.get("cr26") or []),
        },
        "satisfy_how": entry.get("satisfy_how") or [],
    }


def build_satisfaction_report(
    lab_map: dict[str, Any] | None = None,
    *,
    offline: bool = False,
    base: str | None = None,
) -> dict[str, Any]:
    lab_map = lab_map or load_lab_map()
    api_base = base or lab_map.get("scf_api_base") or DEFAULT_BASE
    controls = [
        resolve_lab_control(entry, base=api_base, offline=offline) for entry in lab_map["lab_controls"]
    ]
    return {
        "schema": "ai-grc.scf-satisfaction.v1",
        "attribution": lab_map.get("attribution"),
        "scf_api_base": api_base,
        "offline": offline,
        "frameworks": lab_map.get("frameworks"),
        "controls": controls,
        "summary": {
            "lab_controls": len(controls),
            "scf_hubs_resolved": sum(1 for c in controls for h in c["scf_hubs"] if "error" not in h),
            "scf_hubs_errors": sum(1 for c in controls for h in c["scf_hubs"] if "error" in h),
        },
    }


def write_report(report: dict[str, Any], dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(report, indent=2) + "\n")
    return dest
