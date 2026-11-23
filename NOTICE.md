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
