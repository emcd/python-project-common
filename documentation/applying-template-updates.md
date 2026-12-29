# Applying Template Updates

This guide covers updating a project built from the python-project-common
Copier template. It is template-owned: corrections land here, not in
per-project files.

## Standard update

Run the update non-interactively with the baseline data file. Copier
requires the data file as a local file, not a URL — download it first
(replace `<ref>` with the template tag under adoption), then update:

```sh
DATA_FILE="$(mktemp)" || exit 1
trap 'rm -f "$DATA_FILE"' EXIT INT TERM
python3 -c "import sys, urllib.request; urllib.request.urlretrieve('https://raw.githubusercontent.com/emcd/python-project-common/<ref>/.auxiliary/data/copier/python-baseline-3.12.yaml', sys.argv[1])" "$DATA_FILE" || exit 1
grep -q '^python_version_min:' "$DATA_FILE" || exit 1
grep -q '^python_versions:' "$DATA_FILE" || exit 1
copier update \
    --data-file "$DATA_FILE" \
    --answers-file .auxiliary/configuration/copier-answers.yaml \
    --skip-answered \
    --defaults
```

`--trust` is intentionally absent: the template declares no Jinja
extensions, tasks, or migrations, so the unsafe-features gate never
trips (verified by running updates without it). `--skip-answered` keeps
recorded answers; `--defaults` answers new defaulted questions from
their defaults, so a release that adds defaulted questions still
completes non-interactively (verified: new answers recorded at their
defaults with stdin closed). New questions *without* defaults are
required: the update fails loudly naming the question instead of
hanging — supply the value with `--data` (e.g.
`--data new_answer=value`) or answer interactively. Track the latest
release by default: a bare `copier update`
selects the latest template tag on its own (template tags sort above
package tags under PEP 440). Pin `--vcs-ref` to a tag only when a specific
version was explicitly requested; a pin that merely dodges an environment
problem is a workaround, not a fix — fix the environment instead.

The data file carries the Python 3.12 baseline answers. Without it, the
update coerces to the new defaults (with `--defaults`) or requires
interactive input instead of migrating pinned versions — pass the file
for the canonical migration path.

Do not pass `--quiet`: the post-update banner is suppressed in quiet
mode, and you will miss conflict and follow-up notices.

Copier update is a three-way merge, not an overwrite: it re-renders the
old template at your recorded `_commit` and the new one, then merges the
template's evolution against yours. Conflict markers surface only where
both sides changed the same region. Verify `_commit` names the intended
tag afterwards — Copier records it by tag-name comparison, so check the
line rather than assuming it.

## Principles

1. **Accept structure and baselines from the template; preserve
   project-specific content.** The template owns hooks configuration,
   workflows, validators, classifiers, matrices, and the Python
   baseline; the project owns entry points, metadata, extras, data
   remapping, README customizations, and local exclusions. On conflict,
   project-owned files win: keep your customizations and take the
   template's structure around them.
2. **Conflicts are normal and visible.** `copier update` performs a 3-way
   merge. Ordinary overlapping changes surface as inline conflict
   markers, never silent overwrites — except `_skip_if_exists` paths,
   which are preserved as-is. Resolve every marker before committing;
   the `check-merge-conflict` hook is a backstop, not the plan.
3. **Keep the template-owned core.** After reconciling per Principle 1,
   the consumer should converge on: the pre-commit hook configuration,
   CI workflows, the validators wired into `linters`, the recorded
   answers file, and the towncrier fragment setup. Resolve conflicts
   keeping both sides where both apply — never strip one side.
4. **Never hand-edit the answers file.** It is overwritten by Copier.
   Drive answers with `--data-file` on update plus `--skip-answered`,
   and copy from the remote template source
   (`gh:emcd/python-project-common`), tracking latest unless a pinned
   `--vcs-ref` was explicitly requested.
