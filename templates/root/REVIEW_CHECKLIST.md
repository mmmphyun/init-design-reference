# UI Verification & Brief Alignment Checklist

Complete all mechanical gates first, then inspect `.design/screenshots/audit/` images directly against `.design/BRIEF.md`.

## 1. Mechanical Prerequisites (Blocking)
- [ ] `python scripts/lint_ui.py <src>` passes with `0 errors` (no hardcoded hex, semantic DOM, a11y contracts).
- [ ] `python scripts/capture_ui.py` passes (`ux_audit_receipt.json` status `PASSED`: target size >= 24px, contrast >= 4.5:1 / 3.0:1, zero horizontal overflow at `1440px` and `375px`).

## 2. Brief Alignment Visual Review (5 Questions)
1. **Signature Focal Element**: Does the focal element defined in `BRIEF.md` Section 6 draw first eye contact and hold >= 50% visual weight?
2. **Project Anti-Goals**: Are all 3 anti-goals in `BRIEF.md` Section 7 completely absent from the rendered screen?
3. **Inertia & Repetition**: Were repetitive cards, eyebrow tags, status badges, and decorative icons removed wherever spacing or dividers suffice?
4. **Typographic Separation**: Does the heading-to-body ratio and color hierarchy match `BRIEF.md` Section 5 without flat visual weight?
5. **Real-Content Breathing (375px & 1440px)**: Do domain identifiers, mixed Korean/English strings, and primary actions breathe naturally with no dead space or clipping?
