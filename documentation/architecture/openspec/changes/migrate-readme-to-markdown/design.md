## Context

`template/README.rst.jinja` renders a reStructuredText README whose only
description content is a `.. todo::` placeholder; consumers replace the
placeholder with a hand-written pitch paragraph. The pyproject
`description` is rendered plain (`template/pyproject.toml.jinja:20`) and
never appears in the README. The Rust template already renders
`README.md` with a template-owned blurb line, and since 2026-12-27
(prefixing commit `556b4b8`, runbook `1e1ae43`) an optional
`mascot_glyph` answer on that line, ending the hand-edited glyph/bold
conflict surface on updates. Python consumers have the same conflict
surface, amplified by the format itself: the fleet README standard
(`cs-edit-readme`) is Markdown-first.

Current Python surfaces: `copier.yaml` `description` (lines 54-56, no
`mascot_glyph`, no explicit default); `template/pyproject.toml.jinja`
readme field (`README.rst`, `text/x-rst`, line 23) and the
`[tool.maturin]` include list (line 276, Rust-extension renders only;
the Hatch sdist `only-include` does not list the README because
Hatchling bundles `project.readme` automatically); `template/documentation/index.rst:20` includes
`../README.rst` via docutils `.. include::`. This repository dogfoods a
divergent shape: the root `README.rst` is the rendered file, while
`pyproject.toml:15` reads `sources/emcdproj/README.rst` and
`documentation/index.rst:20` includes that path. `myst-parser` is
already a dev dependency of both the template and this repository, and
the catalog blurbs use RST double-backtick literals. Tier-1's
catalog-sync approval recorded that the current Jinja emits
unconditional spaces around optional catalog links; separators belong
inside the conditionals, with no hand-trimmed mirror.

Sequencing is settled: catalog first (landed, `0ca42b2`), cutover
second, with `mascot_glyph` folded in by operator decision so consumers
migrate format and glyph in one update.

## Goals / Non-Goals

**Goals:**

- Template renders `README.md` in the fleet Markdown layout (title,
  badges, blurb, Installation, Contribution, Additional Indicia,
  catalog), byte-stable across renders with no trailing-whitespace
  separators.
- `mascot_glyph` answer with Rust semantics: empty default, prefixes
  the bold blurb when set, pyproject description stays plain.
- Packaging metadata (readme file/content-type, maturin include for
  Rust-extension renders) and the Sphinx index follow the format change
  for template consumers and for this repository's sources-shaped
  dogfood; the template Sphinx config gains `myst_heading_anchors = 3`.
- Runbook migration guidance for the cutover and glyph adoption,
  including the sources-shaped variant.
- This repository dogfoods the result end to end (root and package
  READMEs, answers, docs build).

**Non-Goals:**

- Converting any other reStructuredText documentation (API pages,
  changelog, contribution guide stay RST).
- Changing any consumer's `description` answer value; in particular
  this repository's PyPI summary metadata is untouched.
- Dissolving or restructuring the `emcdproj` package (tracked
  separately as `todos/handbook/46`).
- Changing the documentation site publisher (doxite) contract.

## Decisions

### D1. Markdown conversion mapping

`template/README.md.jinja` mirrors the current rendered structure:
no license header comment (an HTML-comment header survives the MyST
`{include}` and is emitted verbatim into built pages, failing the
task 5.4 clean-output gate; the Rust Markdown README likewise
carries none), `# {{ distribution_name }}`
title, linked-image badges `[![alt](img)](target)` grouped under the
same `enable_publication` conditionals as today, `## Installation 📦`
with `###` method subsections and fenced `sh` blocks, `## Contribution 🤝`,
`## Additional Indicia`, and `## Other Projects by This Author 🌟`.
The catalog loop copies the Rust template's Markdown loop format
exactly — separators inside the `{% if %}` branches — and blurbs are
normalized from RST double-backtick literals to single-backtick code
spans, matching the Rust catalog bytes. Alternative considered:
transliterating the RST line by line; rejected because badge/link and
separator defects would carry over.

### D2. Template-owned blurb line plus `mascot_glyph`

Add the blurb line the Python template never had, immediately after the
badges and before the TODO blockquote:

```
{% if description %}{% if mascot_glyph %}{{ mascot_glyph }} {% endif %}**{{ description }}**{% endif %}
```

`mascot_glyph` sits directly after `description` in `copier.yaml` with
the Rust wording and `default: ""`; `description` gains an explicit
`default: ""` for parity (an intentional required-to-optional change: the key is a required
prompt today, verified by a `--defaults` render failing with
`Question "description" is required` when the key is omitted;
saved consumer answers are unaffected). The
pyproject description stays plain, as Cargo's does. Alternatives
rejected: prefixing only a glyph (renders a lone glyph line, since
there is no owned pitch text to prefix); leaving the pitch hand-written
(rejected by the change premise — that is the conflict surface being
removed).

### D3. Fold the glyph into the cutover

One consumer migration: the file rename already forces README conflict
resolution, so glyph adoption rides the same update via the runbook's
answers-copy procedure (adapted from the Rust runbook section: copy the
saved answers beside the checkout, add `mascot_glyph`, drive the update
with that copy through `--data-file … --skip-answered`, never edit the
saved answers). Landing separately was rejected: it would write the
blurb line in RST, rewrite it in Markdown, ship two minor releases, and
give consumers the blurb-line conflict twice.

