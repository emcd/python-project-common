## Why

The template renders `README.rst`, so every consumer hand-writes the
pitch paragraph (including any mascot glyph) below the badges, and that
hand edit conflicts on every template update. The fleet standard has
moved to Markdown (the Rust template already renders `README.md`, and
the `cs-edit-readme` skill codifies Markdown layout), so the Python
template's README format is now the odd one out. Sequenced after the
catalog sync (Wave 2 slice 1), this change cuts the template README over
to Markdown and folds in the Rust template's `mascot_glyph` answer so
consumers make the format migration and the glyph adoption in a single
update instead of two.

## What Changes

- **BREAKING** The template renders `README.md` instead of `README.rst`;
  updating consumers receive the new file and lose the old one, with the
  hand-written pitch re-applied below the template-owned blurb line per
  the runbook. Project `pyproject.toml` files rendered from the template
  point `project.readme` at `README.md` (`text/markdown`); Hatchling
  bundles that file automatically, and Rust-extension renders name it
  in the `[tool.maturin]` include list as today.
- A new optional `mascot_glyph` Copier answer (default empty) prefixes
  the README blurb line, mirroring the Rust template: the blurb renders
  as `<glyph> **<description>**` while the pyproject `description`
  stays plain text. Giving `description` an explicit empty default
  also makes it optional where it is currently a required prompt; this
  intentional relaxation does not affect projects with saved answers.
  This also gives the template a blurb line for the
  first time; until now consumers authored the whole pitch paragraph.
- The Sphinx documentation index includes the Markdown README through
  MyST (`index.md` with an `{include}` directive) instead of the
  reStructuredText `.. include::` of `README.rst`; the template Sphinx
  config also gains `myst_heading_anchors = 3`, matching this
  repository's config.
- Catalog entries keep their separators inside the Jinja conditionals,
  so rendered lines carry no trailing whitespace (Tier-1 finding on the
  catalog sync; no hand-trimmed mirrors).
- The `.. todo::` placeholders in the template README become Markdown
  blockquote TODOs, matching the Rust template.
- Dogfood: this repository's root `README.rst` and
  `sources/emcdproj/README.rst` become Markdown, `mascot_glyph` is set
  to the snake glyph in the saved answers, the Sphinx index and
  `pyproject.toml` readme field follow, and the runbook gains migration
  guidance covering both the format cutover (including the
  sources-shaped package README variant) and glyph adoption via an
  answers-file copy driven through `--data-file`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `project-lifecycle`: adds a requirement that template-generated
  projects render a Markdown README with a template-owned blurb line
  (optional `mascot_glyph` prefix, bold description, plain pyproject
  description), Markdown packaging metadata, a MyST-included README in
  the Sphinx index, and separator-clean catalog rendering.

## Impact

- Template: `copier.yaml`, `template/README.rst.jinja` (replaced by
  `template/README.md.jinja`), `template/pyproject.toml.jinja`,
  `template/documentation/conf.py.jinja`,
  `template/documentation/index.rst` (replaced by `index.md`).
- This repository (dogfood): `README.rst`, `sources/emcdproj/README.rst`,
  `pyproject.toml`, `documentation/index.rst`, saved Copier answers.
- Consumer runbook: `documentation/applying-template-updates.md` gains
  cutover and mascot sections; downstream projects adopt on their next
  update.
- Release: minor (new answer, changed rendered output). A Towncrier
  `enhance` fragment records the change.
