# init-design-reference (v2)

English | [한국어](README.md)

Without a visual reference, AI coding agents (Google Antigravity, Claude Code, Cursor, etc.) tend to repeat the same layouts and dark card styles. `init-design-reference` v2 establishes a project-specific direction through short structured questions and HTML style-tile comparisons, saves those decisions in `.design/BRIEF.md` and design tokens, and checks the built UI with an accessibility linter and headless screenshots.

---

## 1. What Changed in v2

v1 bundled 5 dark-biased presets, 3 numeric dials, 45KB of copied component recipes, and 17 taste-policing warnings. Conflicting rules caused agents to converge on one defensive look. v2 removes those presets and style-opinion checks, keeping a focused 4-stage flow:

1. **Stage 0 (Dual-Track Intake)**: Inspect existing `package.json`, global CSS, and tokens first. If the user supplies screenshots, URLs, or a visual reference MCP, extract abstract visual grammar and asset gaps; otherwise collect open design intent first and resolve missing visual dimensions across 2-3 adaptive turns.
2. **Stage 0.5 (Pure Style Tile Comparison)**: Build 2-3 pure style tiles (surface swatches, real-scale typography and notation samples, component specimens, and an abstract proportional schematic — never throwaway mini landing pages) in `.design/style-tiles/tiles.html`. Capture them via `capture_ui.py --html` and proceed only after the user picks one.
3. **Stage 1 (`.design/BRIEF.md` + Craft Escalation Build)**: Lock visual grammar, ASCII wireframe, anti-goals, and 3 concrete Stage 1 craft details (`Craft Escalation Spec`) inside `.design/BRIEF.md`, and inject chosen colors and web fonts into `.design/tokens/*.json`. Run `adapter.py --verify-spec` to ensure zero `[TBD]` placeholders remain, then build without copy-pasting tile HTML/SVGs.
4. **Stage 2 (Lint, Render Audit & Craft Review)**: Pass `lint_ui.py` (7 objective errors) and `capture_ui.py` (1440px/375px screenshots, touch target size, rendered contrast, horizontal overflow), then review captures against the 6-item `REVIEW_CHECKLIST.md`.

---

## 2. How It Works

### 1) Typical Agent Flow
1. The user describes the page or app, optionally attaching reference screenshots or URLs.
2. The agent deconstructs supplied references (or gathers open intent and fills missing dimensions in 2-3 turns), then renders 2-3 pure style tiles.
3. After the user picks a direction, the agent locks `.design/BRIEF.md` and `.design/tokens/*.json` and builds the full UI cleanly without recycling tile snippets.
4. The agent resolves issues flagged by `lint_ui.py`, `capture_ui.py`, and the 6-point checklist before delivering the final view.

### 2) Supported Frameworks & Style Engines
- **Frameworks**: React / Next.js, Vue / Nuxt, Svelte / SvelteKit, Vanilla CSS (Vite is handled as a bundler)
- **Generated Bridges**:
  - Tailwind v4: `theme.css` (`@theme` block)
  - Tailwind v3: `tailwind.preset.js` + `tokens.css`
  - Vanilla CSS / others: `:root` CSS custom properties in `tokens.css`

### 3) Token Switching Without Touching TSX
Updating values in `.design/tokens/colors.json` and running `adapter.py --bridge-only` updates rendered styling without changing component TSX files.

| Baseline (`assets/baseline.png`) | After Token Update (`assets/updated.png`) |
|:---:|:---:|
| ![Baseline](assets/baseline.png) | ![Updated](assets/updated.png) |
| `--surface`: `#12151c`<br>`--accent`: `#10b981` | `--surface`: `#171717`<br>`--accent`: `#f59e0b` |

> These test fixtures only demonstrate CSS-variable token swapping and are not recommended default themes.

### 4) Objective Static Linter (`scripts/lint_ui.py`)
Skips subjective style opinions and checks only hardcoded hex values plus objective accessibility/UX defects (7 `ERROR`, 2 `WARN`).

