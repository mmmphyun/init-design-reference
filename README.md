# init-design-reference (v2)

[English](README.en.md) | 한국어

시각 레퍼런스 없이 AI 코딩 에이전트(Google Antigravity, Claude Code, Cursor 등)에게 UI를 맡기면 매번 비슷한 레이아웃과 색감으로 굳어집니다. `init-design-reference` v2는 먼저 짧은 질문과 스타일 타일 비교로 화면 방향을 정하고 그 결정을 `.design/BRIEF.md`와 디자인 토큰에 저장한 뒤 접근성 린터와 헤드리스 브라우저 캡처로 결과를 점검하는 스킬입니다.

---

## 1. v2에서 달라진 점

v1에서는 어두운 테마 프리셋 5종, 3-Dial 수치, 45KB 분량의 고정 컴포넌트 코드, 17가지 취향 경고를 한꺼번에 넣었습니다. 규칙끼리 부딪히면서 결과물이 오히려 한 가지 모양으로 쏠리는 문제가 생겼습니다. v2는 불필요한 프리셋과 취향 규칙을 모두 덜어내고 4단계 흐름만 남겼습니다.

1. **Stage 0 (듀얼 트랙 방향 수집)**: 기존 `package.json`, 전역 CSS, 토큰을 먼저 읽습니다. 사용자가 스크린샷·URL이나 시각 레퍼런스 MCP를 주면 색·여백·서체·밀도 문법과 부족한 에셋 차이를 뽑고, 자연어 요청만 있을 때는 첫 턴에 자유 의도를 먼저 받아 8개 시각 차원 중 빈 부분만 2-3턴에 걸쳐 좁힙니다.
2. **Stage 0.5 (순수 스타일 타일 비교)**: 본 구현 시안을 그대로 베끼지 못하도록 미니 페이지 대신 스와치·실축 서체·컴포넌트 표본과 추상 구도 다이어그램만 `.design/style-tiles/tiles.html`에 담아 비교합니다. `capture_ui.py --html`로 캡처한 이미지를 사용자가 고른 뒤에야 다음 단계로 넘어갑니다.
3. **Stage 1 (`BRIEF.md` 확정 및 구현)**: 합의한 시각 문법, ASCII 와이어프레임, 시안 대비 보강할 디테일 3종(`Craft Escalation Spec`)을 `.design/BRIEF.md`에 적고 고른 색상과 웹폰트를 `.design/tokens/*.json`에 넣습니다. `adapter.py --verify-spec`으로 빈칸(`[TBD]`)이 없는지 검사한 뒤 시안 코드를 복사하지 않고 본 화면을 구현합니다.
4. **Stage 2 (접근성 린트 및 크래프트 검수)**: `lint_ui.py`(오류 7종)와 `capture_ui.py`(1440px/375px 캡처, 터치 크기, 명도 대비, 가로 스크롤)를 통과한 뒤 `REVIEW_CHECKLIST.md` 6문항으로 `BRIEF.md` 일치 여부와 디테일 밀도를 점검합니다.

---

## 2. 실제 동작 방식

### 1) 에이전트 작업 흐름
1. 사용자가 원하는 화면을 설명하거나 참고 스크린샷·사이트를 함께 전달합니다.
2. 에이전트가 레퍼런스에서 시각 문법을 뽑거나, 자연어 의도를 먼저 받아 빠진 기준만 2-3턴 보완 질문으로 채운 뒤 순수 스타일 타일 2-3종을 보여줍니다.
3. 사용자가 시안을 고르면 에이전트가 `.design/BRIEF.md`와 토큰을 확정하고, 타일 코드를 재활용하지 않고 본 UI를 구현합니다.
4. `lint_ui.py`와 `capture_ui.py`, 6문항 검수 체크리스트에서 걸린 문제를 고쳐 최종 화면을 내놓습니다.

### 2) 지원 프레임워크 및 스타일 엔진
- **프레임워크**: React / Next.js, Vue / Nuxt, Svelte / SvelteKit, Vanilla CSS (Vite는 번들러로 구분)
- **자동 생성 브리지**:
  - Tailwind v4: `theme.css` (`@theme` 블록)
  - Tailwind v3: `tailwind.preset.js` + `tokens.css`
  - Vanilla CSS / 기타: `:root` CSS 변수 파일 `tokens.css`

### 3) 컴포넌트 코드 수정 없는 토큰 교체 예시
컴포넌트 TSX 파일은 건드리지 않고 `.design/tokens/colors.json` 값만 바꾼 뒤 `adapter.py --bridge-only`를 실행하면 화면 스타일이 그대로 따라 바뀝니다.

| 기준 화면 (`assets/baseline.png`) | 토큰 변경 후 (`assets/updated.png`) |
|:---:|:---:|
| ![Baseline](assets/baseline.png) | ![Updated](assets/updated.png) |
| `--surface`: `#12151c`<br>`--accent`: `#10b981` | `--surface`: `#171717`<br>`--accent`: `#f59e0b` |

> 위 화면은 CSS 변수 토큰 교체 동작만 보여주기 위한 테스트 예시이며 기본 권장 스타일이 아닙니다.

### 4) 객관적 정적 린터 (`scripts/lint_ui.py`)
스타일 취향은 건드리지 않고 하드코딩 색상(`hardcoded-hex`)과 접근성·UX 결함(오류 7종, 경고 2종)만 잡습니다.

