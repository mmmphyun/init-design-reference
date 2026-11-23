# Contributing Guide

[한국어](CONTRIBUTING.md) | English

Thank you for contributing to `init-design-reference`. Keep changes small, focused, and aligned with the principles below.

## 1. Where You Can Help

- **Objective Accessibility & UX Checks**: Propose concrete WCAG or web accessibility checks for `scripts/lint_ui.py` or `scripts/capture_ui.py`. Do not add subjective aesthetic or taste-policing warnings.
- **Framework & Style Engine Detection**: Extend `detect_project_context` in `scripts/adapter.py` to support additional frameworks (Astro, SolidStart, Remix) or style tools.
- **Token Bridge Compatibility**: Improve CSS variable, Tailwind v4 `@theme`, or Tailwind v3 preset generation in `generate_css_bridges`.
- **Platform & Agent Fixes**: Fix path handling, shell, or runtime issues across Windows, macOS, Linux, or agent clients (Antigravity, Claude Code, Cursor).

## 2. Core Principles

Verify these three rules before opening a pull request:

1. **Keep Templates Out of Scripts**: Never hardcode HTML, CSS, Markdown templates, or specific font names inside Python scripts. All templates live under `templates/`.
2. **Stay Lightweight**: Keep dependencies minimal. Do not introduce heavy bundlers, runtime network downloads, or speculative abstractions.
3. **Preserve Idempotency**: Never overwrite an existing `.design/BRIEF.md` or user-edited token file unless `--force` is passed.

## 3. Local Verification

Run the integrity suite used by CI before submitting changes:

```powershell
python scripts/verify_repo.py
```

It checks:
1. Python syntax compilation across all scripts
2. v2 layout, valid JSON under `templates/tokens/`, and absence of removed v1 files
3. Template-script decoupling
4. Scaffolding, `BRIEF.md` placeholder hard-guard, idempotency, and `--force` behavior
5. CSS/Tailwind bridge outputs, monorepo path resolution, and `lint_ui.py` / `capture_ui.py` contracts

## 4. Pull Request Guidelines

- Keep commit messages concise (for example, `feat(adapter): add Astro detection`).
- Describe what changed, why it changed, and confirm `python scripts/verify_repo.py` passes locally.
