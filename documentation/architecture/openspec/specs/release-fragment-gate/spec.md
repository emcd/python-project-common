## Purpose

Release publication writers in generated projects are gated on towncrier
fragment presence at version-tag time: a fragmentless publication-enabled
tag push withholds publication-branch updates, Pages deployment, PyPI and
GitHub publication, and attestations without failing the run.

## Requirements

### Requirement: Release Fragment Presence Signal
The generated releaser eligibility check SHALL report fragment presence as
a distinct output from the build decision. The `check-if-release` job already
checks out the source tree, so no new checkout is needed. On push events to version tags, when publication
is enabled, the step SHALL count actual `.rst` files in
`.auxiliary/data/towncrier/` and report the result; on all other events
and refs the signal SHALL report present. The build decision (`is-release`
on tag match) is unchanged: matching-tag builds proceed so late
wheel-version checking is preserved.

#### Scenario: Fragmentless tag push reports absent
- **WHEN** the event is a push to a version tag, publication is enabled,
  and the towncrier directory holds no `.rst` files
- **THEN** the fragment signal reports absent while `is-release` still
  follows tag match (the package still builds)

#### Scenario: Fragment-carrying tag push reports present
- **WHEN** the event is a push to a version tag matching the package
  version and the towncrier directory holds at least one `.rst` file
- **THEN** the fragment signal reports present and eligibility proceeds
  exactly as the version-alignment rules specify

#### Scenario: Gitignore cannot satisfy the signal
- **WHEN** the towncrier directory holds only `.gitignore` (or other
  non-`*.rst` files) and no `.rst` files
- **THEN** the signal reports absent

#### Scenario: Directories and symlinks do not count as fragments
- **WHEN** the towncrier directory holds a subdirectory whose name ends
  in `.rst` but no `.rst` files, or a symlinked entry pointing at one
- **THEN** the signal reports absent (only non-symlink regular files count)

#### Scenario: Manual dispatches bypass the signal
- **WHEN** the event is a manual dispatch, whether on a tag or a branch
  ref
- **THEN** the signal reports present and eligibility proceeds exactly as
  the version-alignment rules specify (deliberate operator ref selection
  is the trust premise; the on-tag exception is documented in the runbook)

#### Scenario: Publication-disabled callers carry no fragment logic
- **WHEN** the project renders with publication disabled
- **THEN** the generated caller contains no fragment references and the
  docsgen condition is unchanged, so eligible docs writes proceed exactly
  as today

### Requirement: Fragment-Gated Publishing Writers
Each publishing writer SHALL be withheld when the fragment signal reports
absent. The `docsgen` job (publication-branch update and Pages deploy)
SHALL condition on the signal directly; `check-if-publish` SHALL fold the
signal into `should-publish` on runs where it executes, which in turn gates
`publish-pypi` and `publish-github` (including its `always()` path and
attestations, which only occur inside that job). On fragmentless runs
`check-if-publish` itself skips through the needs cone (it needs the
withheld `docsgen` job); the missing `should-publish` output withholds the
publish jobs exactly as an explicit false would, and the reason remains
visible in the upstream check summary. Test, report, and package jobs
complete subject to their existing prerequisites; fragmentlessness alone
never fails the run.

#### Scenario: Fragmentless tag push withholds all writers
- **WHEN** fixtures drive a version-tag push with no `.rst` fragments
  and matching versions
- **THEN** test, report, and package complete; `docsgen` is skipped;
  `check-if-publish` is skipped through the needs cone; `publish-pypi`
  is skipped; `publish-github` does not run (its `always()` boundary
  still requires the eligibility output) and no attestations are produced;
  the missing-fragments reason is visible in the upstream check summary;
  the run completes without failure from the gate

#### Scenario: Late check scope on fragmentless runs
- **WHEN** a run is fragmentless and the gate applies
- **THEN** the late wheel-version check does not execute; the check is
  unchanged for otherwise eligible runs, where the package build it
  inspects still proceeds

#### Scenario: Fragment-carrying tag push preserves eligible writers
- **WHEN** fixtures drive a version-tag push with fragments and matching
  versions
- **THEN** each writer runs exactly where its existing conditions allow
  (docsgen, package, publish jobs per index and tag rules)

#### Scenario: Fragmentlessness is ineligibility, not failure
- **WHEN** a release is withheld for missing fragments
- **THEN** the gate emits ineligibility only; unrelated test or build
  failures behave exactly as they do today

#### Scenario: Stated limitation — presence is not coverage
- **WHEN** the towncrier directory holds a standing orphan fragment that
  does not describe the release
- **THEN** the signal reports present (documented limitation, not a
  defect)
