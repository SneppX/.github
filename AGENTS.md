# .github — Agent Guide

## Purpose
This repository holds SneppX organization-wide community health files, issue templates, the organization profile, and the workflows that validate them.

## Contents
- `profile/README.md` — Organization landing page displayed on github.com/SneppX
- `ISSUE_TEMPLATE/` — Structured GitHub issue forms (bug_report, feature_request, docs, question)
- `.github/workflows/` — Workflows that run only in this repository: lint, tests, secret-scan, license-check, stale, welcome, sneppx-audit
- `tools/sneppx_audit.py` — Cross-repository audit tool used by `sneppx-audit.yml`
- Community health standards: `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `SPONSORING.md`

## Testing & Validation
Tests validate YAML syntax, workflow structure, template shapes, and markdown links:
```powershell
python -m pytest tests/ -q -p no:cacheprovider
```
The same suite runs in CI through `tests.yml`.

## Commit Conventions
Follow Conventional Commits: `<type>(<scope>): <description>` with types `feat`, `fix`, `docs`, `chore`, `test`, `refactor`, `ci`, `style`.

## Policy Constraints
- Do NOT add build or deployment pipelines to this repository.
- Workflows here cover community hygiene, repository validation, and the organization audit only.
- Ordinary workflows are NOT inherited by other repositories. Only community-health files are. To share a workflow, expose it with `workflow_call` and call it from each project.
- Keep every action pinned to a full commit SHA, set `persist-credentials: false` on checkout, and keep token permissions minimal.
- `welcome.yml` uses `pull_request_target`; it must never check out or execute pull request code.
