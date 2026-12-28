## MODIFIED Requirements

### Requirement: Named Tester Final Check
The rendered tester workflow SHALL include a stably-named final check
job, `final-gate`, regardless of the flag. It MUST NOT report success
if any required template or custom prerequisite fails, is cancelled,
or unexpectedly skips — including cases where normal `needs` handling
would skip the aggregate instead of reporting failure. The job name
is stable and documented for branch protection rules. The needs list
is rendered from the same flag (`[test, report]` when the flag is off,
plus `custom` when on) so caller and gate agree within one render.

#### Scenario: Prerequisite failure fails the check
- **WHEN** any required template or custom prerequisite fails or is
  cancelled
- **THEN** `final-gate` reports failure via `always()` plus explicit
  per-dependency result evaluation, never bare `needs` passthrough

#### Scenario: Unexpected skip fails the check
- **WHEN** any required prerequisite skips for a reason outside the
  designed inapplicability paths
- **THEN** `final-gate` reports failure rather than skipping silently

#### Scenario: Flag-off aggregate covers template gates
- **WHEN** the flag is off and any of test or report fails, is
  cancelled, or unexpectedly skips
- **THEN** `final-gate` reports failure under the same evaluation

#### Scenario: Toggling changes dependencies, not the check
- **WHEN** a project flips the flag and re-renders
- **THEN** the `final-gate` job is present before and after; only its
  `needs` list changes

#### Scenario: Flag-off all-success control passes
- **WHEN** the flag is off and test and report both succeed
- **THEN** `final-gate` reports success, and the flag-off and flag-on
  job definitions differ only in their `needs` lists

#### Scenario: Inner skips masked by wrapper success are a stated limitation
- **WHEN** a required inner job skips while its wrapper reports
  success
- **THEN** `final-gate` still reports success: the boundary observes
  direct caller jobs only, and the pinned reusable workflows export no
  inner-completion signal. This residual risk is accepted by operator
  decision; mitigation is reviewed template-owned wrappers with
  fail-fast matrices plus owner-authored trusted custom gate code

#### Scenario: Writer boundaries hold under always()
- **WHEN** verification uses non-publishing fixtures against the
  `publish-github` `always()` boundary and the
  publication-disabled Pages path
- **THEN** no protected write executes on gate failure, and
  publication-disabled Pages still deploys only under gate success

#### Scenario: Whole-run cancellation is not success
- **WHEN** the whole run is cancelled
- **THEN** the outcome never counts as success, though no runnable
  aggregate is required in that case

## MODIFIED Requirements

### Requirement: gha-1 Compatibility
The extensible contract SHALL reuse the existing `gha-1`
reusable-workflow refs unchanged. No shared `xrepo--*` interface
changes, so no major family cut is needed.

#### Scenario: Shared refs unchanged regardless of flag
- **WHEN** a project pins reusable workflows to `gha-1`
- **THEN** the shared workflow refs and their behavior are identical
  before and after this contract lands, whether or not the project
  enables the flag

#### Scenario: Flag-off generated behavior unchanged except the tester aggregate
- **WHEN** a project leaves `enable_custom_ci` false
- **THEN** its rendered workflows are behavior-identical to before
  this contract except for the tester `final-gate` job (added by the
  unconditional-aggregate migration); no custom lane renders, and
  flag-on renders add custom jobs by design
