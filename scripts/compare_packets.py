"""Locate changed payload sections in two local version 1 review packets."""

import argparse
import json
from pathlib import Path

from check_packet import MAX_BYTES, digest


PAYLOAD_FIELDS = (("brief", dict), ("action", dict), ("evidence", list))


def hold(issue):
    return {"status": "HOLD", "changed_sections": [], "issues": [issue], "publishes": False}


def compare_packets(previous, revised):
    """Report section names using the checker's canonical JSON representation."""
    for packet in (previous, revised):
        if (
            not isinstance(packet, dict)
            or type(packet.get("version")) is not int
            or packet["version"] != 1
            or any(not isinstance(packet.get(name), shape) for name, shape in PAYLOAD_FIELDS)
        ):
            return hold("version_1_packet_payload_required")

    try:
        changed_sections = [
            name
            for name, _ in PAYLOAD_FIELDS
            if digest({name: previous[name]}) != digest({name: revised[name]})
        ]
    except (TypeError, ValueError, RecursionError):
        return hold("invalid_packet_payload")

    return {
        "status": "DIFFERENT" if changed_sections else "UNCHANGED_PAYLOAD",
        "changed_sections": changed_sections,
        "issues": [],
        "publishes": False,
    }


def read_packet(path):
    if not path.is_file():
        raise ValueError("expected a local file")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("packet exceeds size limit")
    return json.loads(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("revised", type=Path)
    args = parser.parse_args()
    try:
        result = compare_packets(read_packet(args.previous), read_packet(args.revised))
    except (OSError, ValueError, RecursionError):
        result = hold("unreadable_invalid_or_oversized_json")
    print(json.dumps(result, indent=2))
    return 2 if result["status"] == "HOLD" else 0


if __name__ == "__main__":
    raise SystemExit(main())
