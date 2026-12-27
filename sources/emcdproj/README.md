# emcd-projects

[![Package Version](https://img.shields.io/pypi/v/emcd-projects)](https://pypi.org/project/emcd-projects/)
[![PyPI - Status](https://img.shields.io/pypi/status/emcd-projects)](https://pypi.org/project/emcd-projects/)
[![Tests Status](https://github.com/emcd/python-project-common/actions/workflows/tester.yaml/badge.svg?branch=master&event=push)](https://github.com/emcd/python-project-common/actions/workflows/tester.yaml)
[![Code Coverage Percentage](https://emcd.github.io/python-project-common/coverage.svg)](https://github.com/emcd/python-project-common/actions/workflows/tester.yaml)
[![Project License](https://img.shields.io/github/license/emcd/python-project-common)](https://github.com/emcd/python-project-common/blob/master/LICENSE.txt)
[![Python Versions](https://img.shields.io/pypi/pyversions/emcd-projects)](https://pypi.org/project/emcd-projects/)

🐍 Administration utilities for managing projects built from the
[emcd/python-project-common](https://github.com/emcd/python-project-common)
Copier template.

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

## Features

🌐 **Static Website Maintenance**

- Generates badges/shields based on test coverage.
- Maintains index of versioned documentation and coverage reports.
- No need for Codecov, ReadTheDocs, etc...; static site can be hosted
  anywhere which can deploy from a Git repo branch (GitHub Pages, etc...).

## [More Flair](https://www.imdb.com/title/tt0151804/characters/nm0431918)

[![GitHub last commit](https://img.shields.io/github/last-commit/emcd/python-project-common)](https://github.com/emcd/python-project-common)
[![Copier](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/copier-org/copier/master/img/badge/badge-grayscale-inverted-border-orange.json)](https://github.com/copier-org/copier)
[![Hatch](https://img.shields.io/badge/%F0%9F%A5%9A-Hatch-4051b5.svg)](https://github.com/pypa/hatch)
[![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit)](https://github.com/pre-commit/pre-commit)
[![Pyright](https://microsoft.github.io/pyright/img/pyright_badge.svg)](https://microsoft.github.io/pyright)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![PyPI - Implementation](https://img.shields.io/pypi/implementation/emcd-projects)](https://pypi.org/project/emcd-projects/)
[![PyPI - Wheel](https://img.shields.io/pypi/wheel/emcd-projects)](https://pypi.org/project/emcd-projects/)

## Architecture

The `emcdproj` package provides maintenance tooling for projects generated
from the `python-project-common` Copier template. It is one component of a
larger repository that also contains the template itself, reusable GitHub
Actions workflows, and shared documentation.

### Package Modules

```text
emcdproj/
├── __/                      # Centralized import hub
│   ├── __init__.py          # Re-exports core utilities
│   ├── imports.py           # External library imports
│   └── nomina.py            # emcd-projects-specific naming constants
├── __init__.py              # Package entry point and version
├── __main__.py              # CLI entry point for `python -m emcdproj`
├── cli.py                   # Command-line interface implementation
├── exceptions.py            # Package exception hierarchy
├── filesystem.py            # File system operations
├── interfaces.py            # Common interface definitions
├── website.py               # Static website generation and maintenance
└── _typedecls/              # Type declaration stubs
```

Modules generally use the standard `__` import pattern for external
dependencies, with exceptions for entry points (`__main__.py`) and
subsystems with direct import requirements.

### Key Subsystem Contracts

**Static Site Publisher** (`website.py`)

Generates and maintains a static documentation site with versioned content,
coverage badges, and stable/development aliases. Legacy publisher: the
documenter workflow now invokes `doxite update` instead (see below),
and this module is frozen pending package dissolution.

**Integration with Reusable Workflows**

The `xrepo--documenter` workflow invokes `doxite update` as part
of documentation publication. The `xrepo--reporter` workflow produces
coverage artifacts consumed by the site publisher.