5. **Reinstall hooks after updating.** Updates never reinstall Git
   hooks (hooks live in `.git`, not the tree). Run `pre-commit install
   --config .auxiliary/configuration/pre-commit.yaml` so any new hook
   types land — with a system-wide `pre-commit` installed via
   `uv tool install pre-commit`, independent of any Hatch environment.
   Then retire any pilot legacy guard installation (see Fixup Guard
   Hook). Resolve the actual hooks directory (also correct from
   linked worktrees) with `git rev-parse --path-format=absolute
   --git-path hooks`, and remove its `pre-push.legacy` only when it
   is a regular file (never a symlink) containing the exact marker
   `Reject fixup commits entering protected branches`. Leave the
   occupant untouched when anything is uncertain — symlink,
   non-regular file, or marker absent — so Git LFS or any other
   legacy hook stays intact. New installations need no legacy
   step — the regular pre-push entry below is the configuration.
6. **Python baseline is set by the template, not chosen per project.**
   The questionnaire enforces `>= 3.12`; the floor moves only with a
   template release, and the baseline data file carries it across.

## First Copy Checklist

- Clean work branch, clean tree.
- Saved answers file; remote template source.
- Run the copy; review the full diff file by file.
- Restore project-owned files; keep template-owned additions.
- Install hooks (see Principle 5).
- Run linters and the test suite; commit with the template ref recorded
  in the message.

## Update Checklist

- Clean tree; commit or stash first so the pre-update state is
  restorable (see Rollback). Note the template ref being updated from
  and to.
- Run `copier update`; resolve all conflict markers.
- Re-run `pre-commit install --config .auxiliary/configuration/pre-commit.yaml` so any new hook types land.
- Re-verify hooks and tests; commit.

Copier may propose deletions of retired template files (project
documentation layouts the template no longer ships, superseded
validators). Review each proposed deletion: accept template
retirements, keep project-owned content. If a hook fails on duplicate
keys after an update, treat it as a stale copy of a moved or
reformatted key until proven otherwise — delete the stale copy so the
file matches a fresh template render. If instead a hook fails on valid
new syntax (for example `check-ast` reporting `SyntaxError` on a `type`
statement the baseline supports), suspect a stale hook environment, not
the code: pre-commit caches per-hook interpreters, and an old cache can
parse with an interpreter older than the baseline. Refresh with
`pre-commit clean` and re-run; do not pin `language_version` to an
interpreter dev machines lack.

## Rollback

This procedure undoes an *uncommitted* update only — the tree must still
contain no update commit after your pre-update checkpoint commit. (For
an already-committed update, revert with a new history-preserving
commit — `git revert` the update commit — instead; do not rewrite
history.)

An update can leave three kinds of changes, and each needs its own
handling — a single restore command does not cover all of them:

1. Commit (or stash) before updating, so the checkpoint exists. The
   update itself must run on a clean tree.
2. Inventory the damage with `git status`: expect modified tracked
   files, possibly staged changes, and new untracked files the update
   generated.
3. Unstage everything without touching the worktree:
   `git reset` (leaves working-tree changes in place).
4. Restore modified tracked files, including the answers file:
   `git checkout -- .` (equivalently
   `git restore --source <pre-update-ref> -- .`). Verify the recorded
   answers match the checkpoint
   (`git diff <pre-update-ref> -- <answers-file>` shows nothing).
5. Remove ONLY update-generated untracked files, each reviewed by path
   (`rm <reviewed-path>...`). Never run a broad clean here:
   pre-existing ignored or untracked user work (notes, scratch, local
   configs) must survive. When in doubt whether a file is
   update-generated, check it against the pre-update commit.
6. Re-validate hooks and tests before recommitting.

Do NOT attempt to roll back across a baseline bump by feeding the old
values back in — validators in the new template reject retired answers
(a `python_version_min` below 3.12, or a minimum absent from the
supported versions, fails validation naming the minimum), because the
migration is one-way by design.

## Custom CI Gates (`enable_custom_ci`)

The template offers opt-in consumer-owned CI gates behind the
`enable_custom_ci` question (default false). With the flag off, rendered
workflows contain no custom lane; the tester still reports the
stably-named `final-gate` aggregate over the template gates.

