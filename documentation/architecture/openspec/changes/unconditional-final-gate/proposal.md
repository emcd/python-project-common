## Why

Branch protection needs one stable required check across `enable_custom_ci` toggles; today flipping the flag adds or removes the `final-gate` job itself, forcing ruleset edits on every toggle. The cross-lane reconciliation conference agreed the unconditional aggregate is the cleaner destination, adopted here as a deliberate migration (not smuggled into the gates implementation).

## What Changes

- **BREAKING**: Render the tester `final-gate` job unconditionally. Flag-off renders gain one job (`final-gate` over test + report); flag-on renders keep `final-gate` over test + report + custom.
- The `needs` list is still rendered from the same flag, so caller and gate agree within one render; evaluation semantics (always() plus explicit per-dependency results) are unchanged.
- Fixtures for both flag directions: flag-off aggregate fails on failed/cancelled/skipped test or report; flag-on behavior unchanged from the gates contract.
- Runbook documents the branch-protection rollout/rollback sequencing as operator-owned (which checks to require, in what order, how to stand down).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `custom-ci-gates`: the Named Tester Final Check requirement changes from flag-only rendering to unconditional rendering with a flag-derived needs list.

## Impact

- Template tester workflow Jinja plus this repo's rendered tester; downstream projects gain one job at next adoption.
- Consumers with branch protection must add `final-gate` as a required check (one-time ruleset migration); the job name is already stable and documented.
- No shared `xrepo--*` interface change; no releaser, digest, or permission behavior change.
