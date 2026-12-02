#!/usr/bin/env python3
"""Deterministic objective UI linter (hardcoded hex, accessibility contracts, layout thrashing)."""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

DEFAULT_EXTENSIONS = {".tsx", ".jsx", ".vue", ".svelte", ".html", ".css"}
DEFAULT_EXCLUDES = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".design", "reference"}

# adapter.py가 생성하는 실제 CSS/Tailwind 토큰명과 colors.json 슬롯의 1:1 매핑
_COLOR_TOKEN_MAP = {
    ("background", "primary"): "bg-background",
    ("background", "surface"): "bg-surface",
    ("background", "secondary"): "bg-surface-secondary",
    ("text", "primary"): "text-foreground",
    ("text", "secondary"): "text-text-secondary",
    ("text", "muted"): "text-muted",
    ("accent", "primary"): "bg-primary",
    ("accent", "hover"): "bg-accent-hover",
    ("accent", "foreground"): "text-primary-foreground",
    ("border", "default"): "border-border-default",
    ("border", "subtle"): "border-border-subtle",
    ("border", "strong"): "border-border-strong",
}


def get_available_color_tokens() -> List[str]:
    """프로젝트 colors.json을 읽어 실제 브리지 유틸리티 토큰명을 우선순위로 반환."""
    candidates = [
        Path(".design/tokens/colors.json"),
        Path("reference/tokens/colors.json"),
        Path(__file__).resolve().parent.parent / "templates/tokens/colors.json",
    ]
    for candidate in candidates:
        if not candidate.is_file():
            continue
        try:
            data = json.loads(candidate.read_text(encoding="utf-8"))
        except Exception:
            continue
        tokens: List[str] = []
        for (group, subkey), token_name in _COLOR_TOKEN_MAP.items():
            if isinstance(data.get(group), dict) and subkey in data[group]:
                tokens.append(token_name)
        for status_key in data.get("status", {}) if isinstance(data.get("status"), dict) else {}:
            tokens.append(f"text-status-{status_key}")
        if tokens:
            return tokens

    return [
        "bg-background", "bg-surface", "text-foreground",
        "text-text-secondary", "text-muted", "bg-primary", "border-border-default",
    ]


def _suggestion(rule_id: str) -> str:
    if rule_id == "hardcoded-hex":
        return f"Use semantic tokens from .design/tokens/colors.json: {', '.join(get_available_color_tokens()[:6])}"
    suggestions = {
        "a11y-naked-outline-none": "Add 'focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2'",
        "a11y-missing-alt": "Add alt='...' description or alt='' for decorative images",
        "a11y-non-semantic-interactive": "Use semantic <button> or <a>, or add role='button', tabIndex={0}, and keyboard handler",
        "a11y-icon-button-missing-label": "Add aria-label='...' or <span className='sr-only'>...</span> to describe button action",
        "ux-paste-blocking": "Remove preventDefault() from onPaste handler to allow user paste",
        "ux-viewport-zoom-disabled": "Remove user-scalable=no and maximum-scale=1 to allow user zooming (WCAG 1.4.4)",
        "layout-thrashing-animation": "Name explicit properties (transform, opacity, colors) instead of transition-all or transition: all",
        "ux-form-control-unlabeled": "Add id/name matching a <label>, or add aria-label for assistive technology",
    }
    return suggestions.get(rule_id, "")


