# Reproducible verification for the release-fragment-gate implementation

All commands run from the repository root. No tags are pushed, no
releases are created, no artifacts are uploaded: every check is
non-publishing. Live GitHub execution of the fragmentless and
fragment-carrying shapes stays with the release-validation checklist
below, executed on the dogfood release carrying this change.

## 1. Fresh renders, all flavors

```sh
M=$(mktemp --suffix=.yaml)
cat data/copier/answers-maximum.yaml \
  .auxiliary/data/copier/python-baseline-3.12.yaml > $M
rm -rf /tmp/render_pub && mkdir -p /tmp/render_pub
copier copy --vcs-ref=HEAD --data-file "$M" --defaults . /tmp/render_pub

D=$(mktemp --suffix=.yaml)
cat data/copier/answers-default.yaml \
  .auxiliary/data/copier/python-baseline-3.12.yaml > $D
rm -rf /tmp/render_nopub && mkdir -p /tmp/render_nopub
copier copy --vcs-ref=HEAD --data-file "$D" --defaults . /tmp/render_nopub

printf 'enable_custom_ci: true\n' >> $M
rm -rf /tmp/render_custom && mkdir -p /tmp/render_custom
copier copy --vcs-ref=HEAD --data-file "$M" --defaults . /tmp/render_custom
```

Expected: the publication-enabled renders carry `fragments-present`
and the fragment conjunct on `docsgen`; the publication-disabled
render contains no `fragment` reference at all and its `docsgen`
condition is unchanged. The custom-enabled render carries both the
fragment conjunct and the custom conjunct.

Template/rendered sync: render with this repository's recorded answers
(`.auxiliary/configuration/copier-answers.yaml`) and compare
`.github/workflows/releaser.yaml` against the committed rendered copy;
they are byte-identical.

## 2. Fixture harness (snippet execution + predicate audits + cone)

```sh
python3 documentation/architecture/openspec/changes/release-fragment-gate/fixtures/fragment_fixtures.py \
  /tmp/render_pub /tmp/render_nopub /tmp/render_custom
```

Expected: `ALL FIXTURES PASS`. Coverage: the shipped
`check-if-release` decide snippet executed over fixture trees (empty
directory, `.gitignore`-only, `*.rst` subdirectory, symlinked entry,
missing directory, one fragment, standing orphan, manual dispatch on
tag and on branch, mismatched tag) with outputs and step-summary
reason asserted; exact normalized writer guards and dependency edges
pinned against the reviewed shapes in both publication flavors and
the custom-enabled flavor (distinct signal, `docsgen` direct
conjunct with exact operator and operand, package build not
fragment-gated, `check-if-publish` needs plus pinned signal-folding
lines with the late METADATA check preserved, publish jobs gated by
the decision, attestation inside the gated job), so a reversed or
disjoined guard fails the harness; and the needs cone evaluated from
those rendered guards under documented GitHub semantics for the
fragmentless, fragment-carrying, on-tag-dispatch, and
mismatched-tag shapes, plus the combined DAG with extensible gates
(fragment absence and custom-gate failure each withhold
independently).

The cone evaluation is modeled evidence from the audited render, not
proof of live writer outcomes and not a live run. The live shapes
are the checklist below.

## 3. Release-validation checklist (dogfood release)

Execute on a scratch downstream adopting the template (never by
pushing throwaway matching tags to a production repository), and
confirm the eligible-writers shape on the actual dogfood release:

- [ ] Fragmentless: push a version tag matching the scratch package
  version with no `*.rst` fragments. Assert test, report, and package
  complete subject to their existing prerequisites; `docsgen` is
  skipped; `check-if-publish` is skipped
  through the needs cone; `publish-pypi` and `publish-github` do not
  run and no attestations are produced; the upstream check summary
  names the missing fragments; the run completes without failure
  from the gate.
- [ ] Fragment-carrying: push the same shape with one fragment.
  Assert each writer runs exactly where its existing conditions
  allow, at non-publishing destinations where possible.
- [ ] Manual dispatch on the tag ref and on a branch ref both bypass
  the gate with behavior per existing rules.
- [ ] Dogfood release of this change: a fragment is present, so the
  signal reports present and eligible writers proceed per the
  existing tag/index rules; record the run link in the release notes.
