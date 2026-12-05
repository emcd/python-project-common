## Why

Branch protection needs one stable required check across `enable_custom_ci` toggles; today flipping the flag adds or removes the `final-gate` job itself, forcing ruleset edits on every toggle. The cross-lane reconciliation conference agreed the unconditional aggregate is the cleaner destination, adopted here as a deliberate migration (not smuggled into the gates implementation).

## What Changes

- Render the tester `final-gate` job unconditionally (minor additive
  with explicit migration): flag-off renders gain one job (`final-gate`
  over test + report); no existing job or check name changes and no
  consumer interface changes, so existing rulesets can stay as-is.
  Flag-on renders keep `final-gate` over test + report + custom.
- The `needs` list is still rendered from the same flag, so caller and gate agree within one render; evaluation semantics (always() plus explicit per-dependency results) are unchanged.
- Fixtures for both flag directions: flag-off aggregate fails on failed/cancelled/skipped test or report; flag-on behavior unchanged from the gates contract.
- Runbook documents the branch-protection rollout/rollback sequencing as operator-owned (add the check only after a green run, retain existing protections until the switch, restore prior checks before reverting to a render without the aggregate; flag-off flips are not aggregate rollbacks).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `custom-ci-gates`: the Named Tester Final Check requirement changes from flag-only rendering to unconditional rendering with a flag-derived needs list.

## Impact

- Template tester workflow Jinja plus this repo's rendered tester; downstream projects gain one job at next adoption.
- Consumers with branch protection are not required to change rulesets: existing protections stay as-is. Operators opting into the new check add `final-gate` as required only after confirming it on a green run, and retain existing protections until the switch; restore prior required checks before reverting to a render that omits `final-gate`. Flipping the custom flag off on the new template is not a rollback of the aggregate.
- No shared `xrepo--*` interface change; no releaser, digest, or permission behavior change.
- Sync/archive sequence: the extensible-gates change syncs first, then this change, so the tester-only exception in both amended requirements survives and a later application of extensible-gates cannot reinstate the old flag-off guarantee.
