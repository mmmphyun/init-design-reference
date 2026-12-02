---
name: init-design-reference
description: Captures project-specific visual intent via visual reference deconstruction or open-intent structured grilling and pure HTML style tiles, saves a unified .design/BRIEF.md and token architecture, and verifies objective accessibility and craft alignment.
---

# Brief-First UI Design Reference Framework (v2)

Establishes a project-specific design direction through visual reference deconstruction (or open-intent natural language intake) and pure HTML style-tile calibration before writing application code, persists that grammar in `.design/BRIEF.md` and `.design/tokens/*.json`, and verifies objective quality and craft depth with deterministic linting and headless capture.

- **Supported Stacks**: React / Next.js, Vue / Nuxt, Svelte / SvelteKit, Vanilla CSS (Tailwind v4 `theme.css`, Tailwind v3 `tailwind.preset.js`, or `:root` `tokens.css`). Vite is treated as a build tool, not a framework.
- **Zero Static Taste Presets**: Never impose fixed dark/B2B palettes, typography stacks, or copied component templates across domains.

## Directory Layout (`.design/`)

```text
.design/
  BRIEF.md              # Single source of truth for agreed visual grammar, craft spec, and anti-goals
  style-tiles/          # Stage 0.5 pure HTML style tiles & desktop captures (.png gitignored)
  tokens/               # colors, typography, spacing, radii, shadows, motion + CSS/Tailwind bridges
  screenshots/audit/    # Desktop (1440px) & mobile (375px) captures + ux_audit_receipt.json
```

---

## 4-Stage Execution Pipeline

### Stage 0: Reference-First Intake & Adaptive Grill (Existing Assets First)
1. **Inspect Existing Project First**:
   - Read `package.json`, `tailwind.config.*`, global CSS, and representative screens.
   - In workspace monorepos (`apps/*`) or multi-CSS setups, clarify the target app (`--app`) and CSS entrypoint (`--css`).
   - If existing brand colors, fonts, or CSS custom properties exist, extract and preserve them as the baseline rather than overwriting them.
2. **Mandatory Turn 1 Intake (Always Ask for Visual References First — Never Hard-Block)**:
   - Unless the user already attached 1-3 visual references in their opening prompt, **always start Turn 1** by asking for two things (never open with an A/B/C quiz):
     1. **Service Goal, Desired Feel & Existing Assets**: Core purpose, visual impression or strict dislikes, and real assets on hand (photos, icons, 3D models, brand colors/fonts).
     2. **1-3 Production Visual References (Recommended)**: Live site screenshots, URLs, or product names for layout/type/whitespace grammar (identical photos or matching domain media are not required). Always offer two frictionless exits:
        - `"None — search and suggest references via connected tool (e.g., lazyweb)"`
        - `"None — proceed with natural-language 8-dimension gap-fill only"`
3. **Follow-Up Track (Based on Turn 1 Response)**:
   - **Track 1 — Visual Reference Provided or MCP-Fetched (Preferred)**:
     - Inspect 1-3 real production references directly.
     - **Deconstruct, Never Clone**: Extract abstract visual grammar only — surface luminance steps, whitespace ratio, vertical pacing, typographic scale, boundary method, notation/microcopy tone, interaction pattern, and **Asset Gap** (separate CSS/typography-achievable grammar from external photography/3D/icon assets the project lacks; decide explicitly whether image slots will use user/CC0 photos or be substituted with domain-specific diagrams, 3D geometry, or typography). Never copy brand text, logos, or layout 1:1.
     - Ask at most 1-2 targeted gap-fill turns for unresolved domain task, asset substitution, or anti-goals.
   - **Track 2 — Natural Language Fallback (8-Dimension Coverage Matrix + Propose-and-Refine, Max 2-3 Turns)**:
     - Map Turn 1 + existing code against all 8 dimensions needed to substitute for a visual reference:
       1. Context & 3-second task
       2. Aesthetic lineage & notation/microcopy tone
       3. Composition shell & vertical pacing/whitespace
       4. Polarity, materiality, boundary & chromatic restraint
       5. Typography hierarchy & scale ratio
       6. Focal visual substance & concrete craft details (not just a label)
       7. Interaction & progressive disclosure
       8. Asset strategy & 3 domain anti-goals
     - Skip already-decided dimensions. If Turn 1 was empty or used abstract adjectives ("modern", "clean"), translate into 2-3 real-world medium/service anchors. Ask concrete observable questions **only** for the 2-3 most consequential missing dimensions, and bundle concrete domain-specific proposals for the remaining secondary dimensions so the user only confirms or adjusts.
