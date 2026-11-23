# init-design-reference (v2)

[English](README.en.md) | 한국어

AI 코딩 에이전트(Google Antigravity, Claude Code, Cursor 등)가 시각적 레퍼런스 없이도 프로젝트 고유 맥락을 **구조화된 그릴(Grill)** 과 **HTML 스타일 타일 비교**로 포착해 `.design/BRIEF.md`와 토큰에 고정하고, **객관적 접근성 린트 + 헤드리스 실측**으로 검증하는 Brief-First 디자인 엔지니어링 스킬입니다.

---

## 1. v2 핵심 개편 방향 (Brief-First & Zero Static Bias)

v1의 다크 편향 프리셋 5종, 3-Dial 수치 체계, 45KB 고정 B2B 패턴 복사, 17종 미학 취향 경고를 모두 제거하고 4단계 파이프라인으로 단순화했습니다:

1. **Stage 0 (Structured Grill)**: 기존 프로젝트 자산을 먼저 추출한 뒤, 추상 형용사 대신 4개 조형 축(맥락·3초 작업, 구도·밀도, 극성·물성·타이포, 시그니처·Anti-Goals)만 최대 3-4턴 질문합니다.
2. **Stage 0.5 (HTML Style Tiles 2-3안 비교)**: 앱 코드 작성 전 `.design/style-tiles/tiles.html`에 대조되는 2-3개 스타일 타일을 생성하고 `capture_ui.py --html`로 캡처해 사용자가 눈으로 선택·승인합니다.
3. **Stage 1 (`.design/BRIEF.md` + Token 통합 구현)**: 합의된 구도·계보·와이어프레임·Anti-Goals를 `.design/BRIEF.md` 7개 필수 섹션에 저장하고 `adapter.py --verify-spec`으로 `[TBD]` 잔존을 차단한 뒤, 토큰과 레이아웃을 함께 구현합니다.
4. **Stage 2 (객관적 린트 + DOM UX 실측)**: `lint_ui.py`(7개 하드 제약 오류)와 `capture_ui.py`(1440px/375px 캡처 및 WCAG 타겟 크기·명도 대비·오버플로우 영수증) 통과 후 `REVIEW_CHECKLIST.md`의 5대 질문으로 `BRIEF.md` 일치 여부를 점검합니다.

---

## 2. 실측 엔지니어링 증거

### ① TSX 0-diff 토큰 역추적 시각 변경 실측 (Next.js 15 App Router)
컴포넌트 TSX 코드 수정 없이(0-diff), `.design/tokens/colors.json` 갱신 및 `adapter.py --bridge-only` 실행만으로 프로덕션 렌더링이 변경됨을 확인했습니다.

| 기준 렌더링 (`assets/baseline.png`) | 토큰 갱신 렌더링 (`assets/updated.png`) |
|:---:|:---:|
| ![Baseline](assets/baseline.png) | ![Updated](assets/updated.png) |
| `--surface`: `#12151c`<br>`--accent`: `#10b981` | `--surface`: `#171717`<br>`--accent`: `#f59e0b` |

> **안내**: 위 이미지는 CSS 변수 토큰 교체 메커니즘을 보여주기 위한 테스트 픽스처이며, 특정 도메인의 기본 미감이 아닙니다.

---

### ② 객관적 정적 린터 (`scripts/lint_ui.py`)
미학 취향 경고를 제거하고, 하드코딩 hex와 객관적 접근성·UX 결함(7 `ERROR`, 2 `WARN`)만 검사합니다.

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

### ③ BRIEF.md 스펙 하드가드 (`--verify-spec`)
`.design/BRIEF.md` 7개 필수 섹션과 `[TBD]` 0건, 핵심 토큰 JSON 유효성을 정적으로 차단 검증합니다.

```console
$ python scripts/adapter.py --verify-spec
[HARD-GUARD FAIL] .design/BRIEF.md still contains unresolved [TBD] placeholders.
```

---

## 3. 디렉토리 구조 (`.design/`)

```text
.design/
  BRIEF.md              # 7개 섹션 프로젝트 디자인 명세 SSOT (ASCII 와이어프레임·Anti-Goals 포함)
  style-tiles/          # Gate 0.5 대조 스타일 타일 HTML 및 캡처 (.png .gitignore 적용)
  tokens/               # colors, typography, spacing, radii, shadows, motion + 브리지(tokens.css, theme.css, tailwind.preset.js)
  screenshots/audit/    # scripts/capture_ui.py 결과물 및 ux_audit_receipt.json
```

---

## 4. 설치 및 CLI 사용법

### 전역 설치
```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1 | iex

# macOS / Linux (Bash)
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash
```

### 주요 명령어
```powershell
# 스캐폴딩 (.design/BRIEF.md + 중립 토큰 + CSS/Tailwind 브리지 생성)
python scripts/adapter.py [--app apps/web] [--css src/styles/main.css]

# 토큰 JSON 수정 후 CSS/Tailwind 브리지 재생성 및 스펙 검증
python scripts/adapter.py --bridge-only
python scripts/adapter.py --verify-spec

# Gate 0.5 스타일 타일 로컬 HTML 캡처 (dev 서버 불필요)
python scripts/capture_ui.py --html .design/style-tiles/tiles.html --desktop-only --skip-audit --allow-missing

# Stage 2 객관적 린트 및 실행 중인 앱 DOM UX 실측
python scripts/lint_ui.py src/
python scripts/capture_ui.py
```

---

## 5. 선택적 호환 MCP 조합 (`Optional Companion MCPs`)

`init-design-reference` 코어에 외부 에셋 도구를 직접 통합하지 않으며, 호스트 에이전트에 연결된 아래 MCP를 독립 조합해 사용합니다:

- **3D 에셋·Blender 제작**: `ahujasid/mcp-for-blender` (Poly Haven CC0, Sketchfab, Poly Pizza 검색 및 Blender 제어). 웹용 경량 `.glb` 변환 후 `.design/ASSETS.md`에 출처·라이선스를 기록합니다.
- **오픈소스 SVG 아이콘**: `better-auth/better-icons` 또는 Iconify MCP (20만+ 오픈소스 SVG).
- **모션·미디어**: `LottieFiles MCP` (`.dotLottie` 에셋), 필요 시 `GSAP`·`Lenis`·`Motion` 독립 병행.

---

## 라이선스 및 크레딧

- 본 프로젝트는 [MIT License](LICENSE)로 배포됩니다.
- 잔존 검증 규칙 및 개념 출처:
  - **Paul Bakaus** ([pbakaus/impeccable](https://github.com/pbakaus/impeccable), Apache 2.0) - 정적 린터 구조 및 접근성 규칙
  - **Addy Osmani** ([addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills), MIT) - WCAG 대비 및 시맨틱 접근성 표준
  - **Vercel** ([vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines), MIT) - 웹 인터페이스 접근성·UX 결함 규칙
  - **plugin87** ([plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills), MIT) - 렌더링 DOM 타겟 크기·대비 실측 및 `ux_audit_receipt.json`
  - **Anthropic** (`frontend-design`) - 인터뷰 기반 맥락 수집 및 단일 초점 원칙
  - **Microsoft Playwright** (Apache 2.0) - 헤드리스 Chromium 캡처 엔진

자세한 원저작자 고지는 [NOTICE.md](NOTICE.md)를 참고하십시오.
