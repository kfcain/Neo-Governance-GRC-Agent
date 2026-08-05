"""AWS Lambda entrypoint for scheduled evidence collection.

Deploy with deploy/evidence-cron/template.yaml (EventBridge schedule).
Set EVIDENCE_LAKE_URI=s3://… optionally; local mirror still used for hashing.
"""

from __future__ import annotations

import json
from typing import Any

from practice.evidence_lake.scheduler import run_collection_cycle


def handler(event: dict[str, Any] | None = None, context: Any = None) -> dict[str, Any]:
    result = run_collection_cycle(export_trust=True)
    return {
        "statusCode": 200 if (result.get("evaluation_summary") or {}).get("fail", 0) == 0 else 500,
        "body": json.dumps(result),
    }
