# init-design-reference v2

[English](README.en.md) | 한국어

Google Antigravity나 Claude Code, Cursor 같은 AI 코딩 에이전트에게 UI를 맡기면 매번 비슷한 어두운 카드와 뻔한 여백으로 굳어지곤 합니다. `init-design-reference` v2는 이 문제를 말 몇 마디로 퉁치지 않고, 코딩 전에 실제 레퍼런스 분석과 스타일 타일 합의로 시각 기준을 세운 뒤 토큰과 검증 스크립트로 일관성을 지키는 브리프 기반 디자인 하네스입니다.

---

## 1. 이 스킬이 실제로 하는 일과 성격 변화

솔직히 말씀드리면, 텍스트 프롬프트 두 줄만으로 에이전트가 상업 에이전시급 그래픽이나 3D 아트워크를 처음부터 창작하게 만드는 도구는 아닙니다. 직접 여러 번 실험해 보니 자연어 질문 몇 개만으로는 여백 비례나 정보 밀도, 표기 톤 같은 수백 가지 조형 변수를 다 통제하기 어렵더군요.

그래서 v2는 스킬의 역할을 두 가지로 분명하게 나눴습니다.

1. **시각 레퍼런스로 품질 상한선 끌어올리기**
   작업을 시작하면 에이전트가 먼저 참고할 실제 사이트 스크린샷이나 URL을 요청합니다. 레퍼런스를 주시면 에이전트가 로고나 문구는 빼고 여백 비율, 색조 절제, 서체 크기 격차, 배치 리듬 같은 시각 문법만 뽑아 냅니다. 레퍼런스가 없을 때는 연결된 검색 MCP로 찾아오거나 자연어 8차원 보완 질문으로 빈칸을 메웁니다.

2. **토큰과 검증 하네스로 품질 하한선과 일관성 지키기**
   합의된 방향은 `.design/BRIEF.md`와 디자인 토큰에 고정합니다. 화면과 컴포넌트가 늘어나도 색이나 서체가 제각각으로 틀어지지 않게 묶어 두고, 하드코딩된 색상이나 접근성 결함, 모바일 화면 깨짐은 스크립트가 직접 잡아냅니다.

v1에 들어 있던 어두운 테마 프리셋 5종과 45KB 분량의 고정 컴포넌트 코드, 17가지 취향 경고는 규칙끼리 충돌하면서 오히려 결과물을 한 가지 톤으로 몰아갔습니다. v2에서는 그 프리셋과 취향 간섭을 전부 걷어내고 아래 4단계 흐름만 남겼습니다.

---

## 2. 4단계 동작 흐름

1. **Stage 0, 레퍼런스 먼저 받아 방향 잡기**
   에이전트가 `package.json`과 전역 CSS를 먼저 훑어 기존 설정을 파악한 뒤, 첫 턴에서 서비스 목표와 함께 참고할 실서비스 스크린샷이나 URL 1-3개를 요청합니다. 마땅한 레퍼런스가 없으면 검색 도구에 맡기거나 자연어 보완 모드로 바로 넘어가면 됩니다. 레퍼런스가 들어오면 시각 문법과 함께 현재 프로젝트에 없는 사진·3D 에셋 공백을 분리해 어떻게 대체할지 합의합니다.

2. **Stage 0.5, 순수 스타일 타일 비교**
   시안 단계에서 미니 랜딩페이지를 미리 그려 놓으면, 에이전트가 본 구현 때 그 시안의 조잡한 SVG와 마크업을 그대로 베껴 오는 문제가 생깁니다. 이를 막기 위해 `.design/style-tiles/tiles.html`에는 표면 색상 스와치, 40px 이상 실축 서체 표본, 버튼과 원장 행 표본, 추상 구역 비율 블록만 최대 180줄 안으로 담습니다. 사용자가 캡처된 시안을 보고 방향을 골라야만 다음 단계로 넘어갑니다.

