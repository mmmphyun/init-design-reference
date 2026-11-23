---
name: init-design-reference
description: Captures project-specific visual intent via structured grilling and lightweight HTML style tiles, saves a unified .design/BRIEF.md and token architecture, and verifies objective accessibility and visual alignment.
---

# Brief-First UI Design Reference Framework (v2)

Establishes a project-specific design direction through structured grilling and visual style-tile calibration before writing application code, persists that direction in `.design/BRIEF.md` and `.design/tokens/*.json`, and verifies objective quality with deterministic linting and headless capture.

- **Supported Stacks**: React / Next.js, Vue / Nuxt, Svelte / SvelteKit, Vanilla CSS (Tailwind v4 `theme.css`, Tailwind v3 `tailwind.preset.js`, or `:root` `tokens.css`). Vite is treated as a build tool, not a framework.
- **Zero Static Taste Presets**: Never impose fixed dark/B2B palettes, typography stacks, or copied component templates across domains.

## Directory Layout (`.design/`)

```text
.design/
  BRIEF.md              # Single source of truth for agreed composition, lineage, and anti-goals
  style-tiles/          # Gate 0.5 HTML style tile proposals & desktop captures (.png gitignored)
  tokens/               # colors, typography, spacing, radii, shadows, motion + CSS/Tailwind bridges
  screenshots/audit/    # Desktop (1440px) & mobile (375px) captures + ux_audit_receipt.json
```

---

## 4-Stage Execution Pipeline

### Stage 0: Structured Grill (Existing Assets First)
1. **Inspect Existing Project First**:
   - Read `package.json`, `tailwind.config.*`, global CSS, and representative screens.
   - In workspace monorepos (`apps/*`) or multi-CSS setups, clarify the target app (`--app`) and CSS entrypoint (`--css`).
   - If existing brand colors, fonts, or CSS custom properties exist, extract and preserve them as the baseline rather than overwriting them.
2. **4-Axis Observable Grill (Max 3-4 Turns, 1-2 Questions/Turn)**:
   - Do not use abstract adjectives ("modern", "clean", "minimal"). Ask concrete questions across these 4 axes only for unresolved decisions:
     1. **Context & 3-Second Task**: Target users, viewing environment/lighting, primary viewport, and the single task completed in 3 seconds.
     2. **Composition & Density**: Navigation shell (left rail, top bar, or single narrative stream), content width (`w-full` vs `max-w-*`), and visual rhythm.
     3. **Polarity, Materiality & Type**: Light vs dark vs warm paper polarity, boundary separation (whitespace vs 1px borders vs surface tint contrast), corner radius geometry (`0px` sharp vs `4-6px` crisp vs `12px+` rounded), and Display/Sans/Mono character.
     4. **Signature & Anti-Goals**: One dominant focal element (>= 50% visual weight) and 3 domain-specific clichés to exclude.
   - **Strict Lock**: Do not run `adapter.py` or write app UI code before Stage 0.5 approval.

### Stage 0.5: Style Tiles Calibration & Approval Gate
1. Create `.design/style-tiles/tiles.html` (self-contained, <= 280 lines) rendering **2-3 contrasting options** derived from Stage 0.
   - Vary **spatial composition, negative space, and element placement** (not just accent colors or radii), using real web font CDNs and full-scale typographic hierarchy (display headline >= 40px against body 13-15px; never compress 3 options into cramped wireframe strips).
   - **Chromatic Restraint**: Keep >= 90% of UI surfaces neutral; include **at least 1 strictly achromatic option** (zero chromatic accents — luminance, scale, whitespace, and inverse contrast only). In accented options, restrict the accent hue to **at most 1 functional role** (e.g., active indicator or primary CTA), avoiding LLM dark-mode clichés (terracotta+charcoal, slate-navy+cyan, dark+gold).
   - **Domain Authenticity**: Never inject developer HUD decorations (`//`, `[TAG]`, `FIG.00`, `SEC-01`, terminal chrome) or empty dashed `<rect>` wireframe boxes unless the user's domain is explicitly developer/CAD tooling.
2. Capture the tiles without needing a dev server:
   ```powershell
   python scripts/capture_ui.py --html .design/style-tiles/tiles.html --desktop-only --skip-audit --allow-missing
   ```
