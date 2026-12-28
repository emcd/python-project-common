## Why

The Alpha Checkpoint procedure requires at least one towncrier fragment before release, but it lives as prose and was bypassed twice in a row (hand-edited changelogs with no fragments, caught on review after the fact). Prose checks fail through precedent-as-process: the second bypass cited the first. Release-time enforcement in shared machinery closes the gap for every lane at once.

## What Changes

- Add a release-eligibility signal to the generated releaser caller: `check-if-release` (which already checks out sources) emits `fragments-present` alongside the unchanged tag-match build decision. On push events to version tags in publication-enabled renders, zero `*.rst` files under `.auxiliary/data/towncrier/` reports absent; all other events and refs report present.
- Withhold every publishing write on an absent signal: `docsgen` (publication-branch update, Pages deploy) conditions on it directly; `check-if-publish` folds it into `should-publish`, which gates `publish-pypi` and the `always()`-bounded `publish-github` with its attestations. Test, report, and package complete; the run stays green — ineligibility, never a red run.
- Fragment detection is glob-only (`*.rst`), so `.gitignore` can never satisfy it.
- Docs: runbook/contract note stating the gate, its scope (push plus version-tag plus publication-enabled, manual dispatch excepted), and its stated limitation (presence is not coverage — standing orphan fragments satisfy it).

## Capabilities

### New Capabilities

- `release-fragment-gate`: release-time towncrier fragment presence gate in the generated releaser eligibility step.

### Modified Capabilities

- `project-lifecycle`: Release Automation eligibility gains the fragment condition — a version tag matching the package version is no longer sufficient for publication on its own.

## Impact

- Template caller `template/.github/workflows/releaser.yaml.jinja` (`check-if-release` signal plus writer wiring) plus this repo's rendered `releaser.yaml`; downstream projects receive the gate at next adoption.
- No shared `xrepo--*` interface change; no new template questions; no behavior change for manual dispatches, publication-disabled projects, or non-tag refs.
- Sequencing: the approved extensible-gates implementation rewrites adjacent eligibility wiring; this change is designed as a composable eligibility input in the same style so the two merge rather than conflict.