- **Contract.** Answering true renders `custom` jobs calling your
  `.github/workflows/local--tester.yaml` (inputs: platforms,
  python-versions, matrix-exclusions) and
  `.github/workflows/local--releaser.yaml` (input: normalized `target`
  naming the planned dispatch shape as
  `{event}/{ref}/{index}/{publication}` — for example `push/tag/pypi/enabled`
  for an ordinary production tag push, or
  `workflow_dispatch/tag/testpypi/enabled` for a manual TestPyPI run on a
  tag; version match stays a downstream eligibility check). The tester
  reports a stably-named `final-gate` check (over the template gates,
  plus custom gates when the flag is on) for branch protection rules.
- **Ownership.** The `local--*.yaml` files are yours: template updates
  never overwrite them (`_skip_if_exists`), while the rendered callers
  stay template-owned and re-render on every update. Implement the stubs
  (they fail loudly until replaced), keeping the declared inputs.
- **Permission boundary.** Custom jobs run with `contents: read` only —
  no secrets, no publishing identity, no deployment rights. Publishing
  and deployment authorization stays in the existing privileged jobs.
  Consumer files must declare `workflow_call` as their sole event; the
  `custom-gates` linters check rejects any additional event.
- **Release wiring.** Enabled gates join the release-eligibility
  boundary: a failing, cancelled, or unexpectedly skipped custom gate
  withholds publication-branch updates, Pages deploys, PyPI publication,
  GitHub Releases, and attestations, while test, report, and package
  jobs complete. Completion is observed at direct caller jobs; an inner
  skip masked by wrapper success is a documented residual risk (accepted
  by operator decision), not a detected condition. This holds even where no publish jobs render: with
  publication disabled, the publication-branch and Pages update still
  requires custom gate success. Distribution downloads are digest-verified
  against the eligibility baseline (re-download integrity only — a
  missing or changed digest withholds the write, not a provenance
  claim), and publish restores use explicit artifact names as collision
  hygiene against accidental overlaps, not as provenance either.
  Mismatched tags follow the existing inapplicability paths, independent
  of gate results.
- **Trust premise (operator-owned).** Release runs are a single trust
  domain: the selected release ref, gate code, actions, and other
  executable inputs are trusted because the operator chose reviewed
  refs (matching tags or deliberate manual dispatches), not because
  triggers alone establish trust. Operator prerequisites: restrict
  tag creation to trusted maintainers, and treat dispatch ref
  selection as a privileged act. Untrusted pull-request contributions
  cannot feed writer runs (tester runs are writer-free). If this
  premise ever fails, enforced artifact binding becomes necessary
  before enabling this configuration.
- **Escape hatch and rollback.** Flip the flag back to false and update:
  custom jobs vanish from the render and behavior matches a project
  that never enabled the flag. Your `local--*.yaml` files remain on
  disk, harmless and inert.
- **Branch protection (operator-owned).** Requiring `final-gate` (and
  any release checks) in branch protection, plus the sequencing of
  activating or standing down those requirements during rollout, is a
  repository-administration decision, not template content. Add the new
  check as required only after confirming it on a green run, and retain
  existing protections until the switch; before reverting to a render
  that omits `final-gate`, restore the prior required checks and remove
  `final-gate` from the required checks. Flipping the
  custom flag off is not a rollback of the aggregate. Coordinate
  it with whoever holds repository settings; the template only
  guarantees the job name is stable.

## Release Fragment Gate

Publication-enabled renders enforce towncrier fragment presence at
release time; there is no opt-in flag, because enforcement is the
point.

- **Scope.** The gate applies only on push events to version tags in
  publication-enabled renders. The `check-if-release` job counts
  non-symlink regular `*.rst` files under `.auxiliary/data/towncrier/`
  and emits a distinct `fragments-present` signal alongside the
  unchanged tag-match build decision, so the package remains
  eligible on matching tags and the late wheel-version check runs
  on otherwise eligible runs; on fragmentless runs it does not
  execute, because the eligibility job skips through the needs
  cone. A `.gitignore`, an `*.rst`-named subdirectory, and
  symlinked entries never satisfy the signal; a missing directory
  reports absent.
