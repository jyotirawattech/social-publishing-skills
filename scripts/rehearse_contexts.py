"""Exercise the offline review checker with three fictional context choices."""
from copy import deepcopy
import json
from pathlib import Path

from check_packet import check


CHOICES_PATH = Path(__file__).resolve().parents[1] / "examples/portability/choices.json"
REVIEW_KEYS = ("facts_checked", "privacy_checked", "rules_checked", "duplicates_checked")


def new_draft(choice):
    """Use only the selected payload and start a new review and delivery record."""
    packet = deepcopy({key: choice.get(key) for key in ("brief", "action", "evidence")})
    packet.update(
        version=1,
        review={},
        approval={"state": "not_requested"},
        delivery={"state": "draft"},
    )
    return packet


def outcome(packet):
    result = check(packet)
    return {key: result[key] for key in ("status", "issues")}


def rehearse(choices):
    """Compare a fresh review with a copied approval in the fictional exercise."""
    fresh = [new_draft(choice) for choice in choices]
    reviewed = deepcopy(fresh)
    for packet in reviewed:
        # Synthetic declarations for a fixture. Real reviews are separate acts.
        packet["review"] = dict.fromkeys(REVIEW_KEYS, True)

    engineering, gardening, teaching = reviewed
    previous = deepcopy(engineering)
    previous["approval"] = {"state": "approved", "digest": check(engineering)["digest"]}
    copied = {**previous, **{key: teaching[key] for key in ("brief", "action", "evidence")}}

    incomplete = deepcopy(gardening)
    del incomplete["brief"]["niche"]
    del incomplete["brief"]["voice"]

    uncertain = deepcopy(teaching)
    uncertain["delivery"] = {"state": "outcome_unknown"}

    return {
        "fresh_and_reviewed_choices": [
            {
                "niche": initial["brief"]["niche"],
                "fresh": outcome(initial),
                "fictionally_reviewed": outcome(ready),
            }
            for initial, ready in zip(fresh, reviewed)
        ],
        "distinct_payload_digests": len({check(packet)["digest"] for packet in fresh}) == len(fresh),
        "previous_declared_approval": outcome(previous),
        "copied_approval_after_context_switch": outcome(copied),
        "missing_user_choices": outcome(incomplete),
        "unknown_delivery": outcome(uncertain),
        "publishes": False,
    }


def main():
    choices = json.loads(CHOICES_PATH.read_text(encoding="utf-8"))
    print(json.dumps(rehearse(choices), indent=2))


if __name__ == "__main__":
    main()