```console
$ python scripts/lint_ui.py src/
--- UI Lint Findings ---
[ERROR] src/Card.tsx:42 (hardcoded-hex)
       Hardcoded hex color detected. Use semantic tokens from .design/tokens/colors.json.
       Suggestion: Use semantic tokens from .design/tokens/colors.json: bg-background, bg-surface, bg-surface-secondary, text-foreground, text-text-secondary, text-muted
[ERROR] src/Card.tsx:58 (a11y-non-semantic-interactive)
       <div> with click handler lacks role, tabIndex, or keyboard handler.
```

### 5) 스펙 누락 차단 (`--verify-spec`)
`.design/BRIEF.md`에 7개 섹션이 모두 있는지, `[TBD]`가 남아 있지 않은지, 토큰 JSON과 색상 hex 형식이 올바른지 확인합니다.

```console
$ python scripts/adapter.py --verify-spec
[HARD-GUARD FAIL] .design/BRIEF.md still contains unresolved [TBD] placeholders.
```

---

## 3. 생성되는 `.design/` 폴더 구조

```text
.design/
  BRIEF.md              # 7개 섹션 디자인 명세서 (ASCII 와이어프레임과 배제 규칙 포함)
  style-tiles/          # Stage 0.5 스타일 타일 HTML 및 데스크톱 캡처 (.png 제외)
  tokens/               # colors, typography, spacing, radii, shadows, motion 및 CSS/Tailwind 브리지
  screenshots/audit/    # 1440px/375px 캡처 이미지와 ux_audit_receipt.json
```

---

## 4. 설치, 업그레이드 및 CLI 사용법

### 새로 설치
```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1 | iex

# macOS / Linux (Bash)
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash
```

### v1에서 v2로 덮어쓰기 업그레이드
이미 스킬이 설치되어 있다면 덮어쓰기 옵션을 붙여서 실행합니다.

```powershell
# Windows (PowerShell)
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1))) -Force

# macOS / Linux (Bash)
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash -s -- --force
```

> **v1 호환 중단 안내**: v2에서는 `--preset`, `--dials` 옵션과 `DESIGN.md`, `templates/patterns/`, `scripts/sync_figma.py`가 모두 제거되었습니다. 기존 `--preset` 명령은 동작하지 않습니다.

### Playwright 설치 (선택 사항)
스타일 타일 PNG 캡처와 DOM 접근성 실측을 쓰려면 Python 패키지와 브라우저를 함께 설치합니다.

```powershell
python -m pip install playwright
python -m playwright install chromium
```

Playwright가 없어도 `--allow-missing` 옵션을 주면 실패하지 않고 브라우저에서 바로 열 수 있는 로컬 HTML 경로를 안내합니다.

### 주요 CLI 명령어
```powershell
# 스캐폴딩 (.design/BRIEF.md + 중립 토큰 + CSS/Tailwind 브리지 생성)
python scripts/adapter.py [--app apps/web] [--css src/styles/main.css]

# 토큰 수정 뒤 브리지 재생성 및 스펙 검증
python scripts/adapter.py --bridge-only
python scripts/adapter.py --verify-spec

# Stage 0.5 스타일 타일 캡처 (개발 서버 없이 로컬 HTML 바로 캡처)
python scripts/capture_ui.py --html .design/style-tiles/tiles.html --desktop-only --skip-audit --allow-missing

# Stage 2 린트 및 실행 중인 로컬 앱 UX 실측
python scripts/lint_ui.py src/
python scripts/capture_ui.py
```

---

## 5. 선택적 호환 MCP 조합

에셋 생성이나 3D 도구는 `init-design-reference` 안에 넣지 않았습니다. 필요하면 에이전트 설정에 아래 MCP를 따로 붙여 함께 씁니다.

- **시각 레퍼런스 검색**: `lazyweb` MCP 또는 실제 서비스 스크린샷(Track 1에서 색·여백·서체·밀도 문법만 추상 추출).
- **3D 에셋 및 Blender 작업**: `ahujasid/mcp-for-blender` (Poly Haven CC0, Sketchfab, Poly Pizza 검색 및 Blender 제어). 웹 배포용 경량 `.glb`로 내보낸 뒤 `.design/ASSETS.md`에 출처와 라이선스를 적습니다.
- **오픈소스 SVG 아이콘**: `better-auth/better-icons` 또는 Iconify MCP (20만 개 이상 아이콘 검색).
- **모션 및 미디어**: `LottieFiles MCP` (`.dotLottie` 파일), 필요 시 `GSAP`·`Lenis`·`Motion` 병행.

---

## 라이선스 및 출처

- [MIT License](LICENSE)로 배포합니다.
- 현재 남은 검증 규칙과 참고 출처:
  - **Paul Bakaus** ([pbakaus/impeccable](https://github.com/pbakaus/impeccable), Apache 2.0) - 정적 린터 구조와 접근성 규칙
  - **Addy Osmani** ([addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills), MIT) - WCAG 대비와 시맨틱 접근성 기준
  - **Vercel** ([vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines), MIT) - 웹 인터페이스 접근성·UX 결함 규칙
  - **plugin87** ([plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills), MIT) - 렌더링 DOM 타겟 크기·대비 실측과 `ux_audit_receipt.json`
  - **Anthropic** (`frontend-design`) - 인터뷰 기반 맥락 수집과 단일 초점 원칙
  - **Microsoft Playwright** (Apache 2.0) - 헤드리스 Chromium 캡처 엔진

원저작자 라이선스 전문은 [NOTICE.md](NOTICE.md)에서 볼 수 있습니다.
