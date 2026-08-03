#!/usr/bin/env python3
"""CR26 documentation control CLI.

Automates FedRAMP CR26 package hygiene (scope, CPO, SDR, SCG) while preserving
git-history evidence that system changes and documentation stay aligned with
requirements.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

SCOPE_PATH = ROOT / "scope" / "inventory.json"
CPO_PATH = ROOT / "package" / "cpo" / "cpo.json"
SDR_PATH = ROOT / "package" / "sdr" / "sdr.json"
SCG_PATH = ROOT / "package" / "scg" / "scg.json"
LEDGER_PATH = ROOT / "changes" / "ledger.json"
RECORDS_DIR = ROOT / "changes" / "records"
META_DIR = ROOT / "package" / "metadata"
RENDER_DIR = ROOT / "rendered"
SYSTEM_DIR = ROOT / "fixtures" / "system"

SCHEMA_MAP = {
    "scope": ROOT / "schemas" / "scope.schema.json",
    "scg": ROOT / "schemas" / "scg.schema.json",
    "change-record": ROOT / "schemas" / "change-record.schema.json",
    "package-metadata": ROOT / "schemas" / "package-metadata.schema.json",
}


class Finding(Exception):
    pass


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def dump_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=False)
        f.write("\n")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def try_import_jsonschema():
    try:
        import jsonschema
        from jsonschema import Draft202012Validator

        return jsonschema, Draft202012Validator
    except ImportError:
        return None, None


def validate_against_schema(instance: Any, schema_path: Path, label: str, errors: list[str]) -> None:
    _, Draft202012Validator = try_import_jsonschema()
    if Draft202012Validator is None:
        errors.append(f"{label}: jsonschema not installed; structural schema check skipped")
        return
    schema = load_json(schema_path)
    validator = Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(instance), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "(root)"
        errors.append(f"{label}: schema {loc}: {err.message}")


def collect_scope_ids(scope: dict[str, Any]) -> set[str]:
    ids: set[str] = set()
    for key in ("platforms", "assets", "informationResources", "informationFlows", "thirdParties"):
        for item in scope.get(key, []) or []:
            ids.add(item["id"])
    return ids


def extract_scope_refs(obj: Any, found: set[str] | None = None) -> set[str]:
    if found is None:
        found = set()
    pattern = re.compile(r"^(PLT|AST|IR|FLOW|TPR)-[A-Z0-9-]+$")
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in {
                "id",
                "scopeIds",
                "scopeAssetIds",
                "platformId",
                "assetIds",
                "fromAssetId",
                "toAssetId",
                "relatedAssetIds",
                "platforms",
                "assets",
                "informationResources",
                "informationFlows",
            } or k.endswith("Id") or k.endswith("Ids"):
                if isinstance(v, str) and pattern.match(v):
                    found.add(v)
                elif isinstance(v, list):
                    for item in v:
                        if isinstance(item, str) and pattern.match(item):
                            found.add(item)
            extract_scope_refs(v, found)
    elif isinstance(obj, list):
        for item in obj:
            extract_scope_refs(item, found)
    return found


def parse_simple_yaml(path: Path) -> dict[str, Any]:
    """Minimal YAML subset parser for fixture key: value files (no nested maps)."""
    data: dict[str, Any] = {}
    current_list_key: str | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line.startswith("  - "):
            if current_list_key is None:
                raise Finding(f"orphan list item in {path}")
            item = line[4:].strip().strip('"').strip("'")
            data.setdefault(current_list_key, []).append(_coerce_yaml_scalar(item))
            continue
        if ":" not in line:
            raise Finding(f"cannot parse line in {path}: {raw}")
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val == "":
            current_list_key = key
            data[key] = []
        else:
            current_list_key = None
            data[key] = _coerce_yaml_scalar(val)
    return data


def _coerce_yaml_scalar(val: str) -> Any:
    """Coerce unquoted YAML scalars; preserve quoted values as strings."""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False
    try:
        if "." in val:
            return float(val)
        return int(val)
    except ValueError:
        return val


def validate_scope(errors: list[str]) -> dict[str, Any]:
    scope = load_json(SCOPE_PATH)
    validate_against_schema(scope, SCHEMA_MAP["scope"], "scope", errors)
    ids = collect_scope_ids(scope)
    # uniqueness
    seen: dict[str, str] = {}
    for section in ("platforms", "assets", "informationResources", "informationFlows", "thirdParties"):
        for item in scope.get(section, []) or []:
            i = item["id"]
            if i in seen:
                errors.append(f"scope: duplicate id {i} in {section} and {seen[i]}")
            seen[i] = section
    platform_ids = {p["id"] for p in scope["platforms"]}
    asset_ids = {a["id"] for a in scope["assets"]}
    for asset in scope["assets"]:
        if asset["platformId"] not in platform_ids:
            errors.append(f"scope: asset {asset['id']} references unknown platform {asset['platformId']}")
        for p in asset.get("systemPaths", []):
            path = ROOT / p
            if not path.exists():
                errors.append(f"scope: asset {asset['id']} systemPath missing: {p}")
    for ir in scope.get("informationResources", []):
        for aid in ir["assetIds"]:
            if aid not in asset_ids:
                errors.append(f"scope: IR {ir['id']} references unknown asset {aid}")
    for flow in scope.get("informationFlows", []):
        if flow["fromAssetId"] not in asset_ids:
            errors.append(f"scope: flow {flow['id']} unknown fromAssetId")
        if flow["toAssetId"] not in asset_ids:
            errors.append(f"scope: flow {flow['id']} unknown toAssetId")
    return scope


def validate_package(errors: list[str], scope: dict[str, Any]) -> None:
    scope_ids = collect_scope_ids(scope)
    cpo = load_json(CPO_PATH)
    sdr = load_json(SDR_PATH)
    scg = load_json(SCG_PATH)

    # Local SCG schema is authoritative for this repo. Official FedRAMP CPO/SDR schemas
    # are stored under schemas/ for reference; required-field checks run locally because
    # those schemas $ref remote common definitions.
    validate_against_schema(scg, SCHEMA_MAP["scg"], "scg", errors)
    for field in ("serviceIdentification", "serviceProperties", "contactInformation"):
        if field not in cpo:
            errors.append(f"cpo: missing required field {field}")
    for field in ("certificationPackageOverviewUri", "fedRampRequirements"):
        if field not in sdr:
            errors.append(f"sdr: missing required field {field}")
    if not isinstance(sdr.get("fedRampRequirements"), list) or not sdr["fedRampRequirements"]:
        errors.append("sdr: fedRampRequirements must be a non-empty array")

    for label, doc in ("cpo", cpo), ("sdr", sdr), ("scg", scg):
        refs = extract_scope_refs(doc)
        # filter refs that are clearly scope IDs
        bad = sorted(r for r in refs if r not in scope_ids and re.match(r"^(PLT|AST|IR|FLOW|TPR)-", r))
        for b in bad:
            errors.append(f"{label}: references out-of-scope id {b}")

    # SCG settings must match system fixtures
    for setting in scg["settings"]:
        for sid in setting["scopeIds"]:
            if sid not in scope_ids:
                errors.append(f"scg: setting {setting['id']} unknown scope id {sid}")
        sys_path = setting.get("systemPath")
        key = setting.get("configKey")
        if sys_path and key:
            path = ROOT / sys_path
            if not path.exists():
                errors.append(f"scg: setting {setting['id']} missing systemPath {sys_path}")
                continue
            cfg = parse_simple_yaml(path)
            if key not in cfg:
                errors.append(f"scg: setting {setting['id']} configKey {key} not in {sys_path}")
            elif cfg[key] != setting["secureDefault"]:
                errors.append(
                    f"scg: setting {setting['id']} secureDefault {setting['secureDefault']!r} "
                    f"!= system {cfg[key]!r} at {sys_path}:{key}"
                )

    # Metadata envelopes
    for artifact, content_path in (
        ("scope", SCOPE_PATH),
        ("cpo", CPO_PATH),
        ("sdr", SDR_PATH),
        ("scg", SCG_PATH),
    ):
        meta_path = META_DIR / f"{artifact}.meta.json"
        if not meta_path.exists():
            errors.append(f"metadata: missing {meta_path.relative_to(ROOT)}")
            continue
        meta = load_json(meta_path)
        validate_against_schema(meta, SCHEMA_MAP["package-metadata"], f"metadata:{artifact}", errors)
        actual = sha256_file(content_path)
        if meta.get("contentSha256") != actual:
            errors.append(
                f"metadata:{artifact}: contentSha256 mismatch "
                f"(meta={meta.get('contentSha256')}, actual={actual})"
            )
        if meta.get("scopeVersion") != scope["metadata"]["version"] and artifact != "scope":
            errors.append(
                f"metadata:{artifact}: scopeVersion {meta.get('scopeVersion')} "
                f"!= scope {scope['metadata']['version']}"
            )


def load_change_records() -> list[dict[str, Any]]:
    records = []
    if not RECORDS_DIR.exists():
        return records
    for path in sorted(RECORDS_DIR.glob("CHG-*.json")):
        records.append(load_json(path))
    return records


def validate_change_ledger(errors: list[str], scope: dict[str, Any]) -> None:
    scope_ids = collect_scope_ids(scope)
    records = load_change_records()
    if not records:
        errors.append("changes: no change records found")
        return
    ids = []
    for rec in records:
        validate_against_schema(rec, SCHEMA_MAP["change-record"], f"change:{rec.get('id','?')}", errors)
        ids.append(rec["id"])
        for sid in rec["scopeIds"]:
            if sid not in scope_ids:
                errors.append(f"change:{rec['id']}: unknown scope id {sid}")
        for ev in rec["evidence"]:
            loc = ROOT / ev["location"]
            if rec["status"] in {"proposed", "in-progress"}:
                if not loc.exists():
                    errors.append(f"change:{rec['id']}: evidence missing {ev['location']}")
                else:
                    actual = sha256_file(loc)
                    if actual != ev["sha256"]:
                        errors.append(
                            f"change:{rec['id']}: evidence hash mismatch for {ev['location']} "
                            "(open records must match tip-of-tree)"
                        )
            else:
                # Closed/rejected records are point-in-time. Tip-of-tree may move;
                # git history plus afterHash fields preserve the snapshot.
                if not ev.get("sha256") or len(ev["sha256"]) != 64:
                    errors.append(f"change:{rec['id']}: evidence missing sha256 for {ev['location']}")
        for sc in rec.get("systemChanges", []):
            if rec["status"] == "closed" and sc.get("afterHash"):
                # Internal consistency: if evidence cites the same path, hashes must agree.
                for ev in rec["evidence"]:
                    if ev["location"] == sc["path"] and ev["sha256"] != sc["afterHash"]:
                        errors.append(
                            f"change:{rec['id']}: afterHash/evidence mismatch for {sc['path']}"
                        )
        if rec["status"] == "closed" and not rec.get("closedAt"):
            errors.append(f"change:{rec['id']}: closed without closedAt")

    if LEDGER_PATH.exists():
        ledger = load_json(LEDGER_PATH)
        ledger_ids = [e["id"] for e in ledger.get("entries", [])]
        if sorted(ledger_ids) != sorted(ids):
            errors.append("changes: ledger.json entries do not match records/ directory")
    else:
        errors.append("changes: missing ledger.json")


def system_paths_from_scope(scope: dict[str, Any]) -> set[str]:
    paths: set[str] = set()
    for asset in scope["assets"]:
        for p in asset.get("systemPaths", []):
            paths.add(p)
    return paths


def check_alignment(errors: list[str], scope: dict[str, Any]) -> None:
    """Every system fixture path must be covered by at least one non-rejected change record."""
    records = [r for r in load_change_records() if r["status"] != "rejected"]
    covered: set[str] = set()
    for rec in records:
        for sc in rec["systemChanges"]:
            covered.add(sc["path"])
    required = system_paths_from_scope(scope)
    missing = sorted(required - covered)
    for path in missing:
        errors.append(f"alignment: system path {path} has no change record coverage")

    # Open material divergence: if SCG and system disagree, must have in-progress change
    scg = load_json(SCG_PATH)
    divergences = []
    for setting in scg["settings"]:
        sys_path = setting.get("systemPath")
        key = setting.get("configKey")
        if not sys_path or not key:
            continue
        path = ROOT / sys_path
        if not path.exists():
            continue
        cfg = parse_simple_yaml(path)
        if key in cfg and cfg[key] != setting["secureDefault"]:
            divergences.append(setting["id"])
    if divergences:
        open_recs = [r for r in records if r["status"] in {"proposed", "in-progress"}]
        if not open_recs:
            errors.append(
                "alignment: SCG/system divergence for "
                + ", ".join(divergences)
                + " without an open change record"
            )


def refresh_metadata(source: str = "cr26_docctl refresh-metadata") -> None:
    scope = load_json(SCOPE_PATH)
    mapping = {
        "scope": SCOPE_PATH,
        "cpo": CPO_PATH,
        "sdr": SDR_PATH,
        "scg": SCG_PATH,
    }
    META_DIR.mkdir(parents=True, exist_ok=True)
    for artifact, path in mapping.items():
        version = (
            scope["metadata"]["version"]
            if artifact == "scope"
            else (
                load_json(SCG_PATH)["metadata"]["version"]
                if artifact == "scg"
                else scope["metadata"]["version"]
            )
        )
        if artifact == "cpo":
            # CPO has no embedded version; use metadata file or scope version
            existing = META_DIR / "cpo.meta.json"
            version = load_json(existing)["version"] if existing.exists() else scope["metadata"]["version"]
        if artifact == "sdr":
            existing = META_DIR / "sdr.meta.json"
            version = load_json(existing)["version"] if existing.exists() else scope["metadata"]["version"]
        meta = {
            "artifact": artifact,
            "version": version if artifact != "scope" else scope["metadata"]["version"],
            "lastUpdated": utc_now(),
            "sourceOfUpdate": source,
            "contentPath": str(path.relative_to(ROOT)),
            "contentSha256": sha256_file(path),
            "scopeVersion": scope["metadata"]["version"],
            "humanReadablePath": f"rendered/{artifact}.md" if artifact != "scope" else "rendered/scope.md",
            "responsibleOfficial": {
                "name": "Kyle Cain",
                "title": "Responsible Official / Package Owner",
                "email": "cainfkyle@gmail.com",
            },
            "relatedChangeRecordIds": [],
        }
        # preserve related change ids if present
        existing_path = META_DIR / f"{artifact}.meta.json"
        if existing_path.exists():
            old = load_json(existing_path)
            meta["relatedChangeRecordIds"] = old.get("relatedChangeRecordIds", [])
            if artifact in {"cpo", "sdr"} and "version" in old:
                meta["version"] = old["version"]
        if artifact == "scg":
            meta["version"] = load_json(SCG_PATH)["metadata"]["version"]
        if artifact == "scope":
            meta["version"] = scope["metadata"]["version"]
        dump_json(existing_path, meta)


def rebuild_ledger() -> None:
    records = load_change_records()
    entries = []
    for rec in records:
        entries.append(
            {
                "id": rec["id"],
                "title": rec["title"],
                "status": rec["status"],
                "openedAt": rec["openedAt"],
                "closedAt": rec.get("closedAt"),
                "changeType": rec["changeType"],
                "requirementIds": rec["requirementIds"],
                "scopeIds": rec["scopeIds"],
                "recordPath": f"changes/records/{rec['id']}.json",
                "recordSha256": sha256_file(RECORDS_DIR / f"{rec['id']}.json"),
            }
        )
    ledger = {
        "version": "1.0.0",
        "lastUpdated": utc_now(),
        "description": "Index of CR26 documentation/system change records. Git history is the immutable audit trail; this ledger is the queryable tip-of-tree index.",
        "entries": entries,
    }
    dump_json(LEDGER_PATH, ledger)


def render_all() -> None:
    scope = load_json(SCOPE_PATH)
    cpo = load_json(CPO_PATH)
    sdr = load_json(SDR_PATH)
    scg = load_json(SCG_PATH)
    RENDER_DIR.mkdir(parents=True, exist_ok=True)

    scope_md = [
        "# Minimum Assessment Scope",
        "",
        f"**Service:** {scope['metadata']['serviceAcronym']}  ",
        f"**Version:** {scope['metadata']['version']}  ",
        f"**Class:** {scope['metadata']['certificationClass']} ({scope['metadata']['certificationType']})  ",
        f"**Updated:** {scope['metadata']['lastUpdated']}",
        "",
        scope["metadata"].get("boundarySummary", ""),
        "",
        "## Platforms",
        "",
    ]
    for p in scope["platforms"]:
        scope_md.append(f"- `{p['id']}` — {p['name']} ({p['role']})")
    scope_md += ["", "## Assets", ""]
    for a in scope["assets"]:
        scope_md.append(f"- `{a['id']}` — {a['name']} on `{a['platformId']}` (inBoundary={a['inBoundary']})")
    scope_md += ["", "## Information Resources", ""]
    for ir in scope["informationResources"]:
        scope_md.append(f"- `{ir['id']}` — {ir['name']} [{ir['category']}]")
    scope_md += ["", "## Information Flows", ""]
    for fl in scope["informationFlows"]:
        enc = "encrypted" if fl["encryptedInTransit"] else "NOT encrypted"
        scope_md.append(f"- `{fl['id']}` — {fl['fromAssetId']} → {fl['toAssetId']} ({enc})")
    (RENDER_DIR / "scope.md").write_text("\n".join(scope_md) + "\n", encoding="utf-8")

    cpo_md = [
        "# Certification Package Overview",
        "",
        f"**Provider:** {cpo['serviceIdentification']['providerName']}  ",
        f"**Service:** {cpo['serviceIdentification']['serviceName']} (`{cpo['serviceIdentification']['serviceAcronym']}`)  ",
        f"**Type:** {cpo['serviceIdentification']['certificationType']}",
        "",
        cpo["serviceIdentification"]["serviceDescription"],
        "",
        "## Minimum Assessment Scope Reference",
        "",
        f"Authoritative inventory: `{cpo['minimumAssessmentScope']['reference']}`",
        "",
    ]
    (RENDER_DIR / "cpo.md").write_text("\n".join(cpo_md) + "\n", encoding="utf-8")

    sdr_md = [
        "# Security Decision Record",
        "",
        f"CPO URI: `{sdr['certificationPackageOverviewUri']}`",
        "",
        "## FedRAMP Requirements",
        "",
    ]
    for req in sdr["fedRampRequirements"]:
        sdr_md.append(f"### {req['frrID']} — {req['frrImplementationStatus']}")
        for line in req["frrImplementation"]:
            sdr_md.append(f"- Implementation: {line}")
        for line in req.get("frrValidation", []):
            sdr_md.append(f"- Verification/Validation: {line}")
        sdr_md.append("")
    sdr_md += ["## Key Security Indicators", ""]
    for ksi in sdr.get("keySecurityIndicators", []):
        sdr_md.append(f"### {ksi['ksiId']} — {ksi['ksiImplementationStatus']}")
        for line in ksi["ksiImplementation"]:
            sdr_md.append(f"- {line}")
        if ksi.get("persistentCycle"):
            sdr_md.append(f"- Persistent cycle: {ksi['persistentCycle']}")
        sdr_md.append("")
    (RENDER_DIR / "sdr.md").write_text("\n".join(sdr_md) + "\n", encoding="utf-8")

    scg_md = [
        "# Secure Configuration Guide",
        "",
        f"**Version:** {scg['metadata']['version']}  ",
        f"**Updated:** {scg['metadata']['lastUpdated']}",
        "",
        scg["metadata"]["howToObtain"],
        "",
        "## Admin Account Lifecycle",
        "",
        f"- Access: {scg['adminAccountLifecycle']['access']}",
        f"- Configure: {scg['adminAccountLifecycle']['configure']}",
        f"- Operate: {scg['adminAccountLifecycle']['operate']}",
        f"- Decommission: {scg['adminAccountLifecycle']['decommission']}",
        f"- Top-level admin name: `{scg['adminAccountLifecycle']['accountNaming']['topLevelAdmin']}`",
        f"- Privileged name pattern: `{scg['adminAccountLifecycle']['accountNaming']['privileged']}`",
        "",
        "## Settings",
        "",
    ]
    for s in scg["settings"]:
        scg_md.append(
            f"- `{s['id']}` **{s['name']}** — default `{s['secureDefault']}` "
            f"(role={s['operatorRole']}; scope={', '.join(s['scopeIds'])})"
        )
        scg_md.append(f"  - Implication: {s['securityImplication']}")
    scg_md += ["", "## Release History", ""]
    for rel in scg["releaseHistory"]:
        scg_md.append(
            f"- `{rel['version']}` @ {rel['releasedAt']} — {rel['summary']} "
            f"(change {rel.get('changeRecordId')})"
        )
    (RENDER_DIR / "scg.md").write_text("\n".join(scg_md) + "\n", encoding="utf-8")


def cmd_validate(_: argparse.Namespace) -> int:
    errors: list[str] = []
    scope = validate_scope(errors)
    validate_package(errors, scope)
    validate_change_ledger(errors, scope)
    check_alignment(errors, scope)
    if errors:
        print("FAIL: CR26 documentation validation")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("PASS: scope, package, ledger, and alignment checks")
    return 0


def cmd_refresh(args: argparse.Namespace) -> int:
    render_all()
    rebuild_ledger()
    refresh_metadata(args.source or "cr26_docctl refresh")
    print("Refreshed rendered docs, ledger, and metadata hashes")
    return 0


def cmd_new_change(args: argparse.Namespace) -> int:
    RECORDS_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    existing = list(RECORDS_DIR.glob(f"CHG-{today}-*.json"))
    seq = len(existing) + 1
    change_id = f"CHG-{today}-{seq:03d}"
    system_paths = args.system_path or []
    doc_paths = args.doc_path or []
    scope_ids = args.scope_id or []
    req_ids = args.requirement or ["CM-2"]
    evidence_paths = args.evidence or system_paths[:1] or ["scope/inventory.json"]

    system_changes = []
    for p in system_paths:
        path = ROOT / p
        system_changes.append(
            {
                "path": p,
                "summary": args.system_summary or f"Update {p}",
                "beforeHash": None,
                "afterHash": sha256_file(path) if path.exists() else None,
            }
        )
    if not system_changes:
        system_changes = [
            {
                "path": "fixtures/system/",
                "summary": args.system_summary or "System change pending",
                "beforeHash": None,
                "afterHash": None,
            }
        ]

    document_changes = []
    for p in doc_paths:
        artifact = "other"
        if p.startswith("scope/"):
            artifact = "scope"
        elif "/cpo" in p:
            artifact = "cpo"
        elif "/sdr" in p:
            artifact = "sdr"
        elif "/scg" in p:
            artifact = "scg"
        elif p.startswith("rendered/"):
            artifact = "rendered"
        document_changes.append(
            {
                "artifact": artifact,
                "path": p,
                "summary": args.doc_summary or f"Update {p}",
                "beforeVersion": None,
                "afterVersion": None,
            }
        )
    if not document_changes:
        document_changes = [
            {
                "artifact": "sdr",
                "path": "package/sdr/sdr.json",
                "summary": args.doc_summary or "Documentation update pending",
                "beforeVersion": None,
                "afterVersion": None,
            }
        ]

    evidence = []
    for p in evidence_paths:
        path = ROOT / p
        if not path.exists():
            print(f"evidence path missing: {p}", file=sys.stderr)
            return 2
        evidence.append(
            {
                "kind": "config" if p.startswith("fixtures/") else "other",
                "location": p,
                "sha256": sha256_file(path),
                "capturedAt": utc_now(),
            }
        )

    if not scope_ids:
        scope = load_json(SCOPE_PATH)
        scope_ids = [scope["assets"][0]["id"]]

    rec = {
        "id": change_id,
        "title": args.title,
        "status": "in-progress",
        "openedAt": utc_now(),
        "closedAt": None,
        "openedBy": args.opened_by or "operator",
        "approvedBy": None,
        "changeType": args.change_type,
        "scopeIds": scope_ids,
        "requirementIds": req_ids,
        "systemChanges": system_changes,
        "documentChanges": document_changes,
        "rationale": args.rationale or "Pending rationale",
        "customerRiskIfNotDone": args.risk,
        "evidence": evidence,
        "git": {"openingCommit": None, "closingCommit": None, "relatedCommits": []},
        "notes": args.notes or "",
    }
    out = RECORDS_DIR / f"{change_id}.json"
    dump_json(out, rec)
    rebuild_ledger()
    print(f"Created {out.relative_to(ROOT)}")
    return 0


def cmd_hash_manifest(_: argparse.Namespace) -> int:
    paths = [
        SCOPE_PATH,
        CPO_PATH,
        SDR_PATH,
        SCG_PATH,
        LEDGER_PATH,
    ]
    paths += sorted(RECORDS_DIR.glob("CHG-*.json"))
    paths += sorted(SYSTEM_DIR.rglob("*"))
    manifest = {"generatedAt": utc_now(), "files": []}
    for path in paths:
        if path.is_file():
            manifest["files"].append(
                {"path": str(path.relative_to(ROOT)), "sha256": sha256_file(path)}
            )
    out = ROOT / "evidence" / "package-manifest.json"
    dump_json(out, manifest)
    print(f"Wrote {out.relative_to(ROOT)} ({len(manifest['files'])} files)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="CR26 documentation control")
    sub = p.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate", help="Validate scope, package, ledger, alignment")
    v.set_defaults(func=cmd_validate)

    r = sub.add_parser("refresh", help="Render docs, rebuild ledger, refresh metadata hashes")
    r.add_argument("--source", default="cr26_docctl refresh")
    r.set_defaults(func=cmd_refresh)

    n = sub.add_parser("new-change", help="Create a change record stub")
    n.add_argument("--title", required=True)
    n.add_argument("--change-type", default="maintenance")
    n.add_argument("--scope-id", action="append")
    n.add_argument("--requirement", action="append")
    n.add_argument("--system-path", action="append")
    n.add_argument("--doc-path", action="append")
    n.add_argument("--evidence", action="append")
    n.add_argument("--system-summary")
    n.add_argument("--doc-summary")
    n.add_argument("--rationale")
    n.add_argument("--risk")
    n.add_argument("--opened-by")
    n.add_argument("--notes")
    n.set_defaults(func=cmd_new_change)

    h = sub.add_parser("hash-manifest", help="Write evidence/package-manifest.json")
    h.set_defaults(func=cmd_hash_manifest)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
