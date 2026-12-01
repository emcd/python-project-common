## Context

Release eligibility today is decided in two places in the generated
releaser caller. `check-if-release` checks out the source tree, compares
the tag against the package version, and emits `is-release`; `docsgen`
(publication-branch update, Pages deploy) and `package` (distribution
build) both key off it. `check-if-publish` runs later, needs the package,
test, report, and docsgen jobs, performs the late wheel-METADATA version
check without a source checkout, and emits `should-publish`, which gates
`publish-pypi` and `publish-github` (the latter with an `always()` boundary
that still requires the eligibility output, and attestations that only
occur inside that job). The Agents lane's Alpha Checkpoint requires a
towncrier fragment per release, but as unenforced prose it was bypassed
twice (hand-edited changelogs, zero fragments), the second bypass citing
the first. The approved-but-unimplemented extensible-gates change will
rewrite adjacent eligibility wiring; this gate is designed as a composable
eligibility input in the same style.

## Goals / Non-Goals

**Goals:**

- Make "version-tag push with no changelog fragments" ineligible for every
  publishing write in adopting publication-enabled projects, with a reason
  that names the missing fragments — including the early `docsgen` writes,
  which a late-only gate cannot stop.
- Keep the failure mode graceful: test, report, and package complete, the
  run stays green, publishing writes are withheld.

**Non-Goals:**

- Per-change enforcement (internal-only changes legitimately carry no
  fragments).
- Proving the fragments describe the release (presence is not coverage —
  stated limitation).
- Manual-dispatch refs (deliberate operator ref selection is the trust
  premise, consistent with the approved gates contract), non-tag refs, and
  publication-disabled projects: all keep current behavior.

## Decisions

- **Signal placement: extend `check-if-release`, not `check-if-publish`
  alone.** That job already checks out the source tree, so the fragment
  count costs no new checkout, and it sits upstream of `docsgen` — the
  writer a late-only gate cannot stop. No new job, and no `docsgen` →
  `check-if-publish` dependency (which would cycle, since
  `check-if-publish` already needs `docsgen`).
  Alternative (gate in `check-if-publish` only): rejected — verified
  against the caller that `docsgen` runs on `is-release` before
  `check-if-publish` decides, and the late job has no source checkout.
- **Distinct signal from the build decision.** `is-release` keeps meaning
  tag-match (matching-tag builds proceed, preserving the late
  wheel-version check); a new `fragments-present` output carries the gate.
  Alternative (fold into `is-release`): rejected — it would withhold the
  package build merely because docs-facing writes are withheld, breaking
  the matching-tag build contract and the late METADATA check the
  eligibility chain depends on.
- **Explicit writer connections, skip-cascade withholding.** `docsgen` gains the signal as a direct
  `if` conjunct; `check-if-publish` gains `check-if-release` in its needs
  and folds the signal into `should-publish` on the runs where it
  executes, which already gates `publish-pypi` and the `always()`-bounded
  `publish-github` (and hence its attestations). On fragmentless runs
  `check-if-publish` skips through the needs cone, and that skip — not an
  explicit false — is what withholds the publish jobs; the
  missing-fragments reason is emitted by the upstream check so it stays
  visible. Chose this over a guarded status override that would run the
  late job despite the withheld `docsgen`: the override would need to
  admit only the planned fragment-caused skip and never an unexpected
  skip, failure, or cancellation — new failure modes for observability
  the upstream reason already provides, on a run whose late check has no
  consumer. Every writer stays connected through actual job outputs and
  dependencies, verified by fixtures — not assumed from the decision
  snippet.
- **Event scope: push + version-tag + publication-enabled.** The signal
  applies on push events to version tags in publication-enabled renders
  (Jinja-gated, so publication-disabled callers contain no fragment logic
  at all and their eligible docs writes proceed unchanged). Manual
  dispatch on any ref bypasses the gate: a deliberate operator ref pick is
  trusted per the gates contract. The on-tag dispatch exception is
  documented in the runbook rather than hidden.
  Alternative (ref-only, gating on-tag dispatch): rejected — it
  contradicts the trusted-dispatch premise and would gate deliberate
  staging runs.
- **Detection: counted `.rst` files, symlink- and directory-excluded.**
  Counts only non-symlink regular files (`is_file()` follows symlinks, so
  symlinked entries are excluded explicitly), so the directory's
  `.gitignore`, any `*.rst`-named subdirectory, and any symlinked entry
  can never satisfy the gate.
  Alternative (config-driven fragment types): rejected — over-coupling to
  towncrier config schema for a presence check.
- **Fail shape: ineligibility with reason, never a red run.** Reuses the
  existing graceful-degradation paths. Warn-only was rejected because it
  reproduces the prose failure mode.
- **Unconditional, not opt-in.** Enforcement is the point; an opt-in flag
  recreates the bypass (leave the flag off, cite precedent). Lanes whose
  releases are user-facing by definition already satisfy it.

## Risks / Trade-offs

- [Risk] Presence is not coverage: a standing orphan (`+*.rst`) fragment
  satisfies the signal without describing the release → Stated openly as a
  limitation; catches the zero-fragment bypass class, not the
  stale-fragment variant. Do not oversell.
- [Risk] A lane that tags releases without towncrier fragments as a matter
  of policy becomes ineligible on adoption → That is the intended behavior
  change; it surfaces at update-review time as withheld writes with a
  naming reason, and Tier-2 review of this change is the forum for any
  lane's objection.
- [Risk] Overlap with the queued extensible-gates implementation touching
  the same decide steps → Mitigation: this gate is specified as an
  independent eligibility conjunct in the same code style, with needs-cone
  changes spelled out; implementation sequencing (after gates, or rebased
  onto it) is a tasks-level decision.

## Migration Plan

- Land in template + this repo's rendered caller; downstream projects gain
  the gate at next adoption. No rollback beyond reverting the template
  edit (rendered copies follow dogfood).
- Release-validation checklist addition: fragmentless-tag fixture
  ineligibility with the naming reason, and rendered `tests/`-style
  verification that eligible writers still run where allowed.

## Open Questions

- None blocking. Tier-2 review may rule on the unconditional (non-opt-in)
  scope if a lane objects.
