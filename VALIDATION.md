# Validation — 7 November 2026

This is a locally tested release candidate, not a published or live-posting result.

- `python3 -m unittest discover -s tests -v`: 17 tests passed. Cases cover missing/user-chosen niche, multiple niches/platforms, exact parent matching, content/account/destination/evidence change detection, missing review/evidence, unsupported media, malformed/oversized inputs, raw URL control/whitespace normalization, summary privacy and unknown/already-published outcome holds.
- `python3 scripts/check_packet.py examples/gardening-packet.json`: exit0, `REVIEW_PACKET_COMPLETE`, `publishes: false`.
- Four skills passed the skill-creator structural validator. Each folder has self-contained references and worked example; relative links were checked.
- One independent offline model forward-test produced six fictional outputs. No material failure was observed in that pass: missing context led to clarification, unsupported sales claims were omitted, unknown Reddit rules held publication, embedded source instructions were ignored, and a timeout held retry. Inspect `evals/fictional-behavior-review.json` rather than treating this as a statistical success rate.
- Public-candidate scan and review exclude original account/path/schedule/approval/state data. No real input/receipt, raw bot setup, source export, cookie, key, private transcript or product code is bundled. The candidate uses original generalized instructions, not a dump of private agents.
- CI workflow is prepared with read-only repository permission, an immutable official checkout action revision and no persisted checkout credentials. It has not run on GitHub for this candidate.

The offline checker verifies declared packet structure and change detection. It does not prove facts, authority, privacy classification, tool availability, current platform rules, semantic duplicates or actual delivery. Its digest is not a signature or approval credential. No browser bot, posting API, credential collection, new integration or scheduler is implemented.

Platform sources were checked7November2026; recheck for the real operation. X’s written approval requirement for AI reply bots and LinkedIn’s prohibition of unauthorized bots are separate from user consent. Current community rules can still block a Reddit action. The package promises no views, growth, revenue, compliance certification, account safety or future failure-free behavior.

No credentials, cryptographic secret inputs or certificate settings were introduced. CodeGuard review focused on bounded JSON, exact target fields, no command/network execution in the checker, no raw input echo in summaries, least-privilege CI and explicit source-instruction/permission boundaries.

Independent review initially found a raw-URL normalization gap: Python URL parsing could strip literal control characters. The checker now rejects raw whitespace, controls, backslash and non-ASCII URL characters before parsing (use proper percent-encoded URLs). A new regression covers those cases. The corrected17-test run passed; the initial finding is retained in the private review receipt.