4. **Strict Lock**: Do not run `adapter.py` or write app UI code before Stage 0.5 approval.

### Stage 0.5: Pure Style Tiles Calibration & Approval Gate (Anti-Anchoring)
1. Create `.design/style-tiles/tiles.html` (self-contained, `<= 180 lines`) rendering **2-3 contrasting pure style tiles** — **NOT throwaway mini landing pages**. Each tile presents:
   - **Surface & Chromatic Restraint**: Neutral surfaces `>= 90%`; include **at least 1 strictly achromatic option** (zero chromatic accents — luminance, scale, whitespace, and inverse contrast only). In accented options, restrict accent hue to **at most 1 functional role** and avoid LLM clichés (warm beige+terracotta, dark slate+neon purple, terracotta+charcoal, dark+gold).
   - **Full-Scale Type & Notation Specimen**: Real web font CDNs with display headline `>= 40px`, body `14-15px`, and metadata formatted in the agreed notation tone (no unintended `//`, `[TAG]`, `FIG.00`, `SEC-01` HUD clutter unless the domain is developer/CAD tooling).
   - **Component Specimen & Proportional Layout Schematic**: Primary CTA, secondary control, sample list/table row, plus a compact **abstract region-ratio diagram** (labeled proportion blocks contrasting spatial layout — never draw rough hero artwork/SVGs that Stage 1 might copy-paste).
2. Capture the tiles without needing a dev server:
   ```powershell
   python scripts/capture_ui.py --html .design/style-tiles/tiles.html --desktop-only --skip-audit --allow-missing
   ```
3. **Self-Visual-Critique (Mandatory 1-Pass Check)**: Open `tiles_1440.png` directly before showing the user. Check whether options genuinely contrast surfaces, type scale, notation tone, and spatial schematic without HUD clutter or cliché palettes; revise once and re-capture if needed.
4. Present `tiles_1440.png` (or the local `tiles.html` path if Playwright is unavailable) and a brief summary. Proceed only after explicit user selection/approval.

### Stage 1: Spec Commit, Craft Escalation & Integrated Build
1. Scaffold `.design/` and resolve CSS integration:
   ```powershell
   python scripts/adapter.py [--app <dir>] [--css <path>]
   ```
2. Complete `.design/BRIEF.md` across all 7 required sections (zero `[TBD]` placeholders; `>= 5`-line ASCII wireframe in Section 3; explicit 3-item `Craft Escalation Spec` in Section 6) and inject chosen tile colors, **web font CDN imports** (unless offline constraints prohibit external CDNs), spacing, radii, and shadows into `.design/tokens/*.json`.
3. Regenerate bridges and run the specification hard-guard:
   ```powershell
   python scripts/adapter.py --bridge-only
   python scripts/adapter.py --verify-spec
   ```
