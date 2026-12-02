"""Classify and group read-only discovery records after source review."""

import json
import sys

PATHS = {"scanner": "OSS1", "capa": "OSS2", "requirement": "OSS3"}
POLICY_STATES = {"permitted", "conditional", "discovery-only", "prohibited"}


def classify(record):
    """Keep source-specific evidence status even when several leads merge."""
    path = PATHS[record["source_kind"]]
    if not record.get("source_ref"):
        raise ValueError("each lead needs an original source reference")
    result = {**record, "path": path}
    if path == "OSS2":
        confirmed = record.get("upstream_cause") == "confirmed" and record.get("cause_evidence_ref")
        result["upstream_cause"] = "confirmed" if confirmed else "suspected"
    elif path == "OSS3":
        confirmed = record.get("maintainer_interest") == "confirmed" and record.get("maintainer_ref")
        result["maintainer_interest"] = "confirmed" if confirmed else "unknown"
    policy = record.get("policy") or {}
    if not (policy.get("status") in POLICY_STATES and policy.get("source_ref") and policy.get("reviewed_on")):
        result["policy"] = {**policy, "status": "unknown"}
    return result


def shortlist(records):
    """Group by reviewed opportunity identity and retain every distinct source record.

    An optional opportunity_key must be backed by relationship_ref. Without both,
    group only repeated records from the same source.
    """
    groups = {}
    for record in records:
        classified = classify(record)
        repository = (record.get("repository") or "").strip().casefold()
        if repository and record.get("opportunity_key") and record.get("relationship_ref"):
            identity = (repository, "linked", record["opportunity_key"])
        else:
            identity = (repository, classified["path"], record["source_ref"])
        groups.setdefault(identity, {})[json.dumps(classified, sort_keys=True)] = classified
    return [
        {"repository": repository or None,
         "evidence": [sources[key] for key in sorted(sources)]}
        for (repository, _, _), sources in sorted(groups.items())
    ]


if __name__ == "__main__":
    json.dump(shortlist(json.load(sys.stdin)), sys.stdout, indent=2)
    print()
