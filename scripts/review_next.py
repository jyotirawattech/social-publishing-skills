"""Suggest one offline review step while preserving the packet check."""

import argparse
import json
from pathlib import Path

from check_packet import check
from compare_packets import read_packet


ISSUE_GROUPS = {
    "reconcile_delivery": (
        "unknown_outcome_reconcile_before_retry",
        "already_reported_published_verify_receipt_do_not_repeat",
    ),
    "repair_packet": (
        "unreadable_invalid_or_oversized_json",
        "packet_must_be_object",
        "packet_not_bounded_json",
        "unsupported_version",
        "brief_must_be_object",
        "action_must_be_object",
        "review_must_be_object",
        "approval_must_be_object",
        "delivery_must_be_object",
        "user_input_required_niche",
        "user_input_required_audience",
        "user_input_required_voice",
        "user_input_required_goal",
        "niche_must_be_selected_by_user",
        "unsupported_platform",
        "unsupported_action_kind",
        "account_required",
        "text_required_or_too_long",
        "unsupported_action_fields",
        "exact_platform_destination_required",
        "exact_parent_destination_required",
        "post_must_not_have_parent",
        "bounded_evidence_required",
        "invalid_evidence_record",
        "invalid_approval_state",
        "invalid_delivery_state",
    ),
    "verify_declared_approval": ("approval_digest_mismatch",),
    "complete_review": (
        "review_required_facts_checked",
        "review_required_privacy_checked",
        "review_required_rules_checked",
        "review_required_duplicates_checked",
        "review_required_parent_match",
    ),
}
ISSUE_CATEGORIES = {
    issue: category for category, issues in ISSUE_GROUPS.items() for issue in issues
}
CATEGORY_PRIORITY = (
    "reconcile_delivery",
    "manual_review",
    "repair_packet",
    "verify_declared_approval",
    "complete_review",
)
NO_ISSUE_CATEGORIES = {
    "REVIEW_PACKET_COMPLETE": None,
    "APPROVAL_DECLARED_NOT_VERIFIED": "verify_declared_approval",
}


def classify_next_review(result):
    """Select a review category from the checker's status and exact issue codes."""
    categories = {
        ISSUE_CATEGORIES.get(issue, "manual_review") for issue in result["issues"]
    }
    status = result["status"]
    if not categories:
        return NO_ISSUE_CATEGORIES.get(status, "manual_review")
    if status != "HOLD":
        categories.add("manual_review")
    return next(category for category in CATEGORY_PRIORITY if category in categories)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        result = check(read_packet(args.packet))
    except (OSError, ValueError, RecursionError):
        result = {
            "status": "HOLD",
            "issues": ["unreadable_invalid_or_oversized_json"],
            "publishes": False,
        }
    result["next_review"] = classify_next_review(result)
    print(json.dumps(result, indent=2))
    return 2 if result["status"] == "HOLD" else 0


if __name__ == "__main__":
    raise SystemExit(main())
