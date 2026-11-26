from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_packet import check, digest
from rehearse_contexts import CHOICES_PATH, new_draft, rehearse


class PortabilityTests(unittest.TestCase):
    def setUp(self):
        self.choices = json.loads(CHOICES_PATH.read_text(encoding="utf-8"))

    def test_new_draft_uses_selected_payload_and_resets_previous_fields(self):
        first = new_draft(self.choices[0])
        previous_fields = {
            "review": {"facts_checked": True, "rules_checked": True},
            "approval": {"state": "approved", "digest": digest(first)},
            "delivery": {"state": "published"},
            "version": 9,
        }
        new = new_draft({**previous_fields, **self.choices[2]})
        for field in ("brief", "action", "evidence"):
            self.assertEqual(new[field], self.choices[2][field])
            self.assertNotEqual(new[field], first[field])
        self.assertEqual(new["version"], 1)
        self.assertEqual(new["review"], {})
        self.assertEqual(new["approval"], {"state": "not_requested"})
        self.assertEqual(new["delivery"], {"state": "draft"})
        self.assertEqual(check(new)["status"], "HOLD")

    def test_copy_has_independent_nested_values(self):
        selected = deepcopy(self.choices[1])
        packet = new_draft(selected)
        packet["brief"]["voice"] = "edited"
        packet["action"]["text"] = "edited"
        packet["evidence"][0]["label"] = "edited"
        self.assertEqual(selected, self.choices[1])

    def test_all_three_contexts_need_their_own_review(self):
        result = rehearse(self.choices)
        choices = result["fresh_and_reviewed_choices"]
        self.assertEqual([record["niche"] for record in choices],
                         ["engineering", "gardening", "teaching"])
        self.assertTrue(result["distinct_payload_digests"])
        for record in choices:
            self.assertEqual(record["fresh"]["status"], "HOLD")
            self.assertEqual(len(record["fresh"]["issues"]), 4)
            self.assertEqual(record["fictionally_reviewed"],
                             {"status": "REVIEW_PACKET_COMPLETE", "issues": []})

    def test_changed_context_and_unknown_delivery_each_hold(self):
        result = rehearse(self.choices)
        self.assertEqual(result["previous_declared_approval"]["status"],
                         "APPROVAL_DECLARED_NOT_VERIFIED")
        for key, issues in {
            "copied_approval_after_context_switch": ["approval_digest_mismatch"],
            "missing_user_choices": ["user_input_required_niche", "user_input_required_voice"],
            "unknown_delivery": ["unknown_outcome_reconcile_before_retry"],
        }.items():
            self.assertEqual(result[key], {"status": "HOLD", "issues": issues})
        self.assertFalse(result["publishes"])

    def test_command_output_matches_saved_bytes(self):
        expected = ROOT / "examples/portability/expected.json"
        actual = subprocess.run(
            [sys.executable, str(ROOT / "scripts/rehearse_contexts.py")],
            cwd=ROOT,
            check=True,
            capture_output=True,
            timeout=10,
        )
        self.assertEqual(actual.stdout, expected.read_bytes())
        self.assertEqual(actual.stderr, b"")