3. **Stage 1, `.design/BRIEF.md` 확정과 본 구현**
   골라 둔 시안을 바탕으로 `.design/BRIEF.md` 7개 항목에 레이아웃 ASCII 와이어프레임, 표기 어조, 수직 여백 리듬, 배제 규칙을 채워 넣습니다. 특히 본 구현에서 시안 수준을 뛰어넘어 실제로 만들어 넣을 핵심 디테일 3가지를 `Craft Escalation Spec`에 적고, `adapter.py --verify-spec`으로 `[TBD]` 빈칸이 없는지 검사한 뒤에야 시안 코드를 재활용하지 않고 본 화면을 짭니다.

4. **Stage 2, 객관적 린트와 렌더링 검수**
   코드를 완성하면 `lint_ui.py`로 하드코딩 색상과 접근성 결함 7종을 걸러 내고, `capture_ui.py`로 1440px 데스크톱과 375px 모바일 화면을 실제 브라우저로 찍어 터치 크기, 명도 대비, 가로 스크롤 초과를 측정합니다. 마지막으로 `REVIEW_CHECKLIST.md` 6문항을 기준으로 `BRIEF.md`의 여백과 크래프트 디테일이 빠지지 않았는지 한 번 더 대조합니다.

---

## 3. 실제 실행 결과로 본 비교

아래 캡처는 모두 같은 프롬프트로 외부 JS 프레임워크 없이 독립 건축·디자인 전시 아카이브 웹을 구현해 측정한 결과입니다.

### 1) Stage 0.5 순수 스타일 타일 분기 예시

본 코드를 짜기 전에 유채색을 아예 뺀 무채색 안을 포함해 표면 톤, 실축 서체 크기, 추상 레이아웃 비율이 서로 다른 3개 방향을 먼저 대조한 화면입니다.

![Stage 0.5 Pure Style Tiles](assets/style_tiles_v2.png)

### 2) 동일 요청 비교: 스킬 없음 vs 레퍼런스 기반 v2

