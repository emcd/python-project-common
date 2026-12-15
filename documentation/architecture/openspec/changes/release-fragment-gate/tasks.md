## 1. Eligibility Signal

- [x] 1.1 Extend the `check-if-release` decide step in `template/.github/workflows/releaser.yaml.jinja`: on push events to version tags (publication-enabled renders only, Jinja-gated) count `.auxiliary/data/towncrier/*.rst` non-symlink regular files (`is_file()` and not `is_symlink()` filtered, per spec) and emit the result as a `fragments-present` output alongside the unchanged `is-release` tag-match decision
- [x] 1.2 Mirror the identical logic into this repository's rendered `.github/workflows/releaser.yaml` and verify the template/rendered pair stays in sync
- [x] 1.3 Wire the signal to every publishing writer through actual dependencies: `docsgen` gains a direct `if` conjunct on the signal; `check-if-publish` gains `check-if-release` in its needs and folds the signal into `should-publish` on executing runs (preserving the late wheel-METADATA check there); on fragmentless runs `check-if-publish` skips through the needs cone and the missing output withholds `publish-pypi` and the `always()`-bounded `publish-github` (with attestations); emit the missing-fragments reason from the upstream check summary

## 2. Verification

- [x] 2.1 Render non-publishing fixtures for the negative case (fragmentless version-tag push, matching versions): assert test, report, and package complete; `docsgen` is skipped; `check-if-publish` is skipped through the needs cone; `publish-pypi` and `publish-github` do not run; no attestations are produced; the missing-fragments reason is visible in the upstream check summary; the run completes without failure from the gate
- [x] 2.2 Render fixtures for the positive case (fragment-carrying version-tag push, matching versions): assert each writer runs exactly where its existing conditions allow
- [x] 2.3 Render manual-dispatch fixtures on a tag ref and on a branch ref: assert both bypass the gate with behavior per existing rules
- [x] 2.4 Verify the `.gitignore`-only towncrier tree, the `*.rst`-named subdirectory, and symlinked entries all count as fragmentless, and that a standing orphan fragment satisfies the signal (documented limitation)
- [x] 2.5 Verify a publication-disabled render contains no fragment logic and its docsgen condition is unchanged
- [x] 2.6 Run the repo linters and rendered-consumer checks over the edited workflows

## 3. Contract Notes

- [x] 3.1 Record the gate, its push plus version-tag plus publication-enabled scope, the manual-dispatch exception (trusted operator ref premise), and the presence-is-not-coverage limitation in the release contract notes
- [x] 3.2 Add the fragmentless-tag verification and the eligible-writers-still-run check to the release-validation checklist for the dogfood release carrying this change
