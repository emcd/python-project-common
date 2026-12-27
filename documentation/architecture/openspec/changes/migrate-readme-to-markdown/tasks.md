## 1. Template Answer and README

- [x] 1.1 Add the `mascot_glyph` answer (type str, default empty, Rust
  help wording) directly after `description` in `copier.yaml`, and give
  `description` an explicit `default: ""`.
- [x] 1.2 Create `template/README.md.jinja` per design D1/D2/D5:
  Markdown title and linked-image badges (no license comment
  header; dropped during implementation per amended D1)
  under the existing conditionals, the template-owned blurb line after
  the badges, blockquote TODOs (the second under a new `## Usage 💡` heading),
  fenced installation methods, and the
  Contribution / Additional Indicia / catalog sections.
- [x] 1.3 Render the catalog with the Rust template's Markdown loop
  format (separators inside the conditionals, single-backtick blurbs)
  so no rendered line carries trailing whitespace.
- [x] 1.4 Remove `template/README.rst.jinja`.

## 2. Template Packaging and Documentation Wiring

- [x] 2.1 In `template/pyproject.toml.jinja`, point the readme field at
  `README.md` with `text/markdown` content type and name `README.md`
  in the `[tool.maturin]` include list (Rust-extension renders).
- [x] 2.2 Replace `template/documentation/index.rst` with `index.md`
  using a MyST `{include}` of `../README.md` and a fenced `{toctree}`
  carrying the existing entries; remove the `.rst` file.
- [x] 2.3 Add `myst_heading_anchors = 3` to
  `template/documentation/conf.py.jinja`, matching this repository's
  root Sphinx config.

## 3. Consumer Runbook

- [x] 3.1 Add a cutover section to
  `documentation/applying-template-updates.md` covering the rename,
  conflict resolution (template file wins, hand pitch re-applied below
  the blurb line, links preserved), the sources-shaped package README
  variant (readme path/content-type and index include updates), and
  the heading-anchor breakage note.
- [x] 3.2 Add the glyph adoption procedure to the same section: copy
  the saved answers file beside the checkout, add `mascot_glyph`,
  drive the update with that copy via `--data-file` and
  `--skip-answered`, never editing the saved answers file; removal by
  setting the answer empty.

## 4. Dogfood Migration in This Repository

- [x] 4.1 Run the template update with an outside-checkout answers
  copy carrying `mascot_glyph` set to the snake glyph, producing the
  root `README.md`; confirm the saved answers record the glyph through
  the update rather than by hand edit.
- [x] 4.2 Re-apply this repository's pitch paragraph below the
  template blurb line in the root `README.md` with the hand-authored
  leading glyph dropped, preserve the hand-written Features section
  in place of the template's first TODO placeholder, and remove
  `README.rst`.
- [x] 4.3 Hand-convert `sources/emcdproj/README.rst` to
  `sources/emcdproj/README.md` with content preserved, point
  `pyproject.toml`'s readme field at the Markdown file with
  `text/markdown`, and remove the `.rst` file.
- [x] 4.4 Replace `documentation/index.rst` with `index.md` including
  `../sources/emcdproj/README.md` via MyST.

## 5. Validation

- [x] 5.1 Render the template with default and maximum configurations
  plus an `enable_rust_extension: true` render; confirm `README.md`
  structure, blurb line with glyph set and unset, exactly one blank
  line between the final primary badge and the blurb line in both
  publication states, no blurb line or stray blank line when the
  description is empty, and updated packaging metadata (maturin
  include naming `README.md` in the Rust-extension render). Also
  render with the `description` key omitted entirely from the data
  file and confirm success with no blurb line (the required-to-
  optional regression check).
- [x] 5.2 Update a scratch consumer project from the pre-cutover
  template tag across the change; confirm the conflict surface matches
  the runbook guidance and resolves to a clean Markdown README.
- [x] 5.3 Confirm `git diff --check` is clean on the rendered catalog
  in all renders above (no trailing-whitespace separators).
- [x] 5.4 Build this repository's Sphinx documentation and a fresh
  generated project's documentation; confirm both index pages render
  their included Markdown README with zero warnings, the MyST
  `{include}` rendering the Markdown README with no
  license-header text in the HTML output (headers dropped per
  amended D1), the generated build showing
  the actual root `README.md` content with working heading anchors,
  and toctree plus Indices navigation retained in both builds.
  Baseline exceptions recorded: 22 pre-existing `toc.not_included`
  warnings for `documentation/common/` documents and one
  pre-existing `ref.class` warning in `documentation/api.rst`;
  zero new warnings.
- [x] 5.5 Build sdist and wheel for a generated project and confirm
  its root `README.md` is bundled via `project.readme` with Markdown
  long-description metadata and the Rust-extension render's
  `[tool.maturin]` include names `README.md`; separately build this
  repository's distributions and confirm
  `sources/emcdproj/README.md` is the file bundled under its
  `project.readme` field.
- [x] 5.6 Run the existing template validation suite green.

## 6. Changelog

- [x] 6.1 Add a Towncrier `enhance` fragment describing the Markdown
  README cutover and the new `mascot_glyph` answer.