### D4. Sphinx index includes Markdown through MyST

`template/documentation/index.rst` becomes `index.md` using MyST's
`{include}` directive for `../README.md` and a fenced `{toctree}`
directive; the dogfood index mirrors this against
`../sources/emcdproj/README.md`. Keeping `.. include::` was rejected:
docutils parses included content as reStructuredText, so Markdown
would break. Adding an mdinclude extension was rejected as a new
dependency when `myst-parser` (already present) provides `include`.
`source_suffix` in `documentation/conf.py` / the template conf already
maps `.md`, and the root document name `index` is suffix-agnostic.
This step also adds `myst_heading_anchors = 3` to
`template/documentation/conf.py.jinja`: this repository's root conf
sets it (line 189) and `cs-edit-readme` relies on it for `#`--`###`
MyST auto-anchors, but the template conf omits it. The docs build in
validation proves the wiring before release.

### D5. TODO placeholders become blockquote TODOs

Both `.. todo::` lines in the README template become `> TODO: …`
blockquotes, matching the Rust template, and the second gains a
preceding `## Usage 💡` heading (Rust template and `cs-edit-readme`
canonical section order) so fresh renders inherit the section.
`todo_include_todos` remains
in the Sphinx config for the RST pages that still use it; it simply no
longer applies to the README.

### D6. Dogfood pitch handling

This repository sets `mascot_glyph` to the snake glyph in its saved
answers and re-applies its current hand-written pitch paragraph below the
template blurb line with the hand-authored leading snake glyph
dropped (the blurb line now supplies the glyph; keeping it would
duplicate the mascot), per the Rust runbook's "keep scope text below
the pitch" guidance. Its hand-written Features section is likewise
preserved, taking the place of the template's first `> TODO:`
placeholder in the dogfood render.
Changing the `description` answer to the pitch sentence was rejected:
`description` also feeds the PyPI project summary, and silently
rewriting published metadata is outside this change's scope. The
package README (`sources/emcdproj/README.rst`) is hand-converted to
Markdown with content preserved; it is not template-rendered, so its
conversion is a dogfood edit plus runbook guidance for sources-shaped
consumers (readme path and content-type, index include path).

## Risks / Trade-offs

- [Consumer updates conflict on the README rename and the new blurb
  line] → Accepted and guided: the runbook cutover section walks the
  resolution (take the template file, re-apply the pitch below the
  blurb, preserve links); the glyph answers-copy trick removes the
  glyph from the conflict entirely.
- [MyST `{include}` of a file outside the source directory misbehaves
  in the hosted doxite build] → The local Sphinx build is a validation
  gate here; if include resolution fails, the fallback is keeping the
  include target inside the docs tree via the existing `.. include::`
  only for a rendered RST copy, which the implementation would surface
  to reviewers rather than improvise.
- [Entrenched heading anchors (RST-generated) break for consumers] →
  Accepted BREAKING consequence of the format change; the runbook notes
  it. Anchor stability was never part of the template contract.
- [PyPI rejects or mis-renders the Markdown long description] →
  `text/markdown` content-type plus a built-distribution check
  (sdist/wheel metadata renders) in validation tasks.
- [Folded scope couples a small proven change to a larger review] →
  Mitigated by the Rust precedent being copied rather than designed
  fresh; the glyph pieces are separable commits inside the change if a
  reviewer asks to split them.

## Migration Plan

1. Add `mascot_glyph` (and explicit `description` default) to
   `copier.yaml`.
2. Replace `template/README.rst.jinja` with `template/README.md.jinja`
   per D1/D2/D5, update `template/pyproject.toml.jinja` readme field
   and `[tool.maturin]` include, add `myst_heading_anchors = 3` to
   `template/documentation/conf.py.jinja`, and convert
   `template/documentation/index.rst` to `index.md` per D4.
3. Write the runbook sections: cutover migration (rename expectations,
   conflict resolution, sources-shaped variant, anchor note) and glyph
   adoption (D3 procedure).
4. Dogfood this repository: `copier update` driven by an answers copy
   carrying `mascot_glyph`, producing root `README.md`; hand-convert
   `sources/emcdproj/README.md`; update root `pyproject.toml` readme
   field and `documentation/index.rst` → `index.md`.
5. Validate: fresh renders (default and maximum configurations) and a
   scratch consumer update across the cutover; `git diff --check`
   clean on rendered catalogs; Sphinx docs build; distribution build
   with Markdown long description; existing template validation suite.
6. Towncrier `enhance` fragment; release as the next minor under the
   standing tag gate (CI green first, operator-authorized).

Rollback: before release, revert the change's commits. After release,
consumers follow the runbook's Rollback procedure (checkpoint commit
before updating, inventory, restore tracked files including the
answers file from the checkpoint, remove only update-generated
untracked files, re-validate; `git revert` for an already-committed
update). Pinning `_commit` alone is not a rollback: it leaves the
converted files and metadata in place and breaks the saved-answers
rule.

## Open Questions

- Dogfood pitch: D6 keeps the hand pitch below the blurb line. If
  reviewers prefer the pitch to become the blurb (accepting the PyPI
  summary change), that is a one-line answers change at implementation
  time — flagged here because it changes published metadata.
- Hosted doxite build behavior for the MyST include (D4) is verified
  by the local Sphinx build during implementation; hosted parity is
  re-checked at release time per standing practice.
