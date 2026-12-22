---
name: claude-api-test
description: 'Check Claude API endpoints with TrueClaude (tclaude.cc), NerveCenter (nvcenter.cc), or both. Use for model authenticity checks, NerveCenter signature tracing, or comparing reports for one or multiple user-supplied URL and API key pairs. Formerly nvcenter-test.'
compatibility: 'Requires browser automation, access to the selected testing websites and target APIs, user-supplied API keys, and a browser login session when required by NerveCenter.'
license: MIT
metadata:
  author: aiman-labs
  version: '0.2.0'
---

# Claude API Checks

Run browser-based checks on TrueClaude, NerveCenter, or both for the connection
pairs supplied for the current task. This Skill replaces `nvcenter-test`.

## Select Sites And Checks

- Accept `tclaude`, `TrueClaude`, or `tclaude.cc` for TrueClaude; accept
  `nvcenter`, `NerveCenter`, or `nvcenter.cc` for NerveCenter.
- Honor an explicit site choice. “Both sites” means TrueClaude and NerveCenter;
  “both checks” within NerveCenter means model authenticity and signature
  tracing. Clarify an ambiguous “both” from context before sending credentials.
- If no site is established, ask whether to use TrueClaude, NerveCenter, or both.
  Resolve any unclear URL/key pairing or NerveCenter category in the same question.
- TrueClaude uses its main model check. For NerveCenter, recognize 模型验真,
  签名溯源, or both. A verification preset such as 快速验真 selects 模型验真.
  For both sites without another category request, use NerveCenter 模型验真.
  For NerveCenter alone without an established category or preset, ask which
  category to run.
- Preserve an explicit target model. Otherwise default to `claude-opus-5-5`
  on NerveCenter and the `Claude Opus 5.5` display option on TrueClaude.
  These are site-specific selections, not a guarantee of returned model identity.
  Never silently keep a site's different default or choose a similar model.
- Before execution, summarize target count, selected sites, models, checks,
  presets, and the total planned submissions without revealing keys.

Read only the procedures for the selected sites:

- [TrueClaude workflow](references/tclaude.md): form fields, model selection,
  request estimates, and report recovery.
- [NerveCenter workflow](references/nvcenter.md): model authenticity and
  signature-tracing categories, defaults, and report fields.

## One Or Multiple Connection Pairs

1. Accept a single URL + key pair or multiple labeled blocks, list entries, or
   table rows. Retain each explicit URL/key association and any per-target site,
   model, or check override. Apply shared settings only to rows without overrides.
2. Give each pair its supplied label or a stable ID such as `target-1`. Multiple
   keys for one URL are separate targets when explicitly paired that way. Never
   form a Cartesian product of independent URL and key lists or guess pairings.
3. Keep keys in memory only. Plan each distinct target/site/check/model once;
   merge exact duplicates unless the user explicitly requests separate runs.
   Distinguish targets with different keys even when their URLs match.
4. Process targets in user order. Within each target, use the requested site
   order, otherwise TrueClaude then NerveCenter. Within NerveCenter, run model
   authenticity before signature tracing when both are requested.
5. Before every submission, replace the previous target's fields and verify
   that URL, key, model, category, and preset belong to the current target.
   Match the key privately without displaying it. Use the supplied endpoint;
   follow an explicit page format requirement without guessing another host.
6. Submit each planned check once and retain its task ID or report link. Poll
   or reopen the same task rather than pressing Start again. After ten minutes
   per check, report its current state as pending and continue independent
   authorized targets. Resume by task ID/link when asked; do not resubmit.

## Credentials And External Effects

- Before entering credentials, disclose which selected website receives the
  URL/key, that checks consume API quota, and that reports may be public or
  accessible to anyone with their link. Obtain confirmation when those effects
  are not already authorized. One explicit authorization may cover the listed
  batch and selected sites; do not ask again for each unchanged row.
- Report the current page's request estimate when available. Do not multiply
  checks, add paid options, or exceed a user-specified budget to fill a report.
- Mask keys in replies and never put them in files, screenshots, exported
  reports, task notes, or URLs. Keep credential persistence disabled. Use
  revocable test keys when available; do not collect keys from unrelated tabs.
- Reuse existing sessions. Hand control to the user for login or CAPTCHA steps
  requiring their action. A site login blocker does not block the other site.
- Authentication failure, missing exact model, insufficient quota, or rate
  limiting blocks the affected target/check. Explain the cause, skip dependent
  checks, and continue other independent authorized work. A site-wide failure
  blocks that site's remaining checks, not the entire batch.
- This Skill bundles no executables or destructive operations. It uses browser
  automation and the websites' network requests.

## Results

Return a table with one row per target/site/check: target label and endpoint,
site, selected model/preset, completion state, the site's verdict and available
score/counts, important findings, task ID/report link, and visibility if known.
Use labels to distinguish keys; never include raw keys. Sanitize endpoint or
report links containing credentials before displaying or recording them.

Keep TrueClaude and NerveCenter results separate. For both sites, compare their
findings for each target and explain disagreement without averaging unlike
scores. Fingerprints and signatures are diagnostic evidence, not definitive
proof of model identity. Mark pending, failed, blocked, and unrequested checks
accurately; never invent missing fields or treat them as passes.

Example requests (connection details supplied separately):

- “Use tclaude only for this URL and key.”
- “Run NerveCenter signature tracing for these three labeled URL/key pairs.”
- “Check both sites for each of these two pairs; use Opus 5.5 and NerveCenter
  快速验真.”
