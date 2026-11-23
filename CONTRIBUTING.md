# 기여 가이드

[English](CONTRIBUTING.en.md) | 한국어

`init-design-reference`에 관심을 가져주셔서 감사합니다. 프로젝트의 설계 원칙을 지키면서 가볍게 기여할 수 있도록 기준을 정리했습니다.

## 1. 기여할 수 있는 분야

작고 구체적인 단위의 기여를 우선으로 받습니다.

- **객관적 접근성·UX 린트 규칙**: `scripts/lint_ui.py`나 `scripts/capture_ui.py`에 추가할 만한 명확한 WCAG·웹 접근성 결함 규칙을 제안해주세요. (특정 미학 취향을 강제하는 경고는 추가하지 않습니다.)
- **프레임워크·스타일 엔진 감지 확장**: `scripts/adapter.py`의 `detect_project_context`에 Astro, SolidStart, Remix, Panda CSS 같은 프레임워크·스타일 도구 감지 로직을 보강해주세요.
- **토큰 브리지 개선**: `scripts/adapter.py`의 `generate_css_bridges`에서 CSS 변수, Tailwind v4 `@theme`, Tailwind v3 프리셋 변환 호환성을 개선해주세요.
- **버그 수정 및 OS 호환성**: Windows, macOS, Linux 환경이나 Antigravity, Claude Code, Cursor에서 생기는 경로·실행 오류를 제보하거나 수정해주세요.

## 2. 설계 원칙

풀 리퀘스트를 올리기 전 아래 세 가지를 확인해주세요.

1. **로직과 템플릿 분리**: 파이썬 스크립트 안에 HTML, CSS, 마크다운 템플릿 문자열이나 특정 폰트명을 하드코딩하지 않습니다. 템플릿 파일은 `templates/` 아래에만 둡니다.
2. **단순함과 경량성**: 에이전트가 호출하는 가벼운 도구이므로 무거운 번들러, 런타임 외부 다운로드, 불필요한 추상화를 넣지 않습니다.
3. **엄격한 멱등성**: `--force` 플래그가 없으면 사용자가 작성한 `.design/BRIEF.md`나 커스텀 토큰 파일을 덮어쓰지 않습니다.

## 3. 로컬 검증 절차

코드를 바꾼 뒤에는 CI와 동일한 통합 검증 스크립트를 돌려 통과를 확인해야 합니다.

```powershell
python scripts/verify_repo.py
```

이 스크립트는 다음 항목을 확인합니다.
1. 파이썬 스크립트 문법 컴파일
2. v2 디렉토리 구조, `templates/tokens/*.json` 유효성, 구버전 v1 파일 부재
3. 템플릿-로직 분리 규칙
4. 임시 폴더 스캐폴딩, `BRIEF.md` `[TBD]` 하드가드, 멱등성, `--force` 동작
5. CSS/Tailwind 브리지 출력, 모노레포 경로 계산, `lint_ui.py`·`capture_ui.py` 기본 동작

## 4. 풀 리퀘스트 안내

- 커밋 메시지는 `<type>(<scope>): <한글 요약>` 형식으로 짧고 분명하게 적어주세요. (예: `feat(adapter): Astro 프레임워크 감지 추가`)
- PR 본문에는 변경 이유와 로컬 `python scripts/verify_repo.py` 통과 결과를 남겨주세요.
