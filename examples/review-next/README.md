# Pick the next review step for a held packet

When an earlier attempt may already have published, check the delivery record
before deciding whether to retry. With a local review packet, this command
adds one suggested step and keeps the checker's status and all issue codes.

```sh
python3 scripts/review_next.py packet.json
```

## Try the fictional gardening packet

Run this from the repository root. It removes the niche, marks the privacy
check incomplete, and gives the packet an uncertain delivery outcome.

```sh
python3 - <<'PY'
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

packet = json.loads(Path("examples/gardening-packet.json").read_bytes())
del packet["brief"]["niche"]
packet["review"]["privacy_checked"] = False
packet["delivery"]["state"] = "outcome_unknown"

with TemporaryDirectory() as directory:
    path = Path(directory) / "packet.json"
    for label, script in (
        ("Checker", "check_packet.py"),
        ("Suggested step", "review_next.py"),
        ("Draft control", "review_next.py"),
    ):
        if label == "Draft control":
            packet["delivery"]["state"] = "draft"
        path.write_text(json.dumps(packet), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, f"scripts/{script}", str(path)],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 2, result.stderr
        report = json.loads(result.stdout)
        print(label, report["status"], report["issues"], report.get("next_review"))
PY
```

| Run | Result | Issues reported | Suggested step |
| --- | --- | --- | --- |
| Existing single-packet checker | `HOLD` | Privacy check, uncertain delivery, missing niche | No category |
| Suggested step | `HOLD` | Same three codes in the same order | `reconcile_delivery` |
| Draft control | `HOLD` | Privacy check, missing niche | `repair_packet` |

The checker sorts the issue codes by name. The suggested step puts uncertain
or reported delivery first, even when another issue appears earlier in that
list. A new issue code goes to `manual_review` unless delivery takes priority.
For other known holds, the order is packet repair, declared approval review,
then completing the checklist. A matching approval declaration still yields
`verify_declared_approval`. A complete draft with no issues yields `null`.

On the same input of `b` bytes and `m` reported issues, both commands read one
packet and invoke the same checker once. The new command classifies the `m`
issues in one pass, adding `O(m)` work and `O(1)` working space for a fixed set
of categories. Both commands use `O(b + m)` space, including their loaded packet
and report. The fixture demonstrates one explicit priority with zero issues
removed. No paired elapsed-time benchmark was run.

A hold exits with status 2. A complete draft and a locally declared approval
exit with status 0. An unreadable, malformed or oversized file yields a hold.
The result describes one local review step. Provider delivery and action
authorization require separate evidence.
