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
    from compare_packets import compare_packets
finally:
    sys.path.pop(0)


class PacketComparisonTests(unittest.TestCase):
    def setUp(self):
        self.previous = json.loads((ROOT / "examples/gardening-packet.json").read_bytes())

    def test_changed_action_and_evidence_reports_only_names(self):
        self.previous["approval"] = {"state": "approved", "digest": digest(self.previous)}
        revised = deepcopy(self.previous)
        revised["action"]["text"] = "FICTIONAL REVISED TEXT"
        revised["evidence"][0]["reference"] = "FICTIONAL REVISED SOURCE"
        original_revised = deepcopy(revised)
        self.assertEqual(check(revised)["issues"], ["approval_digest_mismatch"])
        self.assertEqual(
            compare_packets(self.previous, revised),
            {"status": "DIFFERENT", "changed_sections": ["action", "evidence"],
             "issues": [], "publishes": False},
        )
        self.assertEqual(revised, original_revised)

    def test_object_key_order_and_workflow_metadata_do_not_change_payload(self):
        revised = json.loads(json.dumps(self.previous, sort_keys=True))
        revised["review"] = {}
        revised["approval"] = {"state": "not_requested", "digest": None}
        revised["delivery"] = {"state": "outcome_unknown"}
        self.assertEqual(compare_packets(self.previous, revised), {
            "status": "UNCHANGED_PAYLOAD", "changed_sections": [], "issues": [], "publishes": False,
        })

    def test_canonical_numbers_and_booleans_are_distinct(self):
        self.previous["brief"]["example"] = True
        revised = deepcopy(self.previous)
        revised["brief"]["example"] = 1
        self.assertEqual(compare_packets(self.previous, revised)["changed_sections"], ["brief"])

    def test_evidence_list_order_can_change_payload(self):
        self.previous["evidence"].append({
            "kind": "synthetic", "label": "Second example", "reference": "Fictional example",
        })
        revised = deepcopy(self.previous)
        revised["evidence"].reverse()
        self.assertEqual(compare_packets(self.previous, revised)["changed_sections"], ["evidence"])

    def test_missing_or_wrong_shape_and_unsupported_versions_are_held(self):
        missing_action = deepcopy(self.previous)
        del missing_action["action"]
        malformed = [
            None, [], missing_action, {**self.previous, "brief": []},
            {**self.previous, "action": "text"}, {**self.previous, "evidence": {}},
            {**self.previous, "version": True}, {**self.previous, "version": 2},
        ]
        for packet in malformed:
            with self.subTest(packet=packet):
                for result in (
                    compare_packets(packet, self.previous),
                    compare_packets(self.previous, packet),
                ):
                    self.assertEqual(result["status"], "HOLD")
                    self.assertEqual(result["changed_sections"], [])

    def test_unencodable_payload_is_held(self):
        revised = deepcopy(self.previous)
        revised["action"]["text"] = "\ud800"
        self.assertEqual(compare_packets(self.previous, revised)["issues"], ["invalid_packet_payload"])

    def test_cli_reports_changes_and_rejects_invalid_inputs_without_echo(self):
        with tempfile.TemporaryDirectory() as directory:
            previous_path = Path(directory) / "previous.json"
            revised_path = Path(directory) / "revised.json"
            previous_path.write_text(json.dumps(self.previous), encoding="utf-8")
            revised = deepcopy(self.previous)
            revised["action"]["text"] = "FICTIONAL REVISED TEXT"
            revised_path.write_text(json.dumps(revised), encoding="utf-8")
            command = [sys.executable, str(ROOT / "scripts/compare_packets.py"),
                       str(previous_path), str(revised_path)]

            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0)
            self.assertEqual(json.loads(completed.stdout)["changed_sections"], ["action"])
            self.assertNotIn("FICTIONAL REVISED TEXT", completed.stdout + completed.stderr)

            for data in (b'{"FICTIONAL MALFORMED TEXT":', b" " * (MAX_BYTES + 1)):
                revised_path.write_bytes(data)
                completed = subprocess.run(command, capture_output=True, text=True)
                self.assertEqual(completed.returncode, 2)
                self.assertEqual(json.loads(completed.stdout)["status"], "HOLD")
                self.assertNotIn("FICTIONAL MALFORMED TEXT", completed.stdout + completed.stderr)

            revised_path.unlink()
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 2)
            self.assertEqual(json.loads(completed.stdout)["status"], "HOLD")
