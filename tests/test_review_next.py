from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    from check_packet import MAX_BYTES, check, digest
    from review_next import classify_next_review
finally:
    sys.path.pop(0)


class ReviewNextTests(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads((ROOT / "examples/gardening-packet.json").read_bytes())

    def run_cli(self, path):
        completed = subprocess.run(
            [sys.executable, str(ROOT / "scripts/review_next.py"), str(path)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.stderr, "")
        return completed.returncode, json.loads(completed.stdout)

    def run_packet(self, packet):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "packet.json"
            contents = json.dumps(packet).encode()
            path.write_bytes(contents)
            result = self.run_cli(path)
            self.assertEqual(path.read_bytes(), contents)
            return result

    def test_unknown_delivery_first_with_all_checker_fields(self):
        self.packet["delivery"]["state"] = "outcome_unknown"
        self.packet["review"]["privacy_checked"] = False
        del self.packet["brief"]["niche"]
        baseline = check(self.packet)
        self.assertEqual(baseline["status"], "HOLD")
        self.assertEqual(baseline["issues"], [
            "review_required_privacy_checked",
            "unknown_outcome_reconcile_before_retry",
            "user_input_required_niche",
        ])
        rc, result = self.run_packet(self.packet)
        self.assertEqual(rc, 2)
        self.assertEqual(result, {**baseline, "next_review": "reconcile_delivery"})

        self.packet["delivery"]["state"] = "draft"
        rc, result = self.run_packet(self.packet)
        self.assertEqual(rc, 2)
        self.assertEqual(result, {**check(self.packet), "next_review": "repair_packet"})

    def test_reported_publication_precedes_mismatched_declared_approval(self):
        self.packet["approval"] = {"state": "approved", "digest": digest(self.packet)}
        self.packet["action"]["text"] = "Fictional revision after approval declaration"
        self.packet["delivery"]["state"] = "published"
        baseline = check(self.packet)
        self.assertEqual(baseline["issues"], [
            "already_reported_published_verify_receipt_do_not_repeat",
            "approval_digest_mismatch",
        ])
        self.assertEqual(
            self.run_packet(self.packet),
            (2, {**baseline, "next_review": "reconcile_delivery"}),
        )

    def test_clear_draft_and_declared_approval_have_distinct_next_steps(self):
        self.assertEqual(check(self.packet)["status"], "REVIEW_PACKET_COMPLETE")
        self.assertEqual(self.run_packet(self.packet), (0, {**check(self.packet), "next_review": None}))
        self.packet["approval"] = {"state": "approved", "digest": digest(self.packet)}
        baseline = check(self.packet)
        self.assertEqual(baseline["status"], "APPROVAL_DECLARED_NOT_VERIFIED")
        self.assertEqual(baseline["issues"], [])
        self.assertEqual(
            self.run_packet(self.packet),
            (0, {**baseline, "next_review": "verify_declared_approval"}),
        )

    def test_review_only_and_stale_declaration_preserve_hold(self):
        self.packet["review"]["privacy_checked"] = False
        rc, result = self.run_packet(self.packet)
        self.assertEqual(rc, 2)
        self.assertEqual(result, {**check(self.packet), "next_review": "complete_review"})
        self.packet["approval"] = {"state": "approved", "digest": "stale"}
        rc, result = self.run_packet(self.packet)
        self.assertEqual(rc, 2)
        self.assertEqual(result, {**check(self.packet), "next_review": "verify_declared_approval"})

    def test_future_issue_defaults_to_manual_unless_delivery_is_unresolved(self):
        result = {"status": "HOLD", "issues": [
            "user_input_required_niche", "review_required_future_check",
        ], "publishes": False}
        original = deepcopy(result)
        self.assertEqual(classify_next_review(result), "manual_review")
        self.assertEqual(result, original)
        result["issues"].append("already_reported_published_verify_receipt_do_not_repeat")
        self.assertEqual(classify_next_review(result), "reconcile_delivery")
        self.assertEqual(classify_next_review({"status": "FUTURE_STATUS", "issues": []}), "manual_review")

    def test_cli_holds_on_missing_invalid_and_oversized_input(self):
        held = (2, {
            "status": "HOLD",
            "issues": ["unreadable_invalid_or_oversized_json"],
            "publishes": False,
            "next_review": "repair_packet",
        })
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "packet.json"
            self.assertEqual(self.run_cli(path), held)
            self.assertEqual(self.run_cli(Path(directory)), held)
            for data in (b'{"malformed":', b"\xff", b" " * (MAX_BYTES + 1)):
                with self.subTest(size=len(data)):
                    path.write_bytes(data)
                    self.assertEqual(self.run_cli(path), held)
            path.write_bytes(b"{}" + b" " * (MAX_BYTES - 2))
            self.assertEqual(self.run_cli(path), (2, {**check({}), "next_review": "repair_packet"}))

    def test_nonobject_input_preserves_checker_error(self):
        self.assertEqual(
            self.run_packet([]), (2, {**check([]), "next_review": "repair_packet"}),
        )
