# UI Verification & Brief Alignment Checklist

Complete all mechanical gates first, then inspect `.design/screenshots/audit/` images directly against `.design/BRIEF.md` (and any Stage 0 visual references).

## 1. Mechanical Prerequisites (Blocking)
- [ ] `python scripts/lint_ui.py <src>` passes with `0 errors` (no hardcoded hex, semantic DOM, a11y contracts).
- [ ] `python scripts/capture_ui.py` passes (`ux_audit_receipt.json` status `PASSED`: target size >= 24px, contrast >= 4.5:1 / 3.0:1, zero horizontal overflow at `1440px` and `375px`).

## 2. Brief Alignment & Craft Depth Review (6 Questions)
1. **Signature Focal Element**: Does the focal element defined in `BRIEF.md` Section 6 draw first eye contact and hold >= 50% visual weight?
2. **Craft Escalation & Anti-Wireframe**: Did Stage 1 deliver all 3 concrete domain details from `BRIEF.md` Section 6 (`Craft Escalation Spec`) rather than recycling Stage 0.5 tile code or leaving nested 1px empty boxes?
3. **Project Anti-Goals & Notation Discipline**: Are all 3 anti-goals in `BRIEF.md` Section 7 absent, and do labels/numbers follow `BRIEF.md` Section 2 (`Notation & Microcopy Tone`) without unintended `//` or `[TAG]` HUD clutter?
4. **Inertia & Repetition**: Were repetitive cards, eyebrow tags, status badges, and decorative icons removed wherever spacing or dividers suffice?
5. **Typography Discipline & Surface Separation**: Are font families `<= 2` (using `tabular-nums` for metrics), body/list sizes consistent (zero `< 13px` text above the fold), heading-to-body ratio clear, neutral surfaces `>= 90%`, and vertical pacing matched to `BRIEF.md` Sections 3-5?
6. **Opening Fit, Scrolled Separation & Breathing (375px & 1440px)**: Do content/workspace views skip unneeded hero banners, do scrolled/fixed headers separate cleanly from content, and do Korean/English strings breathe without clipping?