_HEX_RULE = re.compile(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")
_HEX_EXCEPTION = re.compile(r"url\(#|stroke=['\"]#|fill=['\"]#none|currentColor")
_THRASH_RULE = re.compile(
    r"\btransition-all\b"
    r"|\btransition-\[(?:width|height|top|left|margin|padding)\]"
    r"|\btransition(?:-property)?\s*:\s*[^;{}]*\b(?:all|width|height|top|left|margin|padding)\b",
    re.IGNORECASE,
)
_IGNORE_RE = re.compile(r"lint-ui-(?:disable|ignore)|@lint-ignore")


def strip_comments_preserving_lines(text: str) -> str:
    """줄 번호를 보존하면서 주석(/* */, <!-- -->, {/* */}, //)을 공백 치환해 오탐 방지."""
    def _blank(m: re.Match) -> str:
        return re.sub(r"[^\r\n]", " ", m.group(0))

    text = re.sub(r"/\*[\s\S]*?\*/|<!--[\s\S]*?-->", _blank, text)
    text = re.sub(r"\{/\*[\s\S]*?\*/\}", _blank, text)
    return re.sub(
        r"(^|[^\w:])(//[^\r\n]*)",
        lambda m: m.group(1) + (" " * len(m.group(2))),
        text,
        flags=re.MULTILINE,
    )


def extract_tag_blocks(content: str) -> List[Tuple[int, str, str]]:
    """여러 줄에 걸친 JSX/HTML 시작 태그를 추출해 속성 단위 검증에 제공."""
    blocks = []
    for m in re.finditer(r"<([a-zA-Z][a-zA-Z0-9_\-\.:]*)([^>]*?)>", content, re.DOTALL):
        line_num = content[:m.start()].count("\n") + 1
        blocks.append((line_num, m.group(1), m.group(0)))
    return blocks


def _finding(file_path: str, line: int, rule_id: str, severity: str, message: str, snippet: str) -> Dict:
    return {
        "file": file_path,
        "line": line,
        "rule_id": rule_id,
        "severity": severity,
        "message": message,
        "suggestion": _suggestion(rule_id),
        "snippet": snippet,
    }


def scan_file(file_path: str) -> List[Dict]:
    """단일 프론트엔드 소스 파일에서 객관적 오류 7종과 성능/라벨 경고 2종을 검출."""
    try:
        raw = Path(file_path).read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        print(f"Warning: Failed to read {file_path}: {e}", file=sys.stderr)
        return []

    clean = strip_comments_preserving_lines(raw)
    lines = clean.splitlines()
    findings: List[Dict] = []

    # 1. DOM 태그 단위 검증
    for line_num, tag_name, full_tag in extract_tag_blocks(clean):
        if _IGNORE_RE.search(full_tag):
            continue
        tag = tag_name.lower()
        first_line = full_tag.strip().splitlines()[0]

        if re.search(r"\b(?:outline-none|focus:outline-none)\b", full_tag):
            if not re.search(r"\b(?:focus-visible:ring|focus:ring|focus-visible:outline)\b", full_tag):
                findings.append(_finding(
                    file_path, line_num, "a11y-naked-outline-none", "ERROR",
                    "outline-none detected without focus-visible:ring replacement (WCAG 2.4.7).", first_line,
                ))

        if tag == "img" and not re.search(r"\balt=", full_tag, re.IGNORECASE):
            findings.append(_finding(
                file_path, line_num, "a11y-missing-alt", "ERROR",
                "<img> tag missing alt attribute (WCAG 1.1.1).", first_line,
            ))

        if tag in {"div", "span"} and re.search(r"\b(?:onClick|@click|on:click)\b", full_tag):
            if not re.search(r'\b(?:role=["\'](?:button|link|tab|menuitem|switch|checkbox)["\']|tabIndex=|@keydown|onKeyDown|onKeyUp)\b', full_tag):
                findings.append(_finding(
                    file_path, line_num, "a11y-non-semantic-interactive", "ERROR",
                    f"<{tag_name}> with click handler lacks role, tabIndex, or keyboard handler.", first_line,
                ))

        if tag in {"input", "select", "textarea"}:
            is_exempt = bool(re.search(r'\btype=["\'](?:hidden|submit|button|reset)["\']', full_tag, re.IGNORECASE))
            if not is_exempt and not re.search(r"\b(?:id=|name=|aria-label=|aria-labelledby=)", full_tag):
                findings.append(_finding(
                    file_path, line_num, "ux-form-control-unlabeled", "WARN",
                    f"<{tag_name}> lacks id, name, or aria-label for form labeling.", first_line,
                ))

        if tag == "meta" and re.search(r'\bname=["\']viewport["\']', full_tag, re.IGNORECASE):
            if re.search(r"\b(?:user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?\b)", full_tag, re.IGNORECASE):
                findings.append(_finding(
                    file_path, line_num, "ux-viewport-zoom-disabled", "ERROR",
                    "Viewport meta tag disables zoom (WCAG 1.4.4).", first_line,
                ))

    # 2. 아이콘 전용 버튼 접근성 이름 누락 검증
    for m in re.finditer(r"<button\b([^>]*)>([\s\S]*?)</button>", clean, re.IGNORECASE):
        full_btn = m.group(0).strip().splitlines()[0]
        if _IGNORE_RE.search(full_btn):
            continue
        attrs, inner = m.group(1), m.group(2).strip()
        has_name = bool(re.search(r"\b(?:aria-label=|aria-labelledby=|title=)", attrs))
        has_sr = bool(re.search(r"sr-only|visually-hidden", inner, re.IGNORECASE))
        has_text = bool(re.sub(r"<[^>]+>", "", inner).strip())
        if not (has_name or has_sr or has_text) and re.search(r"<svg|<[A-Z]\w*Icon\b|<i\b|lucide", inner, re.IGNORECASE):
            line_num = clean[:m.start()].count("\n") + 1
            findings.append(_finding(
                file_path, line_num, "a11y-icon-button-missing-label", "ERROR",
                "Icon-only button missing aria-label, title, or sr-only text.", full_btn,
            ))

    # 3. 줄 단위 검증: 하드코딩 hex, 붙여넣기 차단, 레이아웃 스래싱
    paste_re = re.compile(r"onPaste\s*=\s*\{?[^}]*preventDefault\s*\(", re.IGNORECASE)
    for line_num, line in enumerate(lines, start=1):
        if _IGNORE_RE.search(line):
            continue
        stripped = line.strip()
        if paste_re.search(line) or ("onPaste" in line and "preventDefault" in line):
            findings.append(_finding(
                file_path, line_num, "ux-paste-blocking", "ERROR",
                "onPaste handler blocks user paste via preventDefault().", stripped,
            ))
        if _HEX_RULE.search(line) and not _HEX_EXCEPTION.search(line):
            findings.append(_finding(
                file_path, line_num, "hardcoded-hex", "ERROR",
                "Hardcoded hex color detected. Use semantic tokens from .design/tokens/colors.json.", stripped,
            ))
        if _THRASH_RULE.search(line):
            findings.append(_finding(
                file_path, line_num, "layout-thrashing-animation", "WARN",
                "Layout-thrashing transition (transition-all, transition: all, or layout geometry property) detected.", stripped,
            ))

    return findings


def run_linter(targets: List[str], excludes: List[str] = None) -> int:
    active_excludes = DEFAULT_EXCLUDES.union(set(excludes or []))
    files_to_scan: List[str] = []

    for target in targets:
        resolved = target
        if not os.path.exists(resolved):
            clean_target = target.strip("/\\")
            for entry in sorted(os.listdir(".")):
                if os.path.isdir(entry) and not entry.startswith(".") and entry not in active_excludes:
                    candidate = os.path.join(entry, clean_target)
                    if os.path.exists(candidate):
                        resolved = candidate
                        break

        if os.path.isfile(resolved):
            files_to_scan.append(resolved)
        elif os.path.isdir(resolved):
            for root, dirs, files in os.walk(resolved):
                dirs[:] = [d for d in sorted(dirs) if d not in active_excludes]
                for file in sorted(files):
                    if os.path.splitext(file)[1].lower() in DEFAULT_EXTENSIONS:
                        files_to_scan.append(os.path.join(root, file))

    if not files_to_scan:
        print(f"No matching frontend source files found in targets: {targets}")
        return 0

    all_findings: List[Dict] = []
    for fp in files_to_scan:
        all_findings.extend(scan_file(fp))

    errors = sum(1 for v in all_findings if v["severity"] == "ERROR")
    warns = sum(1 for v in all_findings if v["severity"] == "WARN")

    if all_findings:
        print("\n--- UI Lint Findings ---")
        for v in all_findings:
            print(f"[{v['severity']}] {v['file']}:{v['line']} ({v['rule_id']})")
            print(f"       {v['message']}")
            if v.get("suggestion"):
                print(f"       Suggestion: {v['suggestion']}")
            print(f"       Code: {v['snippet']}\n")

    print(f"Scan complete: {len(files_to_scan)} files inspected. Findings: {errors} errors (blocking), {warns} warnings.")
    if errors > 0:
        print("Lint FAILED. Fix objective token/accessibility errors.", file=sys.stderr)
        return 1

    print("Lint PASSED (Objective checks only — verify visual hierarchy against .design/BRIEF.md via capture_ui.py).")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Objective UI Token & Accessibility Linter")
    parser.add_argument("targets", nargs="*", default=["."], help="Directories or files to scan")
    parser.add_argument("--exclude", nargs="*", default=[], help="Directories to ignore")
    args = parser.parse_args()
    sys.exit(run_linter(args.targets, args.exclude))
