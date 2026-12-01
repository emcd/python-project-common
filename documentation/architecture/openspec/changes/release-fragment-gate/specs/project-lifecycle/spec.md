## MODIFIED Requirements

### Requirement: Release Automation
The template SHALL provide a release workflow that builds distributions and
conditionally publishes them. Publication behavior depends on template
configuration, tag/package version alignment, and towncrier fragment
presence on version-tag pushes to publication-enabled projects.

#### Scenario: Tag-triggered release with publication enabled
- **WHEN** `enable_publication` is true, a version tag matching the
  package version is pushed, and the towncrier directory holds at least
  one `*.rst` fragment
- **THEN** the release workflow builds wheel and sdist distributions,
  publishes to PyPI via trusted publishing, creates a GitHub release with
  attestations, and generates release notes from changelog fragments

#### Scenario: Tag-triggered release with publication disabled
- **WHEN** `enable_publication` is false and a version tag is pushed
- **THEN** the release workflow builds distributions and runs quality gates
  but does not publish to PyPI or create a GitHub release

#### Scenario: Version mismatch safety gate
- **WHEN** a tag version does not match the built package version
- **THEN** the release workflow skips PyPI and GitHub release publication

#### Scenario: Missing-fragment safety gate
- **WHEN** `enable_publication` is true, a version tag matching the
  package version is pushed, and the towncrier directory holds no `*.rst`
  fragments
- **THEN** the release workflow withholds the publication-branch update,
  Pages deploy, PyPI publication, GitHub release creation, and
  attestations, while the otherwise-eligible build, test, and report jobs
  complete and the run does not fail from the gate

#### Scenario: Prerelease handling
- **WHEN** `enable_publication` is true, a matching prerelease tag (alpha,
  beta, rc) is pushed, and release creation is eligible
- **THEN** the release workflow marks the GitHub release as prerelease and
  sets `--latest=false`

#### Scenario: Release security
- **WHEN** a release is published
- **THEN** the workflow uses OIDC trusted publishing (no stored API keys),
  generates artifact attestations, and produces SHA256 integrity checksums
