# init-design-reference v2

[English](README.en.md) | 한국어

AI 코딩 에이전트에게 UI를 그대로 맡기면 매번 비슷한 어두운 카드와 뻔한 여백이 나옵니다. `init-design-reference` v2는 코딩 전에 실제 사이트 레퍼런스로 시각 기준을 잡고 `.design/BRIEF.md`와 토큰, 검증 스크립트로 일관성을 지키는 디자인 하네스입니다.

---

## 1. 이 스킬이 실제로 하는 일과 성격 변화

텍스트 두 줄만으로 에이전시급 그래픽이나 3D 아트워크를 만들어내는 도구는 아닙니다. 실험 결과 자연어 질문 몇 개만으로는 여백 비례, 정보 밀도, 표기 어조 같은 수백 개 조형 변수를 통제하기 어렵습니다.

그래서 v2는 스킬의 역할을 두 가지로 나눴습니다.

1. **시각 레퍼런스로 퀄리티 상한선 올리기**
   작업을 시작할 때 에이전트가 먼저 참고할 실제 사이트 스크린샷이나 URL을 요청합니다. 레퍼런스가 들어오면 로고나 문구는 빼고 여백 비율, 색조 절제, 서체 크기 격차, 배치 리듬만 뽑아냅니다. 레퍼런스가 없을 때는 연결된 검색 MCP로 찾아오거나 자연어 8차원 보완 질문으로 빈칸을 메웁니다.

2. **토큰과 검증 하네스로 하한선 고정하기**
   합의된 방향은 `.design/BRIEF.md`와 디자인 토큰에 저장합니다. 페이지와 컴포넌트가 늘어나도 색과 서체가 무너지지 않게 묶어 두고 하드코딩된 색상, 접근성 결함, 모바일 레이아웃 깨짐은 스크립트로 걸러냅니다.

v1에 있던 어두운 테마 프리셋 5종, 45KB 분량의 고정 컴포넌트 코드, 17가지 취향 경고는 규칙끼리 충돌하면서 오히려 결과물을 한 가지 톤으로 몰아갔습니다. v2에서는 그 프리셋과 취향 규칙을 전부 빼고 아래 4단계 흐름만 남겼습니다.

---

## 2. 4단계 동작 흐름

1. **Stage 0, 레퍼런스 먼저 받아 방향 잡기**
   에이전트가 `package.json`과 전역 CSS를 먼저 읽어 기존 설정을 확인한 뒤 첫 턴에서 서비스 목표와 함께 참고할 실서비스 스크린샷이나 URL 1-3개를 요청합니다. 마땅한 레퍼런스가 없으면 검색 도구에 맡기거나 자연어 보완 모드로 바로 넘어갑니다. 레퍼런스가 들어오면 시각 문법과 함께 현재 프로젝트에 없는 사진·3D 에셋 공백을 분리해 대체 방식을 정합니다.

2. **Stage 0.5, 순수 스타일 타일 비교**
   시안 단계에서 미니 랜딩페이지를 미리 그리면 에이전트가 본 구현 때 그 시안의 조잡한 SVG와 마크업을 그대로 베껴 옵니다. 이를 막기 위해 `.design/style-tiles/tiles.html`에는 표면 색상 스와치, 40px 이상 실축 서체 표본, 버튼과 원장 행 표본, 추상 구역 비율 블록만 최대 180줄 안으로 넣습니다. 사용자가 캡처된 시안을 보고 방향을 고른 뒤에야 다음 단계로 넘어갑니다.

3. **Stage 1, `.design/BRIEF.md` 확정과 본 구현**
   고른 시안을 바탕으로 `.design/BRIEF.md` 7개 항목에 레이아웃 ASCII 와이어프레임, 표기 어조, 수직 여백 리듬, 배제 규칙을 적습니다. 특히 본 구현에서 시안 수준을 넘어 실제로 만들어 넣을 핵심 디테일 3가지를 `Craft Escalation Spec`에 적고 `adapter.py --verify-spec`으로 `[TBD]` 빈칸이 없는지 확인한 뒤 시안 코드를 재활용하지 않고 본 화면을 구현합니다.

4. **Stage 2, 객관적 린트와 렌더링 검수**
   코드를 완성하면 `lint_ui.py`로 하드코딩 색상과 접근성 결함 7종을 걸러냅니다. 이어서 `capture_ui.py`로 1440px 데스크톱과 375px 모바일 화면을 브라우저로 찍어 터치 크기, 명도 대비, 가로 스크롤 초과를 측정합니다. 마지막으로 `REVIEW_CHECKLIST.md` 6문항으로 `BRIEF.md`의 여백과 크래프트 디테일을 대조합니다.

