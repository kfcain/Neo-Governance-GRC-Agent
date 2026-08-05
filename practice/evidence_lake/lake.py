"""Filesystem / S3-shaped storage for hashed evidence objects."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LAKE_ROOT = ROOT / "evidence" / "lake"
DEFAULT_TRUST_EXPORT = ROOT / "trust"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(obj: Any) -> bytes:
    return (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


class EvidenceLake:
    """Content-addressed lake with run indexes and Trust Center exports."""

    def __init__(self, root: Path | None = None) -> None:
        uri = os.environ.get("EVIDENCE_LAKE_URI", "")
        if root is not None:
            self.root = Path(root)
        elif uri.startswith("file://"):
            self.root = Path(uri[len("file://") :])
        elif uri.startswith("s3://"):
            # Local mirror path; sync helpers can push to S3 separately.
            self.root = DEFAULT_LAKE_ROOT
            self.s3_uri = uri
        else:
            self.root = DEFAULT_LAKE_ROOT
            self.s3_uri = None
        if not hasattr(self, "s3_uri"):
            self.s3_uri = uri if uri.startswith("s3://") else None

        self.objects = self.root / "objects"
        self.runs = self.root / "runs"
        self.evaluations = self.root / "evaluations"
        self.trust = self.root / "trust"
        for p in (self.objects, self.runs, self.evaluations, self.trust):
            p.mkdir(parents=True, exist_ok=True)

    def put_bytes(self, data: bytes, *, media_type: str = "application/octet-stream", meta: dict[str, Any] | None = None) -> dict[str, Any]:
        digest = sha256_bytes(data)
        dest = self.objects / digest[:2] / digest
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            dest.write_bytes(data)
        record = {
            "sha256": digest,
            "bytes": len(data),
            "media_type": media_type,
            "stored_at": utc_now(),
            "path": str(dest.relative_to(self.root)),
            "meta": meta or {},
        }
        (dest.with_suffix(".json")).write_text(json.dumps(record, indent=2) + "\n")
        return record

    def put_json(self, obj: Any, *, meta: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.put_bytes(canonical_json(obj), media_type="application/json", meta=meta)

    def put_file(self, path: Path, *, meta: dict[str, Any] | None = None) -> dict[str, Any]:
        data = path.read_bytes()
        media = "application/json" if path.suffix == ".json" else "application/octet-stream"
        return self.put_bytes(data, media_type=media, meta={**(meta or {}), "source_path": str(path)})

    def start_run(self, collector: str, *, notes: str | None = None) -> dict[str, Any]:
        run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + f"-{collector}"
        run = {
            "run_id": run_id,
            "collector": collector,
            "started_at": utc_now(),
            "status": "running",
            "notes": notes,
            "objects": [],
            "findings": [],
        }
        self._write_run(run)
        return run

    def finish_run(self, run: dict[str, Any], *, status: str = "ok", findings: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        run["finished_at"] = utc_now()
        run["status"] = status
        if findings is not None:
            run["findings"] = findings
        run_obj = self.put_json(run, meta={"kind": "run_manifest", "run_id": run["run_id"]})
        run["manifest_sha256"] = run_obj["sha256"]
        self._write_run(run)
        return run

    def attach_object(self, run: dict[str, Any], obj: dict[str, Any]) -> None:
        run.setdefault("objects", []).append(
            {"sha256": obj["sha256"], "media_type": obj.get("media_type"), "meta": obj.get("meta") or {}}
        )
        self._write_run(run)

    def write_evaluation(self, evaluation: dict[str, Any]) -> dict[str, Any]:
        stamp = evaluation.get("evaluated_at") or utc_now()
        path = self.evaluations / f"{stamp.replace(':', '')}-control-eval.json"
        path.write_text(json.dumps(evaluation, indent=2) + "\n")
        obj = self.put_json(evaluation, meta={"kind": "control_evaluation"})
        evaluation["sha256"] = obj["sha256"]
        path.write_text(json.dumps(evaluation, indent=2) + "\n")
        # also keep latest pointer
        latest = self.evaluations / "latest.json"
        latest.write_text(json.dumps(evaluation, indent=2) + "\n")
        return evaluation

    def write_trust_snapshot(self, snapshot: dict[str, Any]) -> Path:
        obj = self.put_json(snapshot, meta={"kind": "trust_snapshot"})
        snapshot["sha256"] = obj["sha256"]
        out = self.trust / "latest.json"
        out.write_text(json.dumps(snapshot, indent=2) + "\n")
        stamped = self.trust / f"{snapshot.get('generated_at', utc_now()).replace(':', '')}.json"
        stamped.write_text(json.dumps(snapshot, indent=2) + "\n")
        return out

    def list_runs(self, limit: int = 50) -> list[dict[str, Any]]:
        files = sorted(self.runs.glob("*.json"), reverse=True)
        out: list[dict[str, Any]] = []
        for f in files[:limit]:
            try:
                out.append(json.loads(f.read_text()))
            except json.JSONDecodeError:
                continue
        return out

    def latest_evaluation(self) -> dict[str, Any] | None:
        latest = self.evaluations / "latest.json"
        if not latest.exists():
            return None
        return json.loads(latest.read_text())

    def export_trust_center(self, dest: Path | None = None) -> Path:
        """Export Trust Center static JSON into the standalone package `trust/` directory."""
        dest = Path(dest) if dest is not None else DEFAULT_TRUST_EXPORT
        dest.mkdir(parents=True, exist_ok=True)
        latest = self.trust / "latest.json"
        if not latest.exists():
            raise FileNotFoundError("No trust snapshot yet — run a collection cycle first")
        shutil.copy2(latest, dest / "trust-snapshot.json")
        history = []
        for f in sorted(self.trust.glob("*.json"), reverse=True):
            if f.name == "latest.json":
                continue
            try:
                history.append(json.loads(f.read_text()))
            except json.JSONDecodeError:
                continue
            if len(history) >= 30:
                break
        (dest / "trust-history.json").write_text(json.dumps(history, indent=2) + "\n")
        runs = self.list_runs(limit=40)
        (dest / "collection-runs.json").write_text(json.dumps(runs, indent=2) + "\n")
        return dest / "trust-snapshot.json"

    def _write_run(self, run: dict[str, Any]) -> None:
        path = self.runs / f"{run['run_id']}.json"
        path.write_text(json.dumps(run, indent=2) + "\n")
