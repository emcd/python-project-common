# emcd-projects

[![Package Version](https://img.shields.io/pypi/v/emcd-projects)](https://pypi.org/project/emcd-projects/)
[![PyPI - Status](https://img.shields.io/pypi/status/emcd-projects)](https://pypi.org/project/emcd-projects/)
[![Tests Status](https://github.com/emcd/python-project-common/actions/workflows/tester.yaml/badge.svg?branch=master&event=push)](https://github.com/emcd/python-project-common/actions/workflows/tester.yaml)
[![Code Coverage Percentage](https://emcd.github.io/python-project-common/coverage.svg)](https://github.com/emcd/python-project-common/actions/workflows/tester.yaml)
[![Project License](https://img.shields.io/github/license/emcd/python-project-common)](https://github.com/emcd/python-project-common/blob/master/LICENSE.txt)
[![Python Versions](https://img.shields.io/pypi/pyversions/emcd-projects)](https://pypi.org/project/emcd-projects/)

🐍 **Project management utilities.**

A collection of reusable GitHub Actions workflows, Copier template for
Python projects, and Python package for project management.

## Features

🖨️ **Project Template**

- Python environment management and packaging via Hatch.
- Sphinx documentation framework.
- Quality assurance tools configuration.
- Optional Rust extension support via PyO3/Maturin.
- Optional standalone executable via PyInstaller.
- Property-based testing support (Hypothesis/proptest).

🔄 **Reusable GitHub Workflows**

- Testing across multiple Python versions and platforms.
- Documentation generation and publication.
- Package building and publication.
- Code quality reporting.

📦 **Project Maintenance Package**

- Maintains static site with versioned documentation and coverage reports.
  No need to hook up ReadTheDocs, Codecov, etc....

## Installation 📦

### Method: Install Executable Script

Install via the [uv](https://github.com/astral-sh/uv/blob/main/README.md)
`tool` command:

```sh
uv tool install emcd-projects
```

or, run directly with [uvx](https://github.com/astral-sh/uv/blob/main/README.md):

```sh
uvx --from emcd-projects emcdproj
```

Or, install via [pipx](https://pipx.pypa.io/stable/how-to/install-pipx.html):

```sh
pipx install emcd-projects
```

### Method: Install Python Package

Install via [uv](https://github.com/astral-sh/uv/blob/main/README.md) `pip`
command:

```sh
uv pip install emcd-projects
```

Or, install via `pip`:

```sh
pip install emcd-projects
```

## Usage 💡

Generate a new project from this template with Copier and answer
the configuration prompts:

```sh
copier copy gh:emcd/python-project-common my-project
```

Before updating an existing generated project, commit a
checkpoint of your work, then follow the standard update in the
[template application guide](https://github.com/emcd/python-project-common/blob/master/documentation/applying-template-updates.md#readme-markdown-cutover).
The README format migration can discard hand-written sections
without reporting conflicts, so compare the new README and
documentation index against your checkpoint (for example with
`git show HEAD:README.rst`) and restore anything missing before
committing the update; the guide also covers rollback when an
update must be undone.

## Contribution 🤝

Contribution to this project is welcome! However, it must follow the [code of
conduct](https://emcd.github.io/documentation-common/v1/sphinx-html/common/conduct.html)
for the project.

Please file bug reports and feature requests in the [issue tracker](https://github.com/emcd/python-project-common/issues) or submit [pull
requests](https://github.com/emcd/python-project-common/pulls) to
improve the source code or documentation.

For development guidance and standards, please see the [development guide](https://emcd.github.io/python-project-common/stable/sphinx-html/contribution.html#development).

## Additional Indicia

[![GitHub last commit](https://img.shields.io/github/last-commit/emcd/python-project-common)](https://github.com/emcd/python-project-common)
[![Copier](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/copier-org/copier/master/img/badge/badge-grayscale-inverted-border-orange.json)](https://github.com/copier-org/copier)
[![Hatch](https://img.shields.io/badge/%F0%9F%A5%9A-Hatch-4051b5.svg)](https://github.com/pypa/hatch)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://github.com/pre-commit/pre-commit)
[![Pyright](https://microsoft.github.io/pyright/img/pyright_badge.svg)](https://microsoft.github.io/pyright)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![PyPI - Implementation](https://img.shields.io/pypi/implementation/emcd-projects)](https://pypi.org/project/emcd-projects/)
[![PyPI - Wheel](https://img.shields.io/pypi/wheel/emcd-projects)](https://pypi.org/project/emcd-projects/)

## Other Projects by This Author 🌟

* [agentmux](https://github.com/emcd/agentmux/) ([agentmux](https://crates.io/crates/agentmux/) on crates.io)

  📡 Provides **relays for inter-agent communication** and a single pane of glass for managing multiple agent harness sessions.
* [cistella](https://github.com/emcd/cistella/) ([cistella](https://crates.io/crates/cistella/) on crates.io)

  🧺 A **sandboxing application** which **isolates agent sessions** via various technologies.
* [documentation-common](https://github.com/emcd/documentation-common/)

  📖 Canonical shared documentation guides linked by fleet templates.
* [nb-mcp-server](https://github.com/emcd/nb-mcp-server/) ([nb-mcp-server](https://crates.io/crates/nb-mcp-server/) on crates.io)

  📓 An MCP server for `nb` notebooks offering **LLM-friendly note-taking**.
* [python-accretive](https://github.com/emcd/python-accretive/) ([accretive](https://pypi.org/project/accretive/) on PyPI)

  🌌 A Python library package which provides **accretive data structures** - collections which can grow but never shrink.
* [python-classcore](https://github.com/emcd/python-classcore/) ([classcore](https://pypi.org/project/classcore/) on PyPI)

  🏭 A Python library package which provides **foundational class factories and decorators** for providing classes with attributes immutability and concealment and other custom behaviors.
* [python-detextive](https://github.com/emcd/python-detextive/) ([detextive](https://pypi.org/project/detextive/) on PyPI)

  🕵️ A Python library which provides consolidated text detection capabilities for reliable content analysis. Offers MIME type detection, character set detection, and line separator processing.
* [python-dynadoc](https://github.com/emcd/python-dynadoc/) ([dynadoc](https://pypi.org/project/dynadoc/) on PyPI)

  📝 A Python library package which bridges the gap between **rich annotations** and **automatic documentation generation** with configurable renderers and support for reusable fragments.
* [python-falsifier](https://github.com/emcd/python-falsifier/) ([falsifier](https://pypi.org/project/falsifier/) on PyPI)

  🎭 A very simple Python library package which provides a **base class for falsey objects** - objects that evaluate to `False` in boolean contexts.
* [python-frigid](https://github.com/emcd/python-frigid/) ([frigid](https://pypi.org/project/frigid/) on PyPI)

  🔒 A Python library package which provides **immutable data structures** - collections which cannot be modified after creation.
* [python-ictr](https://github.com/emcd/python-ictr/) ([ictr](https://pypi.org/project/ictr/) on PyPI)

  🪶 **Non-Intrusive Debugging** - A Python library which provides flavored traces, configuration hierarchies, customized outputs, and ready-made recipes for logging and debug printing.