- **Withholding.** On an absent signal every publishing write is
  withheld: the publication-branch update and Pages deploy in
  `docsgen`, and PyPI/GitHub publication (including attestations)
  through the publication-eligibility chain. Test, report, and
  package jobs complete subject to their existing prerequisites
  (a fragmentless mismatched tag already has `is-release=false`
  and no package build), and the run stays green —
  fragmentlessness is ineligibility with a reason named in the
  upstream check summary, never a red run from the gate itself.
  With custom gates enabled the two withhold independently.
- **Manual-dispatch exception.** Manual dispatch on a tag or a
  branch ref bypasses the gate and the signal reports present:
  deliberate operator ref selection is the trust premise (the same
  premise as the custom-gates contract), so staging runs on a tag
  are not gated. This exception is deliberate and documented here
  rather than hidden.
- **Limitation.** Presence is not coverage: a standing orphan
  (`+*.rst`) fragment satisfies the signal without describing the
  release. The gate catches the zero-fragment bypass class, not
  the stale-fragment variant — do not oversell it.
- **Publication-disabled projects** render no fragment logic at all
  and their docs writes proceed exactly as before. Rollback is
  reverting the template adoption commit; there is no flag to flip.

## Release Validation

Execute on a scratch downstream adopting the template (never by
pushing throwaway matching tags to a production repository), and
confirm the eligible-writers shape on the actual dogfood release:

- [ ] Fragmentless: push a version tag matching the scratch package
  version with no `*.rst` fragments. Assert test, report, and package
  complete subject to their existing prerequisites; `docsgen` is
  skipped; `check-if-publish` is skipped through the needs cone;
  `publish-pypi` and `publish-github` do not run and no attestations
  are produced; the upstream check summary names the missing
  fragments; the run completes without failure from the gate.
- [ ] Fragment-carrying: push the same shape with one fragment.
  Assert each writer runs exactly where its existing conditions
  allow, at non-publishing destinations where possible.
- [ ] Manual dispatch on the tag ref and on a branch ref both bypass
  the fragment gate with behavior per existing rules.
- [ ] Flag-off aggregate: with `enable_custom_ci` false, confirm the
  tester `final-gate` fails when test or report fails, is cancelled,
  or unexpectedly skips, and passes when both succeed.
- [ ] Dogfood release of this change: a fragment is present, so the
  signal reports present and eligible writers proceed per the
  existing tag/index rules; record the run link in the release notes.

## Fixup Guard Hook

Generated projects ship a pre-push guard consumed from
`git-hooks-common` at rev `v1.0.0` (the `check-fixup-push` hook,
wired first among the pre-push hooks; no vendored script copy)
that refuses pushes introducing `fixup!`,
`squash!`, or `amend!` commits to `master` or `release-*`
branches. Its guarantee is the update pre-commit presents: an
ordinary update to an existing protected ref whose old object is
locally known checks old..new. Later updates in a multi-ref push
may be unseen, creations or updates whose old object is locally
missing may be unpresented, and presented creations can arrive
with a synthesized FROM/TO range (which can revisit merged side
history) or root-introducing style with ref names but no FROM/TO
range (resolved locally over protected-history baseline) — those
shapes are stated limits, not coverage. Tags and
feature/review branches are exempt, where unsquashed stacks
legitimately live until approval. The guard is an early warning
at the push boundary, not a server-side gate: `--no-verify`
bypasses it, and branch protection remains the authoritative
control. Pilot installations that placed the guard in the legacy
slot (`pre-push.legacy`) retire it under Principle 5 — actual
hooks path via `git rev-parse --path-format=absolute --git-path
hooks`, regular file only (never a symlink), exact marker
`Reject fixup commits entering protected branches`, uncertain
occupants left untouched, so Git LFS or any other legacy hook
stays intact. No deferral logic remains: the regular entry always
judges the presented update. The script also reads raw stdin ref lines when run
directly as a Git hook; that mode remains available for native
installs but is not a template-managed configuration.

## Platform Exclusions

CI platform selection is answer-driven: `operating_systems` and
`cpu_architectures` declare the axes, and `platform_exclusions`
lists `os:cpu` pairs (for example `macos:x86_64`) excluded from
emission. The defaults preserve the historical runner matrix
exactly (`ubuntu-latest`, `macos-latest`, `windows-latest`). New
answers carry defaults, so a standard update with `--defaults`
records them without interaction the first time they appear; to
change the matrix, supply these values via `--data-file` on update
(see Principle 4; never edit the rendered initializer or the
answers file). Selections that would leave a chosen
operating system with no CI cells fail the initializer loudly
naming the OS. The separate `matrix-exclusions` output still
excludes `{platform, python-version}` combinations at the tester
job level and is unchanged.

