# Switch niches and start a fresh review

This offline rehearsal runs the same packet checker for three fictional user
choices: engineering, gardening and teaching. Each choice supplies its own
brief, draft, destination and evidence. All three use the same post format,
so the rehearsal varies the context while keeping the checker fixed.

From the repository root:

```sh
python3 scripts/rehearse_contexts.py
python3 scripts/rehearse_contexts.py | cmp - examples/portability/expected.json
python3 -m unittest discover -s tests -v
```

The first command shows the review outcomes. The second compares the output
with the checked-in result. The tests check the decisions behind those bytes.

| Scenario | Observed result |
| --- | --- |
| Fresh engineering, gardening and teaching drafts | 3 of 3 held for a fresh review |
| After recording the four fictional review declarations for each draft | 3 of 3 structurally complete |
| Engineering's old approval digest carried into the teaching packet | Held for a digest mismatch |
| Gardening without a supplied niche or voice | Held for both missing choices |
| Teaching with uncertain delivery | Held for reconciliation |

## Why start fresh?

The baseline is the same checker receiving a new payload inside a copy of the
previous review packet. That copy carries the earlier review and approval
fields. If the earlier approval was declared, the checker already catches the
changed payload through its digest. The rehearsal shows one such hold and
keeps that existing protection.

`new_draft(choice)` takes the selected brief, action and evidence, makes an
independent copy, and starts the review, approval and delivery fields in draft
state. It imports zero prior review or approval fields. The caller supplies the
new account, destination, text and evidence within the selection. Reviewers
still need to check those supplied values for accuracy and privacy.

The benefit here is visible state isolation. A new context needs a fresh review
even when the previous packet never reached approval. The tests exercise this
reset, the missing inputs and the unknown outcome. This is a comparison of
checker behavior on fixed fixtures. It runs without a model, network, credentials
or real posting. The review flags are fictional declarations. This run measures
neither drafting quality nor elapsed performance. Every fixture destination is
a placeholder for local testing.