```console
$ python scripts/lint_ui.py src/
--- UI Lint Findings ---
[ERROR] src/Card.tsx:42 (hardcoded-hex)
       Hardcoded hex color detected. Use semantic tokens from .design/tokens/colors.json.
       Suggestion: Use semantic tokens from .design/tokens/colors.json: bg-background, bg-surface, bg-surface-secondary, text-foreground, text-text-secondary, text-muted
[ERROR] src/Card.tsx:58 (a11y-non-semantic-interactive)
       <div> with click handler lacks role, tabIndex, or keyboard handler.
```

### 5) Spec Hard-Guard (`--verify-spec`)
Checks that `.design/BRIEF.md` has all 7 required sections with no `[TBD]` placeholders left, and validates token JSON and hex formats.

```console
$ python scripts/adapter.py --verify-spec
[HARD-GUARD FAIL] .design/BRIEF.md still contains unresolved [TBD] placeholders.
```

---

## 3. Generated `.design/` Layout

```text
.design/
  BRIEF.md              # 7-section design brief (ASCII wireframe and anti-goals included)
  style-tiles/          # Stage 0.5 style tile HTML and desktop captures (.png gitignored)
  tokens/               # colors, typography, spacing, radii, shadows, motion + CSS/Tailwind bridges
  screenshots/audit/    # 1440px/375px captures and ux_audit_receipt.json
```

---

## 4. Installation, Upgrade & CLI Usage

### Fresh Install
```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1 | iex

# macOS / Linux (Bash)
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash
```

### Upgrading from v1 to v2
If the skill is already installed, pass the force flag to overwrite it:

```powershell
# Windows (PowerShell)
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1))) -Force

# macOS / Linux (Bash)
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash -s -- --force
```

> **v1 Breaking Changes**: `--preset`, `--dials`, `DESIGN.md`, `templates/patterns/`, and `scripts/sync_figma.py` have been removed in v2.

### Installing Playwright (Optional)
To enable style-tile PNG captures and DOM UX measurements, install both the Python package and Chromium binary:

```powershell
python -m pip install playwright
python -m playwright install chromium
```

Without Playwright, passing `--allow-missing` exits cleanly and prints the local HTML path so you can open tiles directly in a browser.

### Core CLI Commands
```powershell
# Scaffold .design/BRIEF.md, neutral tokens, and CSS/Tailwind bridges
python scripts/adapter.py [--app apps/web] [--css src/styles/main.css]

# Regenerate bridges after token edits and verify BRIEF completeness
python scripts/adapter.py --bridge-only
python scripts/adapter.py --verify-spec

# Capture local Stage 0.5 style tiles without a dev server
python scripts/capture_ui.py --html .design/style-tiles/tiles.html --desktop-only --skip-audit --allow-missing

# Run Stage 2 objective lint and live DOM UX audit
python scripts/lint_ui.py src/
python scripts/capture_ui.py
```

---

## 5. Optional Companion MCPs

Asset generation and 3D tooling stay outside `init-design-reference` core. Connect the MCPs you need in your agent host configuration:

- **Visual Reference Search**: `lazyweb` MCP or live production screenshots (used in Track 1 to extract abstract color, spacing, type, and density grammar).
- **3D Assets & Blender**: `ahujasid/mcp-for-blender` (Poly Haven CC0, Sketchfab, Poly Pizza search plus Blender control). Export web-compressed `.glb` models and log source/license in `.design/ASSETS.md`.
- **Open-Source Vector Icons**: `better-auth/better-icons` or Iconify MCP (200k+ vector icons).
- **Motion & Media**: `LottieFiles MCP` (`.dotLottie` assets), paired optionally with `GSAP`, `Lenis`, or `Motion`.

---

## License & Credits

- Released under the [MIT License](LICENSE).
- Active verification checks and concepts build upon:
  - **Paul Bakaus** ([pbakaus/impeccable](https://github.com/pbakaus/impeccable), Apache 2.0) - Static detector structure and accessibility rules
  - **Addy Osmani** ([addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills), MIT) - WCAG contrast and semantic accessibility standards
  - **Vercel** ([vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines), MIT) - Objective web UX/a11y defect checks
  - **plugin87** ([plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills), MIT) - Rendered DOM target size, contrast checks, and `ux_audit_receipt.json`
  - **Anthropic** (`frontend-design`) - Brief intake interview and single focal element principle
  - **Microsoft Playwright** (Apache 2.0) - Headless Chromium capture engine

See [NOTICE.md](NOTICE.md) for full license texts.