## README Markdown Cutover

The template now renders `README.md` instead of `README.rst`. The
update adds the Markdown file and removes the reStructuredText
one. **This can complete cleanly, with no conflict markers, while
silently discarding hand-written sections**: Copier three-way
merge sees the template deleting `README.rst` and adding
`README.md` with its `> TODO:` placeholders, and your hand-written
pitch, Features, and other custom sections vanish from the
working tree. Comparing against the pre-update checkpoint and
recovering those sections is therefore mandatory on every
cutover update, clean or not — never commit the update without
it.

1. Start from a checkpoint commit (see the Rollback section
   above); the update itself must run on a clean tree. The
   checkpoint is the recovery source for everything below.
2. Run the standard update (with `--defaults`, and with the
   mascot answers copy when adopting a glyph at the same time —
   next section).
3. Compare before committing, even when the update reported no
   conflicts: read `git show <checkpoint>:README.rst` alongside
   the new `README.md` and re-apply every hand-written section.
   The pitch goes back as a paragraph below the template-owned
   blurb line (dropping any hand-authored mascot glyph, which
   the blurb line now supplies); hand-written sections such as
   Features take the place of the template's `> TODO:`
   blockquotes; keep any links or scope text with the pitch.
4. Do the same comparison for the documentation index: read
   `git show <checkpoint>:documentation/index.rst` against the
   new `documentation/index.md` and carry over every customized
   entry (extra toctree documents, include targets). The new
   index includes the README through MyST; for a sources-shaped
   package README the include path is
   `../sources/<package>/README.md`.
5. Delete `README.rst` (and the old `index.rst`, when replaced)
   once their content has moved.
6. Packaging follows automatically for template-rendered projects
   (the `project.readme` field names `README.md` as
   `text/markdown`; Rust-extension renders name it in the
   `[tool.maturin]` include list). Projects with a sources-shaped
   package README hand-update the same two fields (`file` becomes
   `sources/<package>/README.md`) and confirm the sdist bundles
   the Markdown file.
7. Heading anchors change with the format; links to
   reStructuredText-generated anchors break — that is accepted.
   Verify the documentation and distribution builds are clean
   before committing.

Rollback follows the Rollback procedure above; pinning `_commit`
alone is not a rollback (it leaves converted files and metadata in
place).

## README Mascot Glyph

The `mascot_glyph` answer (default empty) prefixes the README
blurb when set: the blurb line renders as `<glyph> **<description>**`
while the pyproject `description` always stays plain text. The
`description` answer is now optional (explicit empty default);
omitting it renders no blurb line. Projects whose README blurb
already carries a hand-edited glyph should converge at their next
template sync instead of keeping the hand edit: copy the saved
answers file to just outside the checkout (for example
`../mascot-answers.yaml`), add `mascot_glyph` there, and drive the
update with that copy (`copier update --answers-file
.auxiliary/configuration/copier-answers.yaml --data-file
../mascot-answers.yaml --skip-answered --defaults`; never edit
the saved
answers file itself). Resolve the blurb-line conflict by taking
the template-rendered line and deleting the hand-added glyph,
keeping any links or scope text in the paragraph below the pitch.
Start from a full copy of the saved answers (not a partial
file) and add the glyph. `--defaults` only fills questions the
copy does not answer; stale values in the copy are validated
as-is and can fail the target template (for example a retired
`python_version_min` below the target floor fails validation
despite `--defaults`). When glyph adoption combines with a
baseline migration, first overlay the target baseline's values
into the copy — replace its `python_version_min` and
`python_versions` with the baseline's, discarding the stale
keys — or complete the baseline update on its own first.
During the Markdown cutover, set the glyph in the same copy so
format and glyph converge in one update. To remove a
glyph later, set the answer empty the same way (the bold pitch
remains).
