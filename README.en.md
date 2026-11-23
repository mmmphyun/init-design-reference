# init-design-reference (v2)

English | [한국어](README.md)

A **Brief-First** design engineering skill for AI coding agents (Google Antigravity, Claude Code, Cursor, etc.). Instead of falling back to static templates or aesthetic presets, it captures project-specific visual intent through a **4-Axis Structured Grill** and **HTML Style Tile Comparison**, persists decisions in `.design/BRIEF.md`, and verifies output with **objective accessibility linting** and **headless DOM UX auditing**.

---

## 1. What Changed in v2 (Brief-First & Zero Static Bias)

v2 removes the 5 dark-biased presets, 3-dial numbers, 45KB copied component recipes, and 17 aesthetic-opinion lint warnings, leaving a focused 4-stage pipeline:

1. **Stage 0 (Structured Grill)**: Inspect existing project assets first, then ask 1-2 observable questions per turn (max 3-4 turns) across 4 axes (context & 3-second task, composition & density, polarity/materiality/typography, signature focal element & 3 anti-goals).
2. **Stage 0.5 (HTML Style Tiles)**: Before writing app UI code, generate 2-3 contrasting options in `.design/style-tiles/tiles.html`, capture them via `capture_ui.py --html`, and wait for visual selection/approval.
3. **Stage 1 (`.design/BRIEF.md` + Integrated Build)**: Commit decisions into the 7 mandatory sections of `.design/BRIEF.md`, validate zero `[TBD]` placeholders via `adapter.py --verify-spec`, and implement layout and semantic tokens together.
4. **Stage 2 (Objective Lint & DOM UX Audit)**: Pass `lint_ui.py` (7 objective `ERROR` checks) and `capture_ui.py` (1440px/375px screenshots + WCAG target size, rendered contrast, overflow receipt), then review against the 5 Brief Alignment questions in `REVIEW_CHECKLIST.md`.

---

## 2. Engineering Proof

### ① Zero-Diff Token Reverse-Traceability (Next.js 15 App Router)
Updating `.design/tokens/colors.json` and running `adapter.py --bridge-only` updates live rendering with 0 changes to component TSX.

| Baseline Rendering (`assets/baseline.png`) | Updated Token Rendering (`assets/updated.png`) |
|:---:|:---:|
| ![Baseline](assets/baseline.png) | ![Updated](assets/updated.png) |
| `--surface`: `#12151c`<br>`--accent`: `#10b981` | `--surface`: `#171717`<br>`--accent`: `#f59e0b` |

> **Note**: These fixtures strictly demonstrate CSS variable token switching and are not aesthetic recommendations.

---

### ② Objective Static Linter (`scripts/lint_ui.py`)
Drops subjective taste warnings and checks hardcoded hex values plus objective accessibility/UX defects (7 `ERROR`, 2 `WARN`).

```console
$ python scripts/lint_ui.py src/
--- UI Lint Findings ---
[ERROR] src/Card.tsx:42 (hardcoded-hex)
       Hardcoded hex color detected. Use semantic tokens from .design/tokens/colors.json.
       Suggestion: Use semantic tokens from .design/tokens/colors.json: bg-background, bg-surface, bg-surface-secondary, text-foreground, text-text-secondary, text-muted
[ERROR] src/Card.tsx:58 (a11y-non-semantic-interactive)
       <div> with click handler lacks role, tabIndex, or keyboard handler.
```

---

### ③ BRIEF.md Specification Hard-Guard (`--verify-spec`)
Blocks progress if `.design/BRIEF.md` is missing any of the 7 sections, leaves any `[TBD]`, or contains invalid token JSON/hex values.

```console
$ python scripts/adapter.py --verify-spec
[HARD-GUARD FAIL] .design/BRIEF.md still contains unresolved [TBD] placeholders.
```

---

## 3. Directory Layout (`.design/`)

```text
.design/
  BRIEF.md              # 7-section design brief SSOT (wireframe, lineage, anti-goals)
  style-tiles/          # Gate 0.5 contrasting style tile HTML & captures (.png gitignored)
  tokens/               # colors, typography, spacing, radii, shadows, motion + runtime bridges
  screenshots/audit/    # 1440px/375px captures + ux_audit_receipt.json
```

---

## 4. Installation & CLI Usage

### Global Skill Installation
```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1 | iex

# macOS / Linux (Bash)
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash
```

### Core Commands
```powershell
# Scaffold .design/BRIEF.md, neutral tokens, and CSS/Tailwind bridges
python scripts/adapter.py [--app apps/web] [--css src/styles/main.css]

# Regenerate bridges after token edits and verify BRIEF completeness
python scripts/adapter.py --bridge-only
python scripts/adapter.py --verify-spec

# Capture local Stage 0.5 style tiles without a dev server
python scripts/capture_ui.py --html .design/style-tiles/tiles.html --desktop-only --skip-audit --allow-missing

# Run Stage 2 objective lint and DOM UX audit on running app
python scripts/lint_ui.py src/
python scripts/capture_ui.py
```

---

## 5. Optional Companion MCPs

External asset tools stay decoupled from `init-design-reference` core and are composed via host MCP configuration:

- **3D Assets & Blender Authoring**: `ahujasid/mcp-for-blender` (Poly Haven CC0, Sketchfab, Poly Pizza). Export web-compressed `.glb` models and log source/license in `.design/ASSETS.md`.
- **Open-Source Vector Icons**: `better-auth/better-icons` or Iconify MCP (200k+ open-source SVGs).
- **Motion & Media**: `LottieFiles MCP` (`.dotLottie` assets), paired optionally with `GSAP`, `Lenis`, or `Motion`.

---

## License & Credits

- Distributed under the [MIT License](LICENSE).
- Active verification rules and concepts are built upon:
  - **Paul Bakaus** ([pbakaus/impeccable](https://github.com/pbakaus/impeccable), Apache 2.0) - Static detector structure & accessibility rules
  - **Addy Osmani** ([addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills), MIT) - WCAG contrast & semantic accessibility contracts
  - **Vercel** ([vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines), MIT) - Objective web UX/a11y defect rules
  - **plugin87** ([plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills), MIT) - Rendered DOM target size, contrast measurement & `ux_audit_receipt.json`
  - **Anthropic** (`frontend-design`) - Brief intake interview & single focal element principle
  - **Microsoft Playwright** (Apache 2.0) - Headless Chromium capture engine

See [NOTICE.md](NOTICE.md) for full license notices.
