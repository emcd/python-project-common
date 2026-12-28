# Reproducible verification for the extensible-gates implementation

All commands run from the repository root. No tags are pushed, no
releases are created, no artifacts are uploaded: every check is
non-publishing. Live GitHub execution (end-to-end dispatch shapes,
collision-matrix runs, dogfood) stays pending under tasks 4.2, 4.8,
4.9, and 4.11.

## 1. Fresh renders, both flag directions

```sh
M=$(mktemp --suffix=.yaml)
cat data/copier/answers-maximum.yaml \
  .auxiliary/data/copier/python-baseline-3.12.yaml > $M
printf 'enable_custom_ci: true\n' >> $M
rm -rf /tmp/render_max && mkdir -p /tmp/render_max
copier copy --vcs-ref=HEAD --data-file "$M" --defaults . /tmp/render_max
```

Repeat with `answers-default.yaml` and without the `printf` line for
the flag-off render. Flag-off assertion: `grep -rn custom local--`
over the rendered `.github/workflows/` finds only the inert stub
files, and `tester.yaml`/`releaser.yaml` are byte-identical to the
pre-change render.

## 2. Fixture harness (snippet fixtures + predicate audits)

```sh
python3 documentation/architecture/openspec/changes/extensible-gates/fixtures/gate_fixtures.py /tmp/render_max
```

Expected: `ALL FIXTURES PASS`. Coverage: final-gate reducer over
all-success / failed / cancelled / unexpectedly-skipped direct
prerequisites (plus the synthetic skipped-inner case, marked as
reducer-only); the accepted residual demonstrated (masked inner skip
passes at the real all-success boundary); final-gate needs and
`always()`; docsgen / publish-pypi / publish-github predicates;
attestation inside the gated job; digest-verify step ordering;
explicit per-platform restores; least-privilege custom jobs; the
four-slot target encoding.

## 3. Digest tamper and omission (re-download integrity)

```sh
D=$(mktemp -d)
printf 'wheel-bytes-v1' > $D/pkg-1.0-py3-none-any.whl
# baseline = sha256 map of $D; then:
printf 'wheel-bytes-v2' > $D/pkg-1.0-py3-none-any.whl
# recompute and compare: mismatch must fail closed.
# Omit the baseline instead: with nothing to compare against,
# verification must fail closed.
```

## 4. workflow_call-only validator fixtures

```sh
python3 .auxiliary/scripts/validate-custom-gates.py
# stock stubs pass; no local files also passes.
T=$(mktemp -d) && mkdir -p $T/.github/workflows
cp template/.github/workflows/local--tester.yaml \
  $T/.github/workflows/local--tester.yaml
python3 - <<'EOF'
from pathlib import Path
import sys
p = Path(sys.argv[1]) / '.github/workflows/local--tester.yaml'
p.write_text(p.read_text().replace(
    '  workflow_call:', '  workflow_call:\n  pull_request_target:'))
EOF
(cd $T && python3 template/.auxiliary/scripts/validate-custom-gates.py)
# must exit 1 naming the forbidden event.
```

## 5. True Copier update flow (both directions + repeat identity)

Use two sequential git repositories: `/tmp/tpl` seeded from the
pre-change commit, then overwritten with HEAD content and committed;
a scratch project copied from the first. Update with the runbook
flags:

```sh
cd /tmp/proj
copier update -a .auxiliary/configuration/copier-answers.yaml \
  --data-file <(printf 'enable_custom_ci: true\n') --defaults
```

Assert: lanes render and the answer is recorded; implemented stubs
survive a repeat update byte-identical; flipping the flag back leaves
zero `custom`/`local--`/`final-gate` references with callers
byte-identical to never-enabled renders.

## 6. Digest imports flag parity

Render flag-off (step 1 without the `printf` line) and assert zero
matches for `sha256|dump_json|dist-sha256|custom` in the rendered
`releaser.yaml`.
