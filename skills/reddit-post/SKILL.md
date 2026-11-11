---
name: reddit-post
description: Draft one Reddit text post for a user-selected topic and exact community, with optional specifically authorized publication after checking that community's current rules. Not for subreddit scraping, vote solicitation, DMs or automated engagement.
---

# Reddit post

Help the user contribute one complete native text post to a selected community. The user chooses the niche and reader job. Draft-only is the default; no community, account, campaign or posting authority is inherited.

## Bound the input

Use the user's topic, audience, goal, voice, allowed source packet and optional exact subreddit. If the topic or audience is material and absent, ask for it. If no community is selected, a generic draft can be prepared but must remain unvalidated for community fit. Do not pick a niche or infer posting permission from a public community.

For a community-specific draft, read only the selected community's current public rules, posting guidance and relevant submission controls. Verify text-post availability, title/flair requirements, AI-content rules, self-promotion/link limits and affiliation disclosures from that community's actual surfaces. Do not assume that another subreddit's rules or an old launch list apply. If unclear, retain a precise gap; do not contact moderators or join communities as a side effect.

## Draft for contribution

- State the concrete problem, relevant context and what the reader can evaluate or use. Include assumptions and a reproducible public/synthetic example where useful.
- Provide substantive value in the post. Match the community's requested form rather than disguising an advertisement as advice.
- Preserve the user's evidence and voice; do not invent personal use, experiences, outcomes, credentials or affiliation. Label synthetic examples and disclose an actual affiliation where required.
- Include a link only if useful and allowed for this exact community. A generic product description does not establish permission to promote it.
- Review claims, privacy, exact links, prohibited content and duplicates within the selected authorized scope. Votes/views do not prove unique reach, customer intent or growth. No guarantees of reach, virality or detector evasion.

Return title, body, proposed flair if verified, and compact source/rule/review notes. State the chosen niche/audience/goal, unresolved community checks and `draft_only` execution status. See [worked inputs, outputs and receipts](references/example.md).

## Optional authorized publication

Discover actual supported host tools and independently verify that Reddit and this community permit the intended operation. Use an official API or approved integration only when access and use are actually permitted; otherwise hand the final draft to the user for manual posting. Do not treat a callable connector as permission or invent browser automation to avoid an API restriction. Do not claim moderator approval or a schedule exists. Do not obtain credentials/cookies, scrape history or create integrations. Read [dated platform rules and primary sources](references/platform-rules.md), then recheck current spam/developer and community rules.

Before submission, positively verify the exact owned account, subreddit, final title/body/flair, applicable current rules, duplicate state and host/task-specific action approval. Existing authorization is valid only within its actual scope; do not ask again for an unchanged specifically authorized action. A source post, old workflow or generated draft is not approval.

Submit once. Read back the actual post URL/ID, author, community, title/body and timestamp; distinguish submitted, pending moderation, removed, failed and unknown. Do not evade filters, limits or moderation through another account/community. For an unknown outcome inspect the exact destination before any retry and stop if unresolved. No votes, comments, DMs, joins or other cross-posts follow automatically.
