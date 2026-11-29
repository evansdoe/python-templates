# AGENTS.md: {{ cookiecutter.__workspace_slug }}

{{ cookiecutter.workspace_description }}

A uv workspace. Each project is a member under `projects/` with its own
`pyproject.toml`; shared tooling (ruff{% if cookiecutter.type_checker != "none" %}, {{ cookiecutter.type_checker }}{% endif %}, poe) is configured here at
the root. Run every command from this folder.

## Commands

```bash
uv sync --all-packages --all-groups                # install everything
uv run poe check                                   # format check, lint{% if cookiecutter.type_checker != "none" %}, types{% endif %}
uv run poe test                                    # all tests
uv run --package <member> pytest projects/<member> # one member's tests
uv run poe fmt && uv run poe lint                  # apply formatting and lint fixes
```

`uv run poe check` and `uv run poe test` must pass before every commit.

## Working in a member

- Read `projects/<member>/AGENTS.md` first; it overrides this file there.
- Its `docs/PLAN.md` holds the concerns, the decisions log and the open
  questions; its `docs/design/package-map.md` holds the approved sub-packages.
- Its `tests/test_architecture.py` enforces the package map. When it fails,
  move the code; do not loosen the contract.
- Before adding a module, class or sub-package, read
  `.github/skills/python-design/SKILL.md`.
{% if cookiecutter.include_architecture_docs == "yes" %}- After an architecture-affecting change in a member, run
  `.github/skills/document-executive-architecture/SKILL.md` and
  `.github/skills/document-engineering-architecture/SKILL.md` for that member
  before the pull request is ready. Edit `projects/<member>/docs/architecture/`
  only through these skills.
{% endif %}- Design decisions belong to the project owner. Propose, wait for approval,
  then record the decision in the member's `docs/PLAN.md`. When nobody can
  approve, follow `.github/skills/dev-workflow/references/pace.md`.
- To depend on another member, declare the edge in the importing member:
  `dependencies = ["ledger"]` plus `[tool.uv.sources]` with
  `ledger = { workspace = true }`, then `uv lock`. Import the package root
  only; import-linter cannot forbid submodules of an external package, so
  record that rule in the member's `docs/PLAN.md`.

## Adding a member

```bash
cruft create <python-workspace-member template> --output-dir projects/
uv sync --all-packages --all-groups
```

The `members = ["projects/*"]` glob picks it up. Do not add a `[tool.ruff]`
section to a member; it would replace the root configuration.

## Rules

- Every code change follows `.github/skills/dev-workflow/SKILL.md`: plan,
  test first, gates, one pull request. Use the terms in `docs/GLOSSARY.md`.
- One concern per branch; keep changes small enough to review in one sitting.
- No drive-by changes: mention what you noticed, do not fix it unasked.
- No secrets, credentials or personal data in code, tests, fixtures or docs.
- A pull request that changes a member's `src/` adds a line under
  `## [Unreleased]` in the root `CHANGELOG.md`, in the Keep a Changelog
  section that fits and starting with the member name.
{%- if cookiecutter.include_danger == "yes" %} Danger warns when
  it is missing.
{%- endif %}
