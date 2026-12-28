## Context

The gates contract renders the tester `final-gate` only when
`enable_custom_ci` is on, so flag-off projects have no aggregate check
and toggling the flag adds or removes a branch-protection target. The
Rust template renders its aggregate unconditionally; the reconciliation
conference agreed the unconditional aggregate is the cleaner
destination for Python too, adopted as an explicit migration.

## Goals / Non-Goals

**Goals:**

- One stable required check name (`final-gate`) in every rendered
  tester workflow, whatever the flag.
- Flag toggles change only the gate's dependencies, never the check's
  existence.

**Non-Goals:**

- Changing evaluation semantics, the releaser, digests, restores, or
  permissions.
- Performing consumers' ruleset migrations (operator-owned, documented
  only).

## Decisions

- **Unconditional job, conditional needs.** The job (with its
  `always()` evaluation step) renders always; only the `needs` list
  varies by flag (`[test, report]` vs `[test, report, custom]`).
  Alternative (duplicate job definitions per flag): rejected — one
  definition with a rendered needs list keeps caller and gate in
  agreement within one render.
- **No evaluation change.** The `toJSON(needs)` reducer and the
  wrapper-level completion boundary (accepted residual) carry over
  unchanged. This migration is about check stability, not gate
  strength.
- **Rollout documentation, not enforcement.** The runbook gains the
  activation/rollback sequencing (add `final-gate` as required after
  adoption, how to stand down on revert); the template cannot touch
  repository settings.

## Risks / Trade-offs

- [Risk] Flag-off consumers gain a new required-check candidate on
  update; runs with failing tests now also fail a named gate (previously
  the workflow failed without the named check) → Mitigation: additive
  and same-signal (the run was already red); runbook sequences the
  ruleset addition after first green adoption.
- [Risk] Mid-PR flag flips change needs mid-run → Mitigation: needs
  list is rendered from the same flag as the caller within one render;
  re-render before landing a flag flip, same as any workflow change.

## Migration Plan

1. Land template + rendered tester with the unconditional job.
2. Fixtures: flag-off aggregate fails on failed/cancelled/skipped
   test or report; flag-on behavior unchanged; off/on definitions
   differ only in `needs`.
3. Dogfood onto this repo (flag off): one new passing job, CI green.
4. Downstream adoption per project; add `final-gate` to required
   checks only after confirming it on a green run, retaining existing
   protections until the switch.
5. Rollback: explicitly retire the `final-gate` requirement (remove it
   from required checks) before reverting to any render that omits the
   aggregate, so the rollback instruction can never leave an
   unsatisfiable required check; flipping the custom flag off is not
   an aggregate rollback.
6. Sync/archive sequence: the extensible-gates change syncs first,
   then this change, so the tester-only exception in both amended
   requirements survives and a later application of extensible-gates
   cannot reinstate the old flag-off guarantee.

## Open Questions

- None blocking. Tier-1 judges whether the **BREAKING** label stands
  or this rides as a minor additive change.