오른쪽 v2 결과물은 Stage 0 첫 턴에 실제 운영 중인 웹 레퍼런스 2건인 [the-cradle.de](https://www.the-cradle.de/?ref=minimal.gallery)의 여백 리듬·절제된 표면 감각과 [recent.design Pop-Up Room Book](https://recent.design/i/b0bab4i-pop-up-room-book)의 입체 폴딩 인터랙션을 입력하고, 사용자가 무채색 스타일 타일과 넓은 여백을 승인해 만든 화면입니다.

| 스킬 없이 만든 `arch-baseline` | 레퍼런스 기반 `arch-v2-ref` |
|:---:|:---:|
| ![Baseline Output](assets/ab_baseline.png) | ![Track 1 v2 Output](assets/ab_v2_ref.png) |

직접 로컬 저장소에서 스크립트로 측정한 수치는 다음과 같습니다.

* `arch-baseline`: `lint_ui.py` 검사에서 `:root` 직접 기재 색상 11건이 오류로 잡혔습니다. `capture_ui.py` 실측에서는 상단 이동 링크 높이가 `20.2px`로 WCAG `24px` 기준을 못 맞췄고, `375px` 모바일 뷰포트에서 콘텐츠 폭이 `454px`로 넘쳐 총 3건의 UX 오류가 났습니다.
* `arch-v2-ref`: `adapter.py --verify-spec`을 통과했고 `lint_ui.py` 오류와 경고가 모두 `0건`이었습니다. `capture_ui.py`에서도 `1440px` 데스크톱 175개 항목과 `375px` 모바일 170개 항목 모두 오류 0건으로 `PASSED` 판정을 받았습니다. 구현 구조도 시안 복제 없이 `folio-3d.js` 입체 폴딩 무대, `blueprint-renderer.js` 평면·단면 SVG 렌더러, 개방형 아카이브 원장, `<dialog>` 상세 도록으로 나뉘어 총 93.8KB 모듈 코드로 작성됐습니다.

### 3) 컴포넌트 코드 수정 없는 토큰 교체

`.design/tokens/colors.json` 값만 바꾼 뒤 `adapter.py --bridge-only`를 실행하면 컴포넌트 TSX 코드를 건드리지 않고도 화면 테마가 그대로 따라 바뀝니다.

| 기준 화면 `assets/baseline.png` | 토큰 변경 후 `assets/updated.png` |
|:---:|:---:|
| ![Baseline](assets/baseline.png) | ![Updated](assets/updated.png) |
| `--surface`: `#12151c`<br>`--accent`: `#10b981` | `--surface`: `#171717`<br>`--accent`: `#f59e0b` |

> 위 두 이미지는 CSS 변수 토큰 교체 동작만 보여 주는 테스트용 예시이며 기본 권장 테마가 아닙니다.

---

## 4. 지원 환경과 생성 구조

### 지원 프레임워크 및 스타일 브리지
* **지원 프레임워크**: React와 Next.js, Vue와 Nuxt, Svelte와 SvelteKit, 순수 HTML/CSS 환경을 지원하며 Vite는 번들러로 구분합니다.
* **자동 생성 브리지**: 프로젝트 설정에 따라 Tailwind v4용 `@theme` 파일 `theme.css`, Tailwind v3용 `tailwind.preset.js` 및 `tokens.css`, 순수 CSS용 `:root` 변수 파일 `tokens.css`를 자동으로 만들어 줍니다.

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

### 새로 설치하기
```powershell
# Windows PowerShell
irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1 | iex

# macOS / Linux Bash
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash
```

### v1에서 v2로 덮어쓰기 업그레이드
이미 스킬을 깔아 두셨다면 강제 덮어쓰기 옵션을 붙여 최신 v2 구조로 갱신합니다.

```powershell
# Windows PowerShell
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.ps1))) -Force

# macOS / Linux Bash
curl -fsSL https://raw.githubusercontent.com/mmmphyun/init-design-reference/main/install.sh | bash -s -- --force
```

> v2에서는 `--preset`, `--dials` 옵션과 `DESIGN.md`, `templates/patterns/`, `scripts/sync_figma.py`가 모두 빠져 있으므로 기존 v1 `--preset` 명령은 동작하지 않습니다.

### Playwright 선택 설치
스타일 타일 PNG 캡처와 브라우저 DOM 접근성 실측까지 쓰시려면 Python 패키지와 Chromium 바이너리를 함께 설치하세요.

```powershell
python -m pip install playwright
python -m playwright install chromium
```

Playwright를 깔지 않더라도 `--allow-missing` 옵션을 주면 오류로 멈추지 않고 브라우저에서 바로 열 수 있는 로컬 HTML 경로를 출력해 줍니다.

### 자주 쓰는 CLI 명령어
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
python scripts/capture_ui.py
```

---

## 6. 선택적으로 함께 쓰기 좋은 호환 MCP

레퍼런스 검색이나 3D·아이콘 에셋 도구는 `init-design-reference` 코어에 직접 묶지 않았습니다. 작업 성격에 맞는 MCP가 있으면 에이전트 설정에 따로 연결해 쓰면 됩니다.

* **시각 레퍼런스 검색**: `lazyweb` MCP를 붙이거나 실제 운영 중인 서비스 스크린샷을 직접 첨부해 Stage 0에서 여백·색조·서체 문법만 추출할 수 있습니다.
* **3D 에셋 및 Blender 작업**: `ahujasid/mcp-for-blender`로 Poly Haven CC0, Sketchfab, Poly Pizza 모델을 검색해 웹 배포용 경량 `.glb`로 내보낸 뒤 `.design/ASSETS.md`에 출처와 라이선스를 적습니다.
* **오픈소스 SVG 아이콘**: `better-auth/better-icons` 또는 Iconify MCP로 20만 개 이상 아이콘을 찾아 씁니다.
* **모션 및 미디어**: `LottieFiles MCP`로 `.dotLottie` 에셋을 가져오거나, 필요에 따라 `GSAP`·`Lenis`·`Motion` 같은 모션 라이브러리를 곁들입니다.

---

## 라이선스 및 출처

* [MIT License](LICENSE) 조건으로 배포합니다.
* 검증 규칙과 설계 영감을 참고한 원저작물은 [NOTICE.md](NOTICE.md)에 전문과 함께 수록되어 있습니다. 주요 참고 프로젝트는 Paul Bakaus의 [pbakaus/impeccable](https://github.com/pbakaus/impeccable), Addy Osmani의 [addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills), Vercel의 [vercel-labs/web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines), plugin87의 [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills), Anthropic의 `frontend-design`, Microsoft Playwright입니다.