4. Ensure `@import "<rel>/.design/tokens/theme.css";` (Tailwind v4) or `tokens.css` sits at **Line 1** of the global CSS entrypoint.
5. **Build with Zero Tile Recycling**: Never copy-paste markup, layout strips, or placeholder SVGs from `tiles.html`. Dedicate primary implementation effort (and dedicated data/renderer modules where appropriate) to delivering all 3 domain details in `BRIEF.md` Section 6 (`Craft Escalation Spec`) using semantic tokens (`bg-background`, `bg-surface`, `text-foreground`, `text-text-secondary`, `text-muted`, `bg-primary`, `border-border-default`):
   - Match opening screen to format: content/workspace views (dashboards, docs, news, tools) open directly into live content without a marketing hero banner; keep font families `<= 2` (use `font-variant-numeric: tabular-nums` instead of a 3rd monospace font for numbers/prices unless building a code/terminal tool) and avoid `< 13px` text above the fold.
   - Enforce semantic HTML landmarks and ARIA contracts; apply 4-state coverage (`Loading`, `Empty`, `Error`, `Populated`) **only** to async remote data views (never emit hidden 4-state DOM for static local views).
   - Restrict spatial motion to `transform`, `opacity`, `filter` (`<= 350ms`), avoid `transition: all` / `transition-all`, and honor `@media (prefers-reduced-motion: reduce)`. Zero hardcoded hex colors.
   - Prefer connected external asset capabilities (below) over hand-drawn code SVGs for complex icons, 3D scenes, or photographic visuals.

## Optional External Capabilities (MCP & Skill Loose Binding)

Never assume a specific MCP or companion skill is installed; use host-connected tools when available and fall back cleanly otherwise:

| Capability | Artifact & Attribution Contract | Compatible Examples | Fallback When Unconnected |
| :--- | :--- | :--- | :--- |
| **Visual References** | Abstract visual grammar in `.design/BRIEF.md` (never clone) | `lazyweb` MCP, user screenshots/URLs | Stage 0 Track 2 (Open Intent + 8-Dimension Gap-Fill) |
| **Modern Web APIs** | Native HTML/CSS/DOM standards + Baseline fallbacks | `modern-web-guidance` skill | Standard semantic HTML/CSS (`<dialog>`, `prefers-reduced-motion`) |
| **Custom Imagery** | Project-relative assets matching container aspect ratio + `.design/ASSETS.md` | Host `generate_image` / image-gen MCP, user media | Bespoke SVG/Canvas, typography, or Stage 0 Asset Gap substitution (never guess external URLs) |
| **Vector Icons** | `public/assets/icons/` or clean SVG | `better-icons`, `iconify-mcp` | Installed icon package (`lucide`) or minimal geometric SVG |
| **3D / PBR Assets** | `public/assets/models/*.glb` (web-compressed) + `.design/ASSETS.md` source/license | `mcp-for-blender` (Poly Haven, Sketchfab, Poly Pizza) | 2D photos, typography, or layered UI (no hand-coded SVG 3D) |
| **Motion / Media** | `public/assets/media/` + `prefers-reduced-motion` | `LottieFiles` skill/MCP, stock/user media | CSS GPU (`transform`, `opacity`) or `GSAP` / `Lenis` / `Motion` |

### Stage 2: Objective Verification, Craft Depth Review & Feedback Loop
1. **Objective Static Lint (Max 3 Self-Heal Passes)**:
   ```powershell
   python scripts/lint_ui.py src/
   ```
   Fix all blocking `[ERROR]` violations (hardcoded hex, naked `outline-none`, missing `alt`, `<div onClick>`, unlabeled icon buttons, paste-blocking, disabled zoom).
2. **Headless Capture & DOM UX Audit**:
   ```powershell
   python scripts/capture_ui.py [--with-folds]
   ```
   Verify `ux_audit_receipt.json` is `PASSED` (target size `>= 24x24px`, rendered contrast `>= 4.5:1 / 3.0:1`, zero horizontal overflow at `1440px` and `375px`). Pass `--with-folds` to also capture opening viewport (`_fold.png`) and scrolled header state (`_scrolled.png`). Self-heal tokens or layout if `FAILED`.
3. **Visual Brief Alignment & Craft Depth Review**:
   Inspect captured `desktop_1440.png` and `mobile_375.png` against `templates/root/REVIEW_CHECKLIST.md` (all 6 questions, explicitly rejecting tile-clone flatness or nested 1px empty boxes).
4. **Targeted Feedback Loop**:
   - Style changes (colors, spacing, fonts): update `.design/tokens/*.json`, run `python scripts/adapter.py --bridge-only`, and re-capture.
   - Structure or craft depth changes: update component/renderer code and `.design/BRIEF.md` together, then re-verify.
