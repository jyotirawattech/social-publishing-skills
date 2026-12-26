# Social Publishing Skills

Four reusable agent skills for one user-selected niche and one public item at a time: X posts, LinkedIn posts, Reddit posts and contextual comment replies.

These are model instructions with worked examples and an offline review-packet checker. They do not contain a posting API, browser bot, scheduler, credentials or pre-authorized account. Start with a draft; use only independently permitted tools and explicit applicable authority for a real action.

## Choose your context

Supply your niche, audience, goal, voice, allowed evidence, platform and intended account/destination. Nothing defaults to a founder, product, industry or growth target. Without a niche, the agent asks or leaves a labelled placeholder; it does not choose one for you. Examples use fictional user choices, never product defaults.

- [X post](skills/x-post/SKILL.md): one focused, evidence-grounded post.
- [LinkedIn post](skills/linkedin-post/SKILL.md): one professional native post without invented experience.
- [Reddit post](skills/reddit-post/SKILL.md): a contribution suited to a user-selected community and its current rules.
- [Comment reply](skills/comment-reply/SKILL.md): one useful response to one positively matched public parent.

## Use a skill locally

Point an assistant that supports local files at the selected `SKILL.md`, or provide its text and linked references in a compatible skill runtime. For a Codex local skill installation, copy one chosen folder from `skills/` into your own skill location. Each folder includes its own references and fictional example, so relative links remain intact. No automatic/global installation is performed by this package. Hosting-specific loading and tool support must be verified in your environment; a text skill is not a running autonomous agent.

Example request: “Use skills/x-post/SKILL.md. My niche is community gardening, my audience is new balcony gardeners, my voice is calm and practical, and I want one draft based only on this fictional workshop note.”

## Run the offline example

Python3.10+ standard library only; no package installation or network access:

```sh
python3 scripts/check_packet.py examples/gardening-packet.json
python3 -m unittest discover -s tests -v
```

The first command reports `REVIEW_PACKET_COMPLETE`, an exact context/action/evidence digest, and `publishes: false`. It checks local structure/declarations only. It cannot verify factual claims, account ownership, actual approvals, current platform permission, semantic duplicates or a remote publication. Approval digest matching is a change detector, not a signature or permission credential.

See [worked inputs and outputs](examples/README.md), [platform boundaries](references/platform-rules.md) and [validation](VALIDATION.md).

## Try three fictional contexts

Run `python3 scripts/rehearse_contexts.py` to see what happens when engineering,
gardening and teaching drafts start fresh, or when a copied packet carries
an old approval into a changed context. The [portability rehearsal](examples/portability/README.md)
includes the inputs, the observed decisions and the command to verify them.

## Compare two draft revisions

Use the offline packet comparator to list changed review sections without
printing draft text or evidence values. The worked example changes the draft
and its evidence. [Run the fictional comparison](examples/packet-comparison/README.md).

## Find the next review step

Run `python3 scripts/review_next.py packet.json` to see which blocker needs
attention first. The command retains the checker’s status and every issue.
In the fictional example, it flags uncertain delivery for reconciliation before
reviewing other blockers. [Run the worked example](examples/review-next/README.md).

## Publication and retries

Importing instructions never imports the original operator’s permissions, account, schedule, audience, quotas or source history. Recheck current platform/community rules and the exact account and destination before any permitted action. Platform permission and user authorization are separate. If an outcome is unknown, reconcile the same target before retrying. Drafted, locally checked, tool-returned and publicly verified are separate states. No engagement/monetization/hiring or account-safety results are promised.

The first version supports one text-only item. Media, bulk runs, inbox access, DMs, account setup, scheduling and automatic engagement are outside its implementation. A user may choose any topic, but unsupported facts, restricted/private inputs and prohibited platform uses still need an appropriate hold or redirection.

## Origin

Original generalized instructions adapted from the author’s own publishing/reply operating workflows. Private account details, project identity, local paths, schedules, approval history, metrics and conversation records are excluded. This is not endorsed by X, LinkedIn or Reddit, and does not include their software. No external third-party skill code is vendored.
