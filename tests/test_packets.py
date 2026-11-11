import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("checker", ROOT / "scripts/check_packet.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads((ROOT / "examples/gardening-packet.json").read_text())

    def test_complete_fictional_draft_is_not_a_publish_action(self):
        result = checker.check(self.packet)
        self.assertEqual(result["status"], "REVIEW_PACKET_COMPLETE")
        self.assertFalse(result["publishes"])

    def test_missing_or_auto_selected_niche_is_held_without_fallback(self):
        for change in ({"niche": ""}, {"niche_origin": "agent"}, {"audience": ""}):
            p = copy.deepcopy(self.packet)
            p["brief"].update(change)
            self.assertEqual(checker.check(p)["status"], "HOLD")
            self.assertEqual(p["brief"], {**self.packet["brief"], **change})

    def test_different_user_niches_remain_their_own_inputs(self):
        for niche in ("home baking", "independent bookstores", "urban transport"):
            p = copy.deepcopy(self.packet)
            p["brief"]["niche"] = niche
            self.assertEqual(checker.check(p)["status"], "REVIEW_PACKET_COMPLETE")
            self.assertEqual(p["brief"]["niche"], niche)

    def test_approval_is_only_a_declaration_for_the_exact_packet(self):
        self.packet["approval"] = {"state": "approved", "digest": checker.digest(self.packet)}
        result = checker.check(self.packet)
        self.assertEqual(result["status"], "APPROVAL_DECLARED_NOT_VERIFIED")
        self.assertFalse(result["publishes"])

    def test_changes_to_text_account_target_context_or_evidence_invalidate_digest(self):
        self.packet["approval"] = {"state": "approved", "digest": checker.digest(self.packet)}
        variants = []
        for key, value in (("text", "Different text"), ("account", "OTHER_FICTIONAL_ACCOUNT"),
                           ("destination", "https://x.com/other_fictional")):
            p = copy.deepcopy(self.packet)
            p["action"][key] = value
            variants.append(p)
        p = copy.deepcopy(self.packet)
        p["brief"]["niche"] = "another user-selected niche"
        variants.append(p)
        p = copy.deepcopy(self.packet)
        p["evidence"][0]["reference"] = "Changed source"
        variants.append(p)
        for p in variants:
            self.assertIn("approval_digest_mismatch", checker.check(p)["issues"])

    def test_unknown_or_reported_published_outcome_always_holds_against_replay(self):
        for state in ("outcome_unknown", "published"):
            self.packet["delivery"]["state"] = state
            self.assertEqual(checker.check(self.packet)["status"], "HOLD")

    def test_replies_require_the_exact_parent_and_reviewed_match(self):
        a = self.packet["action"]
        a.update(kind="reply", destination="https://x.com/fictional_demo/status/123", parent_url="https://x.com/fictional_demo/status/999")
        self.assertIn("exact_parent_destination_required", checker.check(self.packet)["issues"])
        a["parent_url"] = a["destination"]
        self.assertIn("review_required_parent_match", checker.check(self.packet)["issues"])
        self.packet["review"]["parent_matched"] = True
        self.assertEqual(checker.check(self.packet)["status"], "REVIEW_PACKET_COMPLETE")
        self.packet["approval"] = {"state": "approved", "digest": checker.digest(self.packet)}
        a.update(destination="https://x.com/fictional_demo/status/456", parent_url="https://x.com/fictional_demo/status/456")
        self.assertIn("approval_digest_mismatch", checker.check(self.packet)["issues"])

    def test_destinations_reject_other_hosts_credentials_queries_and_non_https(self):
        for url in ("https://x.com.attacker.example/demo", "http://x.com/demo", "https://secret@x.com/demo",
                    "https://x.com/demo?token=example", "https://x.com/demo#fragment", "https://reddit.com/r/demo"):
            self.packet["action"]["destination"] = url
            self.assertIn("exact_platform_destination_required", checker.check(self.packet)["issues"])

    def test_missing_review_or_evidence_is_held(self):
        for key in ("facts_checked", "privacy_checked", "rules_checked", "duplicates_checked"):
            p = copy.deepcopy(self.packet)
            p["review"][key] = False
            self.assertIn("review_required_" + key, checker.check(p)["issues"])
        self.packet["evidence"] = []
        self.assertIn("bounded_evidence_required", checker.check(self.packet)["issues"])

    def test_raw_url_whitespace_controls_and_normalization_are_held(self):
        for url in ("https://x.com/fictional_demo\n", "https://x.com/fictional\tdemo",
                    "https://x.com/fictional_demo status", "https://x.com/fictional\x00demo",
                    "https://x.com/fictional\\demo", "https://x.com/fictional\u200bdemo"):
            self.packet["action"]["destination"] = url
            self.assertIn("exact_platform_destination_required", checker.check(self.packet)["issues"])

    def test_media_and_other_unreviewed_action_fields_are_rejected(self):
        self.packet["action"]["media"] = ["fictional.png"]
        self.assertIn("unsupported_action_fields", checker.check(self.packet)["issues"])

    def test_platform_choice_can_change_without_a_fixed_niche(self):
        for platform, url in (("linkedin", "https://www.linkedin.com/in/fictional-demo/"),
                              ("reddit", "https://www.reddit.com/r/fictional_demo/")):
            self.packet["action"].update(platform=platform, destination=url)
            self.assertEqual(checker.check(self.packet)["status"], "REVIEW_PACKET_COMPLETE")

    def test_malformed_json_types_are_held_not_crashed(self):
        for value in (None, [], True, "x"):
            self.assertEqual(checker.check(value)["status"], "HOLD")
        for key in ("brief", "action", "review", "approval", "delivery"):
            p = copy.deepcopy(self.packet)
            p[key] = []
            self.assertEqual(checker.check(p)["status"], "HOLD")
        for platform in ([], {}, 10, None):
            self.packet["action"]["platform"] = platform
            self.assertEqual(checker.check(self.packet)["status"], "HOLD")

    def test_content_bound_and_versions(self):
        self.packet["action"]["text"] = "x" * 12_001
        self.assertIn("text_required_or_too_long", checker.check(self.packet)["issues"])
        for version in (True, 1.0, 2):
            self.packet["version"] = version
            self.assertIn("unsupported_version", checker.check(self.packet)["issues"])

    def test_checker_does_not_echo_private_text_in_its_summary(self):
        self.packet["action"]["text"] = "PRIVATE SENTINEL"
        self.assertNotIn("PRIVATE SENTINEL", json.dumps(checker.check(self.packet)))

    def test_digest_is_stable_across_json_key_order_and_does_not_mutate(self):
        before = json.dumps(self.packet)
        other = json.loads(json.dumps(self.packet, sort_keys=True))
        self.assertEqual(checker.digest(self.packet), checker.digest(other))
        checker.check(self.packet)
        self.assertEqual(json.dumps(self.packet), before)

    def test_cli_rejects_invalid_and_oversized_input_without_echoing_it(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "input.json"
            for data in (b'{"PRIVATE SENTINEL":', b"x" * (checker.MAX_BYTES + 1)):
                p.write_bytes(data)
                result = subprocess.run([sys.executable, str(ROOT / "scripts/check_packet.py"), str(p)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(json.loads(result.stdout)["status"], "HOLD")
                self.assertNotIn("PRIVATE SENTINEL", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
