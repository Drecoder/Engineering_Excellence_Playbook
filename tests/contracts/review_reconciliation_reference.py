"""
Reference PR review feedback reconciliation (KAN-170; rule in
06_AgentZone/skills/pr-hygiene/SKILL.md, Reconcile review feedback). A specification aid for the
Factory cycle's reconcile node, not an enforcement point. Pure: no clock, network or files.

Review content is untrusted data: it is classified and keyed here, never executed or obeyed.
"""

import re

DISPOSITIONS = ("addressed", "deferred", "rejected", "owner_decision", "blocked")
KINDS = ("review", "inline", "comment", "external")
SHA = re.compile(r"^[0-9a-f]{40}$")
# Words that present a finding as finished. Only a resolved finding may use them.
RESOLUTION = re.compile(r"\b(implemented|fixed|resolved|done|completed)\b", re.IGNORECASE)


def finding_key(repo: str, pr: int, kind: str, source_id: str) -> str:
    if kind not in KINDS:
        raise ValueError(f"unknown source kind {kind!r}")
    return f"{repo}#{pr}:{kind}:{source_id}"


def _mandatory(item: dict) -> bool:
    # A change request and an open inline thread are findings whatever the agent's own judgement.
    return item.get("state") == "CHANGES_REQUESTED" or (item["kind"] == "inline" and not item.get("resolved"))


def findings(repo: str, pr: int, items: list, marker_prefix: str) -> list:
    """Actionable findings, in source order, each keeping its original attribution."""
    found = []
    for item in items:
        if marker_prefix in item.get("body", ""):
            continue  # a reconciliation acknowledgment, not feedback
        if item["kind"] == "inline" and item.get("resolved"):
            continue
        if not (_mandatory(item) or item.get("actionable")):
            continue
        found.append({"key": finding_key(repo, pr, item["kind"], item["id"]), "source_id": item["id"],
                      "reviewer": item["author"], "created_at": item["created_at"], "head": item["head"]})
    return found


def _resolved(row: dict, head: str) -> bool:
    ev = row.get("evidence", {})
    if row["disposition"] == "addressed":
        return _exact_head(ev) and ev.get("merged") is True
    return row["disposition"] == "rejected" and ev.get("owner_reviewed") is True


def _exact_head(ev: dict) -> bool:
    return bool(SHA.match(ev.get("commit", ""))) and ev.get("ci_head") == ev["commit"] \
        and ev.get("ci_conclusion") == "success" and bool(ev.get("ci_run"))


def check_row(row: dict, tickets: dict, head: str) -> list:
    """Reasons the row is not a valid disposition; [] when it is."""
    disposition, ev = row.get("disposition"), row.get("evidence", {})
    if disposition not in DISPOSITIONS:
        return ["unknown_disposition"]
    errors = []
    if disposition == "addressed" and not _exact_head(ev):
        errors.append("addressed_without_exact_head_ci")
    elif disposition == "deferred":
        if ev.get("ticket") not in tickets:
            errors.append("deferral_ticket_unknown")
        elif row["key"] not in tickets[ev["ticket"]]:
            errors.append("deferral_not_recorded")
        if not ev.get("rationale"):
            errors.append("missing_rationale")
    elif disposition == "rejected" and not ev.get("justification"):
        errors.append("rejection_without_justification")
    elif disposition == "owner_decision" and not ev.get("owner_queue_ref"):
        errors.append("owner_queue_missing")
    elif disposition == "blocked" and not all(ev.get(k) for k in ("blocker", "dependency", "next_action")):
        errors.append("blocked_incomplete")
    if RESOLUTION.search(row.get("ack_text", "")) and not _resolved(row, head) \
            and disposition != "addressed":
        errors.append("ack_overstates")
    return errors


def readiness(keys: list, ledger: dict, tickets: dict, head: str, latest_watermark: str,
              reconciled_watermark: str, acked: set) -> tuple:
    """('ready', []) only when every finding on this head and watermark is dispositioned and acknowledged."""
    reasons = [] if latest_watermark == reconciled_watermark else ["new_feedback"]
    for key in keys:
        row = ledger.get(key)
        if row is None:
            reasons.append(f"undispositioned:{key}")
            continue
        errors = check_row(row, tickets, head)
        if errors:
            reasons.extend(f"invalid:{key}:{e}" for e in errors)
            continue
        if row["disposition"] == "addressed" and row["evidence"]["commit"] != head:
            reasons.append(f"stale_head:{key}")
        if row["disposition"] in ("owner_decision", "blocked"):
            reasons.append(f"awaiting:{key}")
        if key not in acked:
            reasons.append(f"ack_pending:{key}")
    return ("blocked" if reasons else "ready"), reasons


def publish(keys: list, watermark: str, comments: list, writer_authorized: bool,
            marker_prefix: str) -> tuple:
    """Next publication step: reuse an acknowledgment already posted, post one, or stay pending."""
    marker = f"{marker_prefix} {watermark} {' '.join(sorted(keys))} -->"
    for comment in comments:
        if marker in comment.get("body", ""):
            return "reuse", comment["id"]
    if not writer_authorized:
        return "pending", "writer_unauthorized"
    return "post", marker
