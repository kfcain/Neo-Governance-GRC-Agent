"""Content-addressed evidence lake for Neo Governance GRC Agent.

Stores hashed objects, run manifests, control/KSI evaluations, and Trust Center snapshots.
Default backend: local filesystem. Optional S3 via EVIDENCE_LAKE_URI=s3://bucket/prefix.
"""

from __future__ import annotations

from practice.evidence_lake.lake import EvidenceLake
from practice.evidence_lake.scheduler import run_collection_cycle

__all__ = ["EvidenceLake", "run_collection_cycle"]
