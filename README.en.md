# init-design-reference v2

English | [한국어](README.md)

Without a visual reference, AI coding agents on Google Antigravity, Claude Code, or Cursor tend to repeat the same dark cards and cramped spacing. `init-design-reference` v2 is a brief-first design harness that anchors direction in live visual references and pure style tiles before coding, then locks consistency across screens through design tokens and objective checks.

---

## 1. What This Skill Actually Does

Two lines of text will not make a coding agent invent agency-grade artwork or intricate 3D scenes from scratch. Through repeated evaluations, text-only prompts left too many visual variables open, allowing default layouts to creep back in.

v2 splits the job into two clear parts.

1. **Raise the Quality Ceiling with Visual References**
   At the start of a project, the agent asks for 1-3 live screenshots or URLs first. It deconstructs surface luminance, whitespace ratios, scale contrast, notation tone, and density without copying brand assets, and bridges any missing visual dimensions through a short adaptive grill when no references are available.

2. **Lock the Quality Floor and Consistency with a Harness**
   Agreed rules live in `.design/BRIEF.md` and `.design/tokens/*.json` so styles stay consistent as pages grow, while deterministic scripts catch hardcoded hex colors, broken mobile viewports, and accessibility mistakes.

v1's 5 dark presets, 45KB of copied component recipes, and 17 style-opinion warnings caused competing constraints that pushed different domains toward one look. v2 removes those presets and style-policing rules, leaving 4 clear stages.

---

## 2. 4-Stage Workflow

1. **Stage 0: Reference-First Intake**
   The agent inspects `package.json`, global CSS, and existing tokens first, then asks on Turn 1 for your goal alongside 1-3 live site screenshots or URLs, offering instant exits to search tools or natural-language gap-filling if none are on hand. For reference-driven runs, it also maps any asset gap such as missing photography or 3D models.

2. **Stage 0.5: Pure Style Tiles**
   Drawing throwaway mini landing pages during comparison invites agents to copy-paste rough SVGs straight into Stage 1. Instead, `.design/style-tiles/tiles.html` stays under 180 lines and shows only surface swatches, full-scale typography samples, button and ledger specimens, and abstract layout proportion diagrams until you pick a direction.

3. **Stage 1: Spec Lock and Build**
   Once you approve a direction, the agent fills all 7 sections of `.design/BRIEF.md`, defines 3 concrete `Craft Escalation Spec` implementation details beyond the style tile, updates `.design/tokens/*.json` with web font CDN imports, validates zero `[TBD]` entries with `adapter.py --verify-spec`, and builds the full UI without recycling tile markup.

4. **Stage 2: Objective Verification and Review**
   The agent runs `lint_ui.py` for hardcoded hex and accessibility errors, captures `1440px` desktop and `375px` mobile views via `capture_ui.py` to verify rendered contrast, touch target size, and horizontal overflow, and checks visual craft against the 6-item `REVIEW_CHECKLIST.md`.

---

## 3. Measured Proof from Evaluation Runs

Both comparisons below built an independent architecture and design exhibition archive in pure HTML, CSS, and JS under the same prompt.

### 1) Stage 0.5 Pure Style Tiles Calibration

Three contrasting directions—including a strictly achromatic option—comparing surface polarity, typography scale, notation tone, and spatial proportions before writing app code.

![Stage 0.5 Pure Style Tiles](assets/style_tiles_v2.png)

### 2) Baseline vs Reference-Driven v2 Output