3. **Self-Visual-Critique (Mandatory 1-Pass Check)**: Open `tiles_1440.png` directly before showing the user. Check whether the tiles read like real production sites in the target domain rather than developer dashboards, wireframes, or accent-cliché clones. If any option fails, revise `tiles.html` and re-capture once.
4. Present `tiles_1440.png` (or the local `tiles.html` path if Playwright is unavailable) and a brief summary. Proceed only after explicit user selection/approval.

### Stage 1: Spec Commit & Integrated Build
1. Scaffold `.design/` and resolve CSS integration:
   ```powershell
   python scripts/adapter.py [--app <dir>] [--css <path>]
   ```
2. Complete `.design/BRIEF.md` across all 7 required sections (zero `[TBD]` placeholders; include a >= 5-line ASCII wireframe in Section 3) and inject chosen tile colors, **web font CDN imports** (unless offline constraints prohibit external CDNs), spacing, radii, and shadows into `.design/tokens/*.json`.
3. Regenerate bridges and run the specification hard-guard:
   ```powershell
   python scripts/adapter.py --bridge-only
   python scripts/adapter.py --verify-spec
   ```
4. Ensure `@import "<rel>/.design/tokens/theme.css";` (Tailwind v4) or `tokens.css` sits at **Line 1** of the global CSS entrypoint.
5. Implement layout composition and semantic token styling (`bg-background`, `bg-surface`, `text-foreground`, `text-text-secondary`, `text-muted`, `bg-primary`, `border-border-default`) together directly from `BRIEF.md`:
   - Enforce semantic HTML landmarks and ARIA contracts; apply 4-state coverage (`Loading`, `Empty`, `Error`, `Populated`) **only** to async remote data views (never emit hidden 4-state DOM for static local views).
   - Restrict spatial motion to `transform`, `opacity`, `filter` (<= 350ms) and honor `@media (prefers-reduced-motion: reduce)`. Zero hardcoded hex colors.
   - Prefer connected external asset capabilities (below) over hand-drawn code SVGs for complex icons, 3D scenes, or botanical/photographic visuals.

## Optional External Capabilities (MCP Loose Binding)

Never assume a specific MCP is installed; use host-connected tools when available and fall back cleanly otherwise:

| Capability | Artifact & Attribution Contract | Compatible Examples | Fallback When Unconnected |
| :--- | :--- | :--- | :--- |
| **Vector Icons** | `public/assets/icons/` or clean SVG | `better-icons`, `iconify-mcp` | Installed icon package (`lucide`) or minimal geometric SVG |
| **3D / PBR Assets** | `public/assets/models/*.glb` (web-compressed) + `.design/ASSETS.md` source/license | `mcp-for-blender` (Poly Haven, Sketchfab, Poly Pizza) | 2D photos, typography, or layered UI (no hand-coded SVG 3D) |
| **Motion / Media** | `public/assets/media/` + `prefers-reduced-motion` | `LottieFiles MCP`, stock/user media | CSS GPU (`transform`, `opacity`) or `GSAP` / `Lenis` / `Motion` |
| **Visual References** | Brief inspiration & layout cues | `lazyweb` MCP, user screenshots | Real-domain typographic & spatial conventions |

### Stage 2: Objective Verification & Brief Alignment
1. **Objective Static Lint (Max 3 Self-Heal Passes)**:
   ```powershell
   python scripts/lint_ui.py src/
   ```
   Fix all blocking `[ERROR]` violations (hardcoded hex, naked `outline-none`, missing `alt`, `<div onClick>`, unlabeled icon buttons, paste-blocking, disabled zoom).
2. **Headless Capture & DOM UX Audit**:
   ```powershell
   python scripts/capture_ui.py
   ```
   Verify `ux_audit_receipt.json` is `PASSED` (target size >= 24x24px, rendered contrast >= 4.5:1 / 3.0:1, zero horizontal overflow at `1440px` and `375px`). Self-heal tokens or layout if `FAILED`.
3. **Visual Brief Alignment Review**:
   Inspect the captured `desktop_1440.png` and `mobile_375.png` against `templates/root/REVIEW_CHECKLIST.md` (5 Brief Alignment questions).
4. **Targeted Feedback Loop**:
   - Style changes (colors, spacing, fonts): update `.design/tokens/*.json`, run `python scripts/adapter.py --bridge-only`, and re-capture.
   - Structure/hierarchy changes: update component code and `.design/BRIEF.md` together, then re-verify.
