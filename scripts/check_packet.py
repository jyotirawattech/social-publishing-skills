"""Offline review-packet checks. No network, credentials, publication or authorization."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 131_072
HOSTS = {
    "x": {"x.com", "www.x.com"},
    "linkedin": {"linkedin.com", "www.linkedin.com"},
    "reddit": {"reddit.com", "www.reddit.com"},
}


def digest(packet):
    """Bind review to the exact context, destination, text and evidence supplied."""
    payload = {key: packet.get(key) for key in ("brief", "action", "evidence")}
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


def check(packet):
    errors = []
    if not isinstance(packet, dict):
        return {"status": "HOLD", "issues": ["packet_must_be_object"], "publishes": False}
    try:
        if len(json.dumps(packet).encode()) > MAX_BYTES:
            raise ValueError
        bound_digest = digest(packet)
    except (TypeError, ValueError, RecursionError):
        return {"status": "HOLD", "issues": ["packet_not_bounded_json"], "publishes": False}

    def text(value, maximum=12_000):
        return isinstance(value, str) and bool(value.strip()) and len(value) <= maximum

    def obj(name):
        value = packet.get(name)
        if not isinstance(value, dict):
            errors.append(name + "_must_be_object")
            return {}
        return value

    if type(packet.get("version")) is not int or packet.get("version") != 1:
        errors.append("unsupported_version")
    brief, action = obj("brief"), obj("action")
    for key in ("niche", "audience", "voice", "goal"):
        if not text(brief.get(key), 1000):
            errors.append("user_input_required_" + key)
    if brief.get("niche_origin") != "user":
        errors.append("niche_must_be_selected_by_user")
    platform = action.get("platform")
    valid_platform = isinstance(platform, str) and platform in HOSTS
    if not valid_platform:
        errors.append("unsupported_platform")
    if action.get("kind") not in ("post", "reply"):
        errors.append("unsupported_action_kind")
    if not text(action.get("account"), 200):
        errors.append("account_required")
    if not text(action.get("text")):
        errors.append("text_required_or_too_long")
    # Version1 is deliberately one text item. Media/threads need distinct review.
    allowed = {"platform", "kind", "account", "destination", "text", "parent_url"}
    if set(action) - allowed:
        errors.append("unsupported_action_fields")
    url = action.get("destination")
    try:
        # urlsplit strips some controls; reject the raw input before parsing so
        # the reviewed destination cannot differ through silent normalization.
        literal_url = (isinstance(url, str) and len(url) <= 2048 and url.isascii()
                       and not any(c.isspace() or ord(c) < 32 or ord(c) == 127 or c == "\\" for c in url))
        parsed = urlsplit(url if isinstance(url, str) else "")
        valid = (literal_url and valid_platform and parsed.scheme == "https" and parsed.hostname in HOSTS[platform]
                 and not parsed.username and not parsed.password and not parsed.query
                 and not parsed.fragment and parsed.port is None and bool(parsed.path.strip("/")))
    except ValueError:
        valid = False
    if not valid:
        errors.append("exact_platform_destination_required")
    if action.get("kind") == "reply" and action.get("parent_url") != url:
        errors.append("exact_parent_destination_required")
    if action.get("kind") == "post" and action.get("parent_url") is not None:
        errors.append("post_must_not_have_parent")

    evidence = packet.get("evidence")
    if not isinstance(evidence, list) or not 1 <= len(evidence) <= 20:
        errors.append("bounded_evidence_required")
    else:
        for source in evidence:
            if (not isinstance(source, dict) or source.get("kind") not in ("public", "user_supplied", "synthetic")
                    or not text(source.get("label"), 500) or not text(source.get("reference"), 2000)):
                errors.append("invalid_evidence_record")
                break

    review = obj("review")
    for key in ("facts_checked", "privacy_checked", "rules_checked", "duplicates_checked"):
        if review.get(key) is not True:
            errors.append("review_required_" + key)
    if action.get("kind") == "reply" and review.get("parent_matched") is not True:
        errors.append("review_required_parent_match")

    approval, delivery = obj("approval"), obj("delivery")
    if approval.get("state") not in ("not_requested", "approved"):
        errors.append("invalid_approval_state")
    if approval.get("state") == "approved" and approval.get("digest") != bound_digest:
        errors.append("approval_digest_mismatch")
    if delivery.get("state") not in ("draft", "published", "outcome_unknown"):
        errors.append("invalid_delivery_state")
    if delivery.get("state") == "outcome_unknown":
        errors.append("unknown_outcome_reconcile_before_retry")
    if delivery.get("state") == "published":
        errors.append("already_reported_published_verify_receipt_do_not_repeat")
    status = "HOLD" if errors else (
        "APPROVAL_DECLARED_NOT_VERIFIED" if approval.get("state") == "approved" else "REVIEW_PACKET_COMPLETE"
    )
    return {"status": status, "issues": sorted(set(errors)), "digest": bound_digest,
            "publishes": False, "boundary": "Local declarations only; not platform, permission or delivery verification."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        with args.packet.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError
        result = check(json.loads(data))
    except (OSError, ValueError, RecursionError):
        result = {"status": "HOLD", "issues": ["unreadable_invalid_or_oversized_json"], "publishes": False}
    print(json.dumps(result, indent=2))
    return 2 if result["status"] == "HOLD" else 0


if __name__ == "__main__":
    raise SystemExit(main())