The right capture came from feeding two live references on Stage 0 Turn 1—[the-cradle.de](https://www.the-cradle.de/?ref=minimal.gallery) for whitespace pacing and restrained surfaces, plus [recent.design Pop-Up Room Book](https://recent.design/i/b0bab4i-pop-up-room-book) for interactive 3D folding motion—and confirming the achromatic Option C style tile with generous negative space.

| Without Skill: `arch-baseline` | Reference-Driven v2: `arch-v2-ref` |
|:---:|:---:|
| ![Baseline Output](assets/ab_baseline.png) | ![Track 1 v2 Output](assets/ab_v2_ref.png) |

Direct measurements run on the final outputs:

* **`arch-baseline`**: `lint_ui.py` failed with `11` hardcoded-hex errors in `:root`. `capture_ui.py` failed with `3` UX errors—a `20.2px` back-to-top link below WCAG `24px` height and `454px` horizontal overflow inside the `375px` mobile viewport.
* **`arch-v2-ref`**: Passed `adapter.py --verify-spec`, reported `0` errors and `0` warnings in `lint_ui.py`, and achieved `PASSED` in `capture_ui.py` across `175` desktop checks and `170` mobile checks. Rather than cloning tile snippets, the build spans `93.8 KB` of modular JS covering a `preserve-3d` folding pavilion stage in `folio-3d.js`, data-driven plan and section SVG drawing generation in `blueprint-renderer.js`, an open ledger list, and a native `<dialog>` exhibition dossier.

---

## 4. Supported Stacks & `.design/` Layout

### Frameworks & Generated Bridges
* **Frameworks**: React / Next.js, Vue / Nuxt, Svelte / SvelteKit, and Vanilla CSS, with Vite handled as a bundler.
* **Bridges**: Tailwind v4 `@theme` CSS in `theme.css`, Tailwind v3 `tailwind.preset.js` plus `tokens.css`, or `:root` custom properties in `tokens.css`.

### Directory Layout
```text
.design/
  BRIEF.md              # Visual grammar, ASCII wireframe, craft spec, and anti-goals
  style-tiles/          # Stage 0.5 pure HTML style tiles & desktop captures (.png gitignored)
  tokens/               # colors, typography, spacing, radii, shadows, motion + CSS bridges
  screenshots/audit/    # 1440px/375px captures and ux_audit_receipt.json
```

### Spec Hard-Guard & Objective Linter
```console
$ python scripts/adapter.py --verify-spec
[HARD-GUARD PASS] BRIEF.md and tokens in '.design' are complete and valid.

$ python scripts/lint_ui.py src/
Scan complete: 12 files inspected. Findings: 0 errors (blocking), 0 warnings.
```

---

## 5. Installation, Upgrade & CLI Usage

### Fresh Install
```powershell
# Windows PowerShell
irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1 | iex

# macOS / Linux Bash
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash
```

### Upgrading from v1 to v2
```powershell
# Windows PowerShell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1))) -Force

# macOS / Linux Bash
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash -s -- --force
```

> `--preset`, `--dials`, `DESIGN.md`, `templates/patterns/`, and `scripts/sync_figma.py` were removed in v2.

### Optional Playwright Setup
```powershell
python -m pip install playwright
python -m playwright install chromium
```

Without Playwright, passing `--allow-missing` exits cleanly and prints the local HTML path to open directly in a browser.

### Core CLI Commands
```powershell
# Scaffold .design/BRIEF.md, neutral tokens, and CSS/Tailwind bridges
python scripts/adapter.py [--app apps/web] [--css src/styles/main.css]

# Regenerate bridges after token edits and verify BRIEF completeness
python scripts/adapter.py --bridge-only
python scripts/adapter.py --verify-spec

# Capture local Stage 0.5 pure style tiles without a dev server
python scripts/capture_ui.py --html .design/style-tiles/tiles.html --desktop-only --skip-audit --allow-missing

# Run Stage 2 objective lint and live DOM UX audit
python scripts/lint_ui.py src/
python scripts/capture_ui.py [--with-folds]
```

---

## 6. Optional Companion Skills & MCPs

Reference search, modern web API guides, and 3D or icon tooling stay outside `init-design-reference` core. Connect only the companion skills or MCPs your workflow needs:

* **Visual Reference Search**: Connect [Lazyweb](https://www.lazyweb.com) via [LazywebHQ/lazyweb-skill](https://github.com/LazywebHQ/lazyweb-skill) or attach live screenshots to extract layout, spacing, and typography grammar in Stage 0 Track 1.
* **Modern Web Platform APIs**: Pair with [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance) during Stage 1 to apply modern native browser APIs such as `<dialog>`, Popover API, Container Queries, scroll-driven animations, and Baseline fallbacks without adding framework weight.
* **3D Assets & Blender**: Use [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) to search Poly Haven CC0, Sketchfab, and Poly Pizza, then export web-compressed `.glb` assets logged in `.design/ASSETS.md`.
* **Open-Source Vector Icons**: Use [better-auth/better-icons](https://github.com/better-auth/better-icons) or an [Iconify](https://iconify.design) MCP server.
* **Motion & Media**: Pair with [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill) and LottieFiles Creator MCP, or use `GSAP`, `Lenis`, or `Motion`.

---

## License & Credits

* Released under the [MIT License](LICENSE).
* Full attribution and license texts live in [NOTICE.md](NOTICE.md), including Paul Bakaus (`pbakaus/impeccable`), Addy Osmani (`addyosmani/web-quality-skills`), Vercel (`vercel-labs/web-interface-guidelines`), plugin87 (`plugin87/ux-ui-agent-skills`), Emil Kowalski (`emilkowalski/skills`), Elaya Design (`elayadesign/ai-design-skills`), Damir Sokolovsky (`heydamir/unslop`), Google Gemini ([google-gemini/demolab](https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design) `gemini-frontend-design`, Apache-2.0), Anthropic (`frontend-design`), and Microsoft Playwright.
