"""Resolve lab controls through Secure Controls Framework (SCF) crosswalk data.

Offline-first: uses mappings/scf-cache/. Optional online refresh via SCF_API_BASE.
Attribution: SCF CC BY-ND 4.0 — https://securecontrolsframework.com
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MAP = ROOT / "mappings" / "lab-control-scf.json"
CACHE_DIR = ROOT / "mappings" / "scf-cache"
DEFAULT_BASE = os.environ.get("SCF_API_BASE", "").rstrip("/")

# SCF crosswalk sheets resolved from each hub control.
FRAMEWORK_KEYS = (
    "general-aicpa-tsc-2017",
    "general-nist-800-53-r5-2",
    "usa-federal-gsa-fedramp-5-mod",
    "general-iso-42001-2023",
    "general-nist-100-1-ai-rmf",
)

# Report key ← SCF crosswalk id (overlays like KSI/CR26/AIUC-1 are separate).
SCF_BINDING_KEYS = {
    "SOC2_TSC_2017": "general-aicpa-tsc-2017",
    "NIST_800_53_R5": "general-nist-800-53-r5-2",
    "FedRAMP_Rev5_Moderate": "usa-federal-gsa-fedramp-5-mod",
    "ISO_42001_2023": "general-iso-42001-2023",
    "NIST_AI_RMF_100_1": "general-nist-100-1-ai-rmf",
}


def load_lab_map(path: Path = DEFAULT_MAP) -> dict[str, Any]:
    return json.loads(path.read_text())


def _http_get_json(url: str, timeout: float = 60.0) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "neo-governance-grc-agent/scf-mapper"})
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


def _cache_has_all_frameworks(compact: dict[str, Any]) -> bool:
    cross = compact.get("crosswalks") or {}
    return all(k in cross for k in FRAMEWORK_KEYS)


def fetch_scf_control(
    control_id: str,
    base: str | None = None,
    use_cache: bool = True,
    *,
    force: bool = False,
) -> dict[str, Any]:
    """Fetch a control from SCF API (if configured) and cache a compact offline copy."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / "controls" / f"{control_id}.json"
    api_base = (base if base is not None else DEFAULT_BASE) or ""
    if use_cache and not force and cache_path.exists():
        cached = json.loads(cache_path.read_text())
        if _cache_has_all_frameworks(cached):
            return cached
    if not api_base:
        if cache_path.exists():
            return json.loads(cache_path.read_text())
        raise RuntimeError(
            f"SCF cache miss for {control_id} and SCF_API_BASE is unset. "
            "Populate mappings/scf-cache/ or set SCF_API_BASE for online refresh."
        )
    data = _http_get_json(f"{api_base}/controls/{control_id}.json")
    compact = compact_control(data)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(compact, indent=2) + "\n")
    return compact


def resolve_lab_control(
    entry: dict[str, Any],
    *,
    base: str | None = None,
    use_cache: bool = True,
    offline: bool = False,
) -> dict[str, Any]:
    hubs: list[dict[str, Any]] = []
    bindings: dict[str, set[str]] = {k: set() for k in SCF_BINDING_KEYS}
    api_base = base if base is not None else DEFAULT_BASE

    for hub_id in entry.get("scf_hubs") or []:
        try:
            if offline:
                cache_path = CACHE_DIR / "controls" / f"{hub_id}.json"
                if not cache_path.exists():
                    hubs.append({"control_id": hub_id, "error": "offline_cache_miss"})
                    continue
                compact = json.loads(cache_path.read_text())
                if not _cache_has_all_frameworks(compact):
                    hubs.append(
                        {
                            "control_id": hub_id,
                            "error": "offline_cache_stale_missing_ai_framework_keys",
                        }
                    )
                    continue
            else:
                compact = fetch_scf_control(hub_id, base=api_base, use_cache=use_cache)
            hubs.append(compact)
            cw = compact.get("crosswalks") or {}
            for report_key, scf_key in SCF_BINDING_KEYS.items():
                bindings[report_key].update(cw.get(scf_key) or [])
        except urllib.error.HTTPError as exc:
            hubs.append({"control_id": hub_id, "error": f"http_{exc.code}"})
        except Exception as exc:  # noqa: BLE001 — surface resolver errors in report
            hubs.append({"control_id": hub_id, "error": str(exc)})

    return {
        "lab_control": entry["id"],
        "title": entry.get("title"),
        "scf_hubs": hubs,
        "framework_bindings": {
            **{k: sorted(v) for k, v in bindings.items()},
            "FedRAMP_20x_KSI": list(entry.get("ksi") or []),
            "FedRAMP_CR26": list(entry.get("cr26") or []),
            "AIUC_1": list(entry.get("aiuc1") or []),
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
    api_base = base if base is not None else (lab_map.get("scf_api_base") or DEFAULT_BASE)
    controls = [
        resolve_lab_control(entry, base=api_base or None, offline=offline)
        for entry in lab_map["lab_controls"]
    ]
    return {
        "schema": "ai-grc.scf-satisfaction.v1",
        "attribution": lab_map.get("attribution"),
        "scf_api_base": api_base or None,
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
