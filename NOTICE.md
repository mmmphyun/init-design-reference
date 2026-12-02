# Third-Party Notices & Licenses

This project incorporates and adapts ideas, specifications, and verification techniques from the open-source community. We gratefully acknowledge the following works under their respective licenses.

---

## 1. pbakaus/impeccable
- **Author**: Paul Bakaus
- **Repository**: [https://github.com/pbakaus/impeccable](https://github.com/pbakaus/impeccable)
- **License**: Apache License, Version 2.0
- **Usage in this project**:
  - Static detector architecture and objective accessibility checks incorporated into `scripts/lint_ui.py`.
- **Notice**:
  ```
  Copyright 2025 Paul Bakaus

  Licensed under the Apache License, Version 2.0 (the "License");
  you may not use this file except in compliance with the License.
  You may obtain a copy of the License at

      http://www.apache.org/licenses/LICENSE-2.0

  Unless required by applicable law or agreed to in writing, software
  distributed under the License is distributed on an "AS IS" BASIS,
  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  See the License for the specific language governing permissions and
  limitations under the License.
  ```

---

## 2. addyosmani/web-quality-skills
- **Author**: Addy Osmani
- **Repository**: [https://github.com/addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills)
- **License**: MIT License
- **Usage in this project**:
  - WCAG 2.1 AA contrast ratios, focus ring requirements, and semantic accessibility contracts incorporated into `scripts/lint_ui.py` and `SKILL.md`.
- **Notice**:
  ```
  MIT License

  Copyright (c) 2025 Addy Osmani

  Permission is hereby granted, free of charge, to any person obtaining a copy
  of this software and associated documentation files (the "Software"), to deal
  in the Software without restriction, including without limitation the rights
  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  copies of the Software, and to permit persons to whom the Software is
  furnished to do so, subject to the following conditions:

  The above copyright notice and this permission notice shall be included in all
  copies or substantial portions of the Software.
  ```

---

## 3. frontend-design
- **Author**: Anthropic, PBC
- **Source**: Anthropic Official Prompt & Skill Guidelines
- **Usage in this project**:
  - Structured brief intake and single dominant focal element principles incorporated into `SKILL.md` and `templates/root/BRIEF.md`.

---

## 4. Playwright
- **Author**: Microsoft Corporation
- **Repository**: [https://github.com/microsoft/playwright](https://github.com/microsoft/playwright)
- **License**: Apache License, Version 2.0
- **Usage in this project**:
  - Headless Chromium capture integration in `scripts/capture_ui.py`.
- **Notice**:
  ```
  Copyright (c) Microsoft Corporation.

  Licensed under the Apache License, Version 2.0.
  ```

---

## 5. plugin87/ux-ui-agent-skills
- **Author**: plugin87
- **Repository**: [https://github.com/plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills)
- **License**: MIT License
- **Usage in this project**:
  - Rendered DOM target size measurement (WCAG 2.2 SC 2.5.8), computed alpha-composited contrast measurement, and `ux_audit_receipt.json` verification architecture in `scripts/capture_ui.py`.
- **Notice**:
  ```
  MIT License

  Copyright (c) 2026 plugin87

  Permission is hereby granted, free of charge, to any person obtaining a copy
  of this software and associated documentation files (the "Software"), to deal
  in the Software without restriction, including without limitation the rights
  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  copies of the Software, and to permit persons to whom the Software is
  furnished to do so, subject to the following conditions:

  The above copyright notice and this permission notice shall be included in all
  copies or substantial portions of the Software.
  ```

---

## 6. vercel-labs/web-interface-guidelines
- **Author**: Vercel Inc.
- **Repository**: [https://github.com/vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines)
- **License**: MIT License
- **Usage in this project**:
  - Objective web interface and UX defect linting rules (`a11y-non-semantic-interactive`, `a11y-icon-button-missing-label`, `ux-paste-blocking`, `ux-form-control-unlabeled`, `ux-viewport-zoom-disabled`) in `scripts/lint_ui.py`.
- **Notice**:
  ```
  MIT License

  Copyright (c) 2025 Vercel, Inc.

  Permission is hereby granted, free of charge, to any person obtaining a copy
  of this software and associated documentation files (the "Software"), to deal
  in the Software without restriction, including without limitation the rights
  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  copies of the Software, and to permit persons to whom the Software is
  furnished to do so, subject to the following conditions:

  The above copyright notice and this permission notice shall be included in all
  copies or substantial portions of the Software.
  ```

---

## 7. emilkowalski/skills
- **Author**: Emil Kowalski
- **Repository**: [https://github.com/emilkowalski/skills](https://github.com/emilkowalski/skills)
- **License**: MIT License
- **Usage in this project**:
  - Layout-thrashing transition prevention rule (`layout-thrashing-animation`) in `scripts/lint_ui.py` and transform/opacity motion bounds (`<= 350ms`) in `SKILL.md`.
- **Notice**:
  ```
  MIT License

  Copyright (c) 2025 Emil Kowalski

  Permission is hereby granted, free of charge, to any person obtaining a copy
  of this software and associated documentation files (the "Software"), to deal
  in the Software without restriction, including without limitation the rights
  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  copies of the Software, and to permit persons to whom the Software is
  furnished to do so, subject to the following conditions:

  The above copyright notice and this permission notice shall be included in all
  copies or substantial portions of the Software.
  ```

---

## 8. elayadesign/ai-design-skills
- **Author**: Elaya Design
- **Repository**: [https://github.com/elayadesign/ai-design-skills](https://github.com/elayadesign/ai-design-skills)
- **License**: MIT License
- **Usage in this project**:
  - 13-step spacing scale structure (`none` through `5xl`) in `templates/tokens/spacing.json`.
- **Notice**:
  ```
  MIT License

  Copyright (c) 2025 Elaya Design

  Permission is hereby granted, free of charge, to any person obtaining a copy
  of this software and associated documentation files (the "Software"), to deal
  in the Software without restriction, including without limitation the rights
  to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
  copies of the Software, and to permit persons to whom the Software is
  furnished to do so, subject to the following conditions:

  The above copyright notice and this permission notice shall be included in all
  copies or substantial portions of the Software.
  ```

---

## 9. heydamir/unslop
- **Author**: Damir Sokolovsky (@heydamir)
- **Repository**: [https://github.com/heydamir/unslop](https://github.com/heydamir/unslop)
- **License**: Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Usage in this project**:
  - Conceptual influence of Quiet Chrome / supporting chrome restraint in `templates/root/BRIEF.md` Section 6 (v1 visual slop regex rules and 9-Pass review checklist were removed in v2).
- **Notice**:
  ```
  Creative Commons Attribution 4.0 International Public License (CC BY 4.0)

  Copyright (c) 2025-2026 Damir Sokolovsky (@heydamir)
  https://github.com/heydamir/unslop

  You are free to:
  Share — copy and redistribute the material in any medium or format for any purpose, even commercially.
  Adapt — remix, transform, and build upon the material for any purpose, even commercially.

  Under the following terms:
  Attribution — You must give appropriate credit, provide a link to the license, and indicate if changes were made.
  You may do so in any reasonable manner, but not in any way that suggests the licensor endorses you or your use.
  ```

---

## 10. google-gemini/demolab (skills/gemini-frontend-design)
- **Author**: Google LLC (Google Gemini)
- **Repository**: [https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design](https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design)
- **License**: Apache License, Version 2.0
- **Usage & Modifications in this project**:
  - Opening-format-fit information architecture principle (skip hero banners on content/workspace formats) and custom imagery loose-binding contract adapted into `SKILL.md` and `templates/root/BRIEF.md`.
  - Typography discipline guidance (`<= 2` font families, `tabular-nums` instead of a 3rd monospace font, consistent body/list scale, `< 13px` above-the-fold guard) and scrolled/above-the-fold viewport inspection adapted into `templates/root/REVIEW_CHECKLIST.md` and `scripts/capture_ui.py`.
  - Vanilla CSS `transition: all` / `transition-property: all` detection added to `scripts/lint_ui.py`.
  - Upstream opinionated style and copy bans (eyebrow/badge/numbering/50-50 split/em-dash prohibitions) were intentionally excluded to preserve v2's zero-static-taste-preset architecture.
- **Notice**:
  ```
  Copyright 2026 Google LLC

  Licensed under the Apache License, Version 2.0 (the "License");
  you may not use this file except in compliance with the License.
  You may obtain a copy of the License at

      http://www.apache.org/licenses/LICENSE-2.0

  Unless required by applicable law or agreed to in writing, software
  distributed under the License is distributed on an "AS IS" BASIS,
  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  See the License for the specific language governing permissions and
  limitations under the License.
  ```
