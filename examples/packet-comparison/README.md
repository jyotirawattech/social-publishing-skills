# Find the sections a revision changed

Run this example from the repository root. It builds two local packets from the
fictional gardening example, carries the first packet's declared approval into
the revision, and changes the draft text and its evidence reference.

```sh
PYTHONPATH=scripts python3 - <<'PY'
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from check_packet import check, digest

previous = json.loads(Path("examples/gardening-packet.json").read_bytes())
previous["approval"] = {"state": "approved", "digest": digest(previous)}
revised = deepcopy(previous)
revised["action"]["text"] = "Fictional example. Record the date and water level."
revised["evidence"][0]["reference"] = "Fictional revision of the workshop notes"

baseline = check(revised)
print(json.dumps({"status": baseline["status"], "issues": baseline["issues"]}), flush=True)
with TemporaryDirectory() as directory:
    older = Path(directory) / "previous.json"
    newer = Path(directory) / "revised.json"
    older.write_text(json.dumps(previous), encoding="utf-8")
    newer.write_text(json.dumps(revised), encoding="utf-8")
    subprocess.run(
        [sys.executable, "scripts/compare_packets.py", str(older), str(newer)],
        check=True,
    )
PY
```

The existing single-packet checker returns `HOLD` with
`approval_digest_mismatch`. It names zero changed sections because it only
has the revised packet and the previous declaration. The two-packet reviewer
reports `DIFFERENT` with `["action", "evidence"]`, naming both edited sections
without including their values in its output.

For your own local version 1 packets, pass the previous file and then the
revision.

```sh
python3 scripts/compare_packets.py previous.json revised.json
```

The reviewer compares `brief`, `action`, and `evidence` with the checker's
canonical JSON rules. Reordering object keys leaves a section the same.
Reordering evidence items can mark `evidence` as changed because arrays
retain their order. Exit 0 reports either `DIFFERENT` or `UNCHANGED_PAYLOAD`.
Unreadable or malformed input, invalid section shapes, and files larger than
131,072 bytes each return `HOLD` with exit 2.

The baseline reads the revised packet, checks its serialized size and
canonically serializes its payload once. The reviewer reads two bounded files
and canonically serializes each of their three payload sections once.
For input sizes `b_previous` and `b_revised` in bytes, the baseline uses
`O(b_revised)` storage for its loaded packet and temporary encodings.
The reviewer uses `O(b_previous + b_revised)` storage for those same purposes.
Their processing costs include JSON parsing, serialization and sorting object
keys. The extra input and comparisons localize the change. The reviewer
returns at most three names. The fixture counts reported sections and
includes no elapsed-time benchmark.

Use `check_packet.py` for packet validation, including changes to the declared
approval and delivery state. The comparison covers the three named payload
sections. A comparison result carries no authorization or delivery evidence.
