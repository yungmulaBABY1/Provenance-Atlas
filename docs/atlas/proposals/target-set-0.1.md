# Proposal: audit target sets (`atlas-targetset/0.1`)

Status: **PROPOSED**, not implemented. Needs maintainer approval before any code.
Author: Claude (main chat), 2026-12-13.

## The problem, observed

Shen chat run `:2` and API run `:3` received the same packet: instrument, run prompt v3 and
PDF. Both runs list the same candidate claims in their CLAIM INVENTORY:

- the EQ2 play-time × male interaction;
- the CR3 null main effect;
- the CR3 level × gender reversal.

They designated different claims for Field 6. Run `:2` chose the EQ2 interaction; run `:3`
chose the CR3 null. Every other native label matched.

So the Field 6 choice is underdetermined by the instrument. Each run made a reasonable but
different choice. Downstream stages ("every prosecutor targets THIS claim") would then audit
different things depending on which run happened to be used.

## What the instrument already says (unchanged by this proposal)

- RULE 1: Field 6 names ONE claim and does not bundle.
- "The unselected claims are DEFERRED, not dismissed. A second run of the sequence audits
  them."

The instrument therefore already expects several single-claim audits per paper. What is
missing is a record of which claims are queued and why, so the queue does not depend on one
run's pick.

## Proposal

### 1. Target rule `target-rule/1`, declared before it is applied

> The audit target set of an extraction run is every CLAIM INVENTORY row whose `Quantified?`
> cell begins with "Yes". Each member is a separate single-claim audit target (instrument
> RULE 1 holds per member). The run's Field 6 designation is recorded as that run's
> **nomination**, not as the target. Rows marked partly quantified ("Partly", "Partially") are
> listed as `EXCLUDED_BY_RULE` with their native cell, not dropped silently.

- The rule is mechanical. No model or human discretion is involved at selection time.
- Whether a member actually supports the paper's headline (Field 2) is **not** decided by the
  rule. It is recorded as `RELATION_TO_HEADLINE: NOT_DETERMINED` for a reviewer.
- Preregistration status is recorded per run:
  - Shen `:2` and `:3`, and S2 `:1`: `RULE_DECLARED_AFTER_RUN_SEEN`. Honest: the rule was
    written after seeing these runs disagree.
  - Every later run: `RULE_DECLARED_BEFORE_RUN`, provided the plan pins the rule.

### 2. Records (new family, own receipt, content-replayable like the others)

| Record | Holds |
|---|---|
| `TargetRule` | rule id, version, exact text, `declared_at`, `declared_by` |
| `AuditTargetSet` | one per extraction run: run id, rule id, preregistration status, headline ref (Field 2), the members, the excluded rows, the Field 6 nomination |
| `AuditTarget` | one per member: inventory row label (e.g. `C4`), row text sha256 and text as published in the redacted output, native `Quantified?` cell, `basis: RULE_DERIVED`, `relation_to_headline: NOT_DETERMINED`, `human_adjudication: NONE` |
| `CrossRunTargetComparison` | for two or more runs on the same work: the members side by side, plus a diagnostic of shared numeric tokens (e.g. both rows contain `−57.419`). `alignment: UNRESOLVED_REQUIRES_REVIEW`. A shared number is not identity |

Inputs are committed files only: the extraction receipts and their redacted outputs. The
inventory is parsed by header name, because S2 `:1` has an extra `#` column. No source text
beyond what the redacted outputs already publish.

### 3. What it would produce for Shen (computed from the committed outputs)

| | members (Quantified = Yes) | excluded (partly) | Field 6 nomination |
|---|---|---|---|
| chat `:2` | C2, C3, C4, C5, C6, C15 (6) | C7 | C2 (EQ2 interaction) |
| API `:3` | C1, C2, C3, C4 (4) | C5 | C2 (CR3 null) |

The labels C1, C2 and so on are each run's own and do not align across runs. Both sets contain
the EQ2 interaction, the CR3 null and the CR3 reversal. Chat `:2` also queues the EQ2 tradeskill
null, the uncontrolled EQ2 level gap and the sample composition. Only a reviewer can say which
of those are worth an audit.

## Costs and failure modes

- **More audits per paper.** Shen would be 4 to 6 single-claim audits instead of 1. A reviewer
  can prune with a recorded decision, which is a separate, later `TargetDecision` record. This
  proposal does not include it.
- **"Quantified" is the model's own label.** A run that under-labels shrinks its own target
  set. The cross-run comparison makes that visible; the rule does not fix it.
- **Inventory completeness is not checked.** A claim missing from every run's inventory is
  missing from every target set.
- **Parser drift.** If a run changes the table headers, the parser refuses and does not guess.

## Alternatives considered

- **Preregister the specific claim** (a human names it before the run). Rejected as the
  default because it needs a human read of the paper first, which breaks "drop a paper in".
  It remains possible: a plan may pin a claim, and the rule records it.
- **Audit everything in the inventory.** Rejected: side claims (sample composition,
  methodological asides) would dilute the queue. The quantified filter is crude but mechanical.
- **Change the instrument or the run prompt.** Rejected for now. The instrument is preserved,
  and changing the run prompt would make Shen `:2` and `:3` incomparable with future runs.

## Not in scope

Running any audit stage, deciding which target matters, credibility scores, and any change to
`atlas/extraction`, the instrument or existing receipts.

## If approved: implementation plan

1. `atlas/targets/` (stdlib only).
2. Receipts under `tests/atlas/targets/<work>/receipt/`, with content replay in CI.
3. Tests: parsing by header including S2's layout, the refusal on unknown headers, the
   exclusion records, the numeric-token diagnostic, and replay.
4. The reader can then show the comparison (ChatGPT lane).