---

## 3. 실제 실행 결과 비교

아래 캡처는 같은 프롬프트로 외부 JS 프레임워크 없이 독립 건축·디자인 전시 아카이브 웹을 구현해 측정한 결과입니다.

### 1) Stage 0.5 순수 스타일 타일 분기 예시

코드를 짜기 전에 유채색을 뺀 무채색 안을 포함해 표면 톤, 실축 서체 크기, 추상 레이아웃 비율이 서로 다른 3개 방향을 대조한 화면입니다.

![Stage 0.5 Pure Style Tiles](assets/style_tiles_v2.png)

### 2) 동일 요청 비교: 스킬 없음 vs 레퍼런스 기반 v2

오른쪽 v2 결과물은 Stage 0 첫 턴에 실제 운영 중인 웹 레퍼런스 두 곳인 [the-cradle.de](https://www.the-cradle.de/?ref=minimal.gallery)의 여백 리듬·절제된 표면 감각과 [recent.design Pop-Up Room Book](https://recent.design/i/b0bab4i-pop-up-room-book)의 입체 폴딩 인터랙션을 입력하고 무채색 스타일 타일과 넓은 여백을 선택해 만든 화면입니다.

| 스킬 없이 만든 `arch-baseline` | 레퍼런스 기반 `arch-v2-ref` |
|:---:|:---:|
| ![Baseline Output](assets/ab_baseline.png) | ![Track 1 v2 Output](assets/ab_v2_ref.png) |

로컬 저장소에서 스크립트로 직접 측정한 수치는 다음과 같습니다.

* `arch-baseline`: `lint_ui.py` 검사에서 `:root` 직접 기재 색상 11건이 오류로 잡혔습니다. `capture_ui.py` 실측에서는 상단 이동 링크 높이가 `20.2px`로 WCAG `24px` 기준을 못 맞췄고 `375px` 모바일 뷰포트에서 콘텐츠 폭이 `454px`로 넘쳐 총 3건의 UX 오류가 발생했습니다.
* `arch-v2-ref`: `adapter.py --verify-spec`을 통과했고 `lint_ui.py` 오류와 경고가 모두 `0건`이었습니다. `capture_ui.py`에서도 `1440px` 데스크톱 175개 항목과 `375px` 모바일 170개 항목 모두 오류 0건으로 `PASSED` 판정을 받았습니다. 시안 코드를 복사하지 않고 `folio-3d.js` 입체 폴딩 무대, `blueprint-renderer.js` 평면·단면 SVG 렌더러, 개방형 아카이브 원장, `<dialog>` 상세 도록으로 나눈 총 93.8KB 모듈 코드로 작성했습니다.

---

## 4. 지원 환경과 생성 구조

### 지원 프레임워크 및 스타일 브리지
* **지원 프레임워크**: React, Next.js, Vue, Nuxt, Svelte, SvelteKit, 순수 HTML/CSS 환경을 지원하며 Vite는 번들러로 구분합니다.
* **자동 생성 브리지**: 프로젝트 설정에 따라 Tailwind v4용 `@theme` 파일 `theme.css`, Tailwind v3용 `tailwind.preset.js` 및 `tokens.css`, 순수 CSS용 `:root` 변수 파일 `tokens.css`를 자동으로 생성합니다.

### 생성되는 `.design/` 폴더
```text
.design/
  BRIEF.md              # 합의된 시각 문법, ASCII 와이어프레임, 크래프트 명세, 배제 규칙
  style-tiles/          # Stage 0.5 순수 스타일 타일 HTML 및 데스크톱 캡처 (.png 제외)
  tokens/               # colors, typography, spacing, radii, shadows, motion 및 CSS 브리지
  screenshots/audit/    # 1440px, 375px 캡처 이미지와 ux_audit_receipt.json
```

### 스펙 누락 차단과 정적 린터
`adapter.py --verify-spec`은 `BRIEF.md` 7개 섹션이 모두 채워졌는지, `[TBD]` 문구가 남지 않았는지, 토큰 JSON과 색상 코드 형식이 맞는지 검사합니다. `lint_ui.py`는 취향 지적 대신 하드코딩된 색상과 접근성·UX 결함 오류 7종, 경고 2종만 확인합니다.

```console
$ python scripts/adapter.py --verify-spec
[HARD-GUARD PASS] BRIEF.md and tokens in '.design' are complete and valid.

$ python scripts/lint_ui.py src/
Scan complete: 12 files inspected. Findings: 0 errors (blocking), 0 warnings.
```

---

## 5. 설치, 업그레이드 및 CLI 사용법

### 새로 설치
```powershell
# Windows PowerShell
irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1 | iex

# macOS / Linux Bash
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash
```

### v1에서 v2로 덮어쓰기 업그레이드
이미 스킬을 설치했다면 강제 덮어쓰기 옵션을 붙여 최신 v2 구조로 갱신합니다.

```powershell
# Windows PowerShell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1))) -Force

# macOS / Linux Bash
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash -s -- --force
```

> v2에서는 `--preset`, `--dials` 옵션과 `DESIGN.md`, `templates/patterns/`, `scripts/sync_figma.py`를 제거했으므로 기존 v1 `--preset` 명령은 동작하지 않습니다.

### Playwright 선택 설치
스타일 타일 PNG 캡처와 브라우저 DOM 접근성 실측까지 사용하려면 Python 패키지와 Chromium 바이너리를 함께 설치합니다.

```powershell
python -m pip install playwright
python -m playwright install chromium
```

Playwright가 없어도 `--allow-missing` 옵션을 주면 오류로 멈추지 않고 브라우저에서 바로 열 수 있는 로컬 HTML 경로를 출력합니다.

### 주요 CLI 명령어
```powershell
# 스캐폴딩: .design/BRIEF.md, 중립 토큰, CSS/Tailwind 브리지 생성
python scripts/adapter.py [--app apps/web] [--css src/styles/main.css]

# 토큰 수정 뒤 브리지 재생성 및 BRIEF 완결성 검증
python scripts/adapter.py --bridge-only
python scripts/adapter.py --verify-spec

# 개발 서버 없이 Stage 0.5 스타일 타일 캡처
python scripts/capture_ui.py --html .design/style-tiles/tiles.html --desktop-only --skip-audit --allow-missing

# Stage 2 정적 린트 및 실행 중인 로컬 앱 UX 실측
python scripts/lint_ui.py src/
python scripts/capture_ui.py [--with-folds]
```

---

## 6. 선택적으로 함께 쓰기 좋은 호환 도구와 MCP

레퍼런스 검색이나 모던 웹 API 가이드, 3D·아이콘 에셋 도구는 `init-design-reference` 코어에 직접 묶지 않았습니다. 작업 성격에 맞는 스킬이나 MCP가 있으면 에이전트 설정에 따로 연결해 사용합니다.

* **시각 레퍼런스 검색**: [Lazyweb](https://www.lazyweb.com) 또는 [LazywebHQ/lazyweb-skill](https://github.com/LazywebHQ/lazyweb-skill)을 연결하거나 실제 운영 중인 서비스 스크린샷을 첨부해 Stage 0에서 여백·색조·서체 문법만 추출합니다.
* **모던 웹 플랫폼 API 가이드**: Google Chrome 팀의 [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance)를 함께 사용하면 Stage 1 구현 시 `<dialog>`, Popover API, Container Queries, 스크롤 연동 애니메이션 같은 최신 브라우저 표준 API와 Baseline 폴백을 정확하게 적용할 수 있습니다.
* **3D 에셋 및 Blender 작업**: [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)로 Poly Haven CC0, Sketchfab, Poly Pizza 모델을 검색해 웹 배포용 경량 `.glb`로 내보낸 뒤 `.design/ASSETS.md`에 출처와 라이선스를 기록합니다.
* **오픈소스 SVG 아이콘**: [better-auth/better-icons](https://github.com/better-auth/better-icons) 또는 [Iconify](https://iconify.design) 기반 MCP로 20만 개 이상 아이콘을 검색합니다.
* **모션 및 미디어**: [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill)과 LottieFiles Creator MCP로 모션 규칙과 `.dotLottie` 에셋을 가져오거나 필요 시 `GSAP`·`Lenis`·`Motion` 같은 모션 라이브러리를 병행합니다.

---

## 라이선스 및 출처

* [MIT License](LICENSE) 조건으로 배포합니다.
* 검증 규칙과 설계 영감을 참고한 원저작물은 [NOTICE.md](NOTICE.md)에 전문과 함께 수록되어 있습니다. 주요 참고 프로젝트는 Paul Bakaus의 [pbakaus/impeccable](https://github.com/pbakaus/impeccable), Addy Osmani의 [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills), Vercel의 [vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines), plugin87의 [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills), Emil Kowalski의 [emilkowalski/skills](https://github.com/emilkowalski/skills), Elaya Design의 [elayadesign/ai-design-skills](https://github.com/elayadesign/ai-design-skills), Damir Sokolovsky의 [heydamir/unslop](https://github.com/heydamir/unslop), Google Gemini의 [google-gemini/demolab](https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design)(`gemini-frontend-design`, Apache-2.0), Anthropic의 `frontend-design`, Microsoft Playwright입니다.
