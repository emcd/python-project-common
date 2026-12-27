## ADDED Requirements

### Requirement: Markdown README Rendering

The template SHALL render each generated project's README as Markdown
(`README.md`) whose blurb line is template-owned: when a description is
set, the line renders the description in bold, prefixed by the optional
`mascot_glyph` answer (default empty) followed by a space when set; the
packaging `description` metadata SHALL remain plain text regardless of
the glyph. Generated `pyproject.toml` files SHALL declare the Markdown
README (`text/markdown`) ; Hatchling projects SHALL bundle it into the sdist through that
field with no include-list edit, and Rust-extension (maturin)
projects SHALL name it in the `[tool.maturin]` include list.
The Sphinx documentation index SHALL include the Markdown README
through MyST so the rendered site shows the README content. Catalog
entries in the README SHALL place link separators inside their Jinja
conditionals so rendered catalog lines carry no trailing whitespace.

#### Scenario: Fresh render produces a Markdown README

- **WHEN** a developer generates a project from the template
- **THEN** the project contains `README.md` with Markdown title,
  badges, Installation, Contribution, and catalog sections, and no
  `README.rst` is rendered

#### Scenario: Mascot glyph prefixes the blurb

- **WHEN** the `mascot_glyph` answer is set (for example to an emoji)
  and a description is provided
- **THEN** the README blurb line renders as `<glyph> **<description>**`
  while the pyproject `description` remains the plain description text

#### Scenario: No glyph renders the bold description alone

- **WHEN** the `mascot_glyph` answer is empty and a description is
  provided
- **THEN** the README blurb line renders as `**<description>**` with no
  leading glyph or stray space

#### Scenario: Empty description renders no blurb line

- **WHEN** no description is provided
- **THEN** the README contains no blurb line, no lone glyph, no empty
  bold span, and no stray blank line where the blurb would appear

#### Scenario: Packaging metadata follows the format

- **WHEN** a project is generated from the template
- **THEN** its `pyproject.toml` readme field names `README.md` with
  content type `text/markdown` (which Hatchling bundles into the sdist
  automatically), and when the Rust extension is enabled its
  `[tool.maturin]` include list names `README.md`

#### Scenario: Badge-to-blurb spacing is stable

- **WHEN** a description is set, with publication enabled or disabled
- **THEN** exactly one blank line separates the final primary badge
  from the blurb line

#### Scenario: Documentation index includes the Markdown README

- **WHEN** the generated project's Sphinx documentation is built
- **THEN** the index page includes the rendered `README.md` content
  through the MyST include without build errors

#### Scenario: Catalog rendering has no trailing separators

- **WHEN** a project is generated (with or without publication enabled
  and with catalog entries lacking package-registry links)
- **THEN** no rendered catalog line ends with trailing whitespace from
  unconditional separators around absent optional links
