#!/usr/bin/env python3
"""Headless UI capture and deterministic DOM UX/A11y auditor (Playwright Chromium)."""

import argparse
import json
import os
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path

DOM_UX_AUDIT_JS = r"""
() => {
    const findings = [];
    let passedCount = 0;

    function parseRgba(str) {
        if (!str || str === 'transparent') return [0, 0, 0, 0];
        const m = str.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
        if (m) {
            return [parseInt(m[1]), parseInt(m[2]), parseInt(m[3]), m[4] !== undefined ? parseFloat(m[4]) : 1.0];
        }
        return [0, 0, 0, 1];
    }

    function blend(fg, bg) {
        const a = fg[3] + bg[3] * (1 - fg[3]);
        if (a === 0) return [255, 255, 255, 1];
        const r = Math.round((fg[0] * fg[3] + bg[0] * bg[3] * (1 - fg[3])) / a);
        const g = Math.round((fg[1] * fg[3] + bg[1] * bg[3] * (1 - fg[3])) / a);
        const b = Math.round((fg[2] * fg[3] + bg[2] * bg[3] * (1 - fg[3])) / a);
        return [r, g, b, a];
    }

    function luminance(r, g, b) {
        const a = [r, g, b].map(v => {
            v /= 255;
            return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
        });
        return a[0] * 0.2126 + a[1] * 0.7152 + a[2] * 0.0722;
    }

    function contrastRatio(rgb1, rgb2) {
        const lum1 = luminance(rgb1[0], rgb1[1], rgb1[2]);
        const lum2 = luminance(rgb2[0], rgb2[1], rgb2[2]);
        return (Math.max(lum1, lum2) + 0.05) / (Math.min(lum1, lum2) + 0.05);
    }

    // 1. Horizontal Overflow Reflow Gate
    const docEl = document.documentElement;
    const body = document.body;
    const scrollWidth = Math.max(docEl.scrollWidth, body ? body.scrollWidth : 0);
    const clientWidth = docEl.clientWidth;
    if (scrollWidth > clientWidth + 2) {
        findings.push({
            rule_id: "ux-horizontal-overflow",
            severity: "ERROR",
            selector: "html",
            message: `Horizontal overflow detected: content width (${scrollWidth}px) exceeds viewport width (${clientWidth}px).`,
            value: `${scrollWidth}px > ${clientWidth}px`
        });
    } else {
        passedCount++;
    }

    // 2. Interactive Target Size Gate (WCAG 2.2 SC 2.5.8)
    const interactives = document.querySelectorAll('button, a, input, select, textarea, [role="button"], [role="tab"], [role="checkbox"], [role="switch"]');
    interactives.forEach(el => {
        if (el.disabled || el.getAttribute('aria-disabled') === 'true') return;
        const rect = el.getBoundingClientRect();
        if (rect.width === 0 && rect.height === 0) return;
        const style = window.getComputedStyle(el);
        if (style.display === 'none' || style.visibility === 'hidden' || style.opacity === '0') return;

        if (el.tagName.toLowerCase() === 'a' && style.display === 'inline') {
            const parentDisplay = el.parentElement ? window.getComputedStyle(el.parentElement).display : '';
            if (parentDisplay === 'block' || parentDisplay === 'inline' || parentDisplay === 'inline-block') {
                return;
            }
        }

        const tag = el.tagName.toLowerCase();
        const label = (el.innerText || el.getAttribute('aria-label') || el.getAttribute('title') || el.id || tag).trim().slice(0, 30);
        const w = Math.round(rect.width * 10) / 10;
        const h = Math.round(rect.height * 10) / 10;

        if (w < 23.5 || h < 23.5) {
            findings.push({
                rule_id: "a11y-target-size-minimum",
                severity: "ERROR",
                selector: `${tag}${el.id ? '#' + el.id : ''}${el.className ? '.' + String(el.className).split(' ')[0] : ''}`,
                message: `Interactive target "${label}" size (${w}x${h}px) is below WCAG 2.2 minimum 24x24px.`,
                value: `${w}x${h}px`
            });
        } else if (window.innerWidth <= 450 && (w < 43.5 || h < 43.5)) {
            findings.push({
                rule_id: "ux-mobile-target-size-recommended",
                severity: "WARN",
                selector: `${tag}${el.id ? '#' + el.id : ''}`,
                message: `Mobile touch target "${label}" size (${w}x${h}px) is below recommended 44x44px.`,
                value: `${w}x${h}px`
            });
        } else {
            passedCount++;
        }

        if (tag === 'button' || el.getAttribute('role') === 'button') {
            const hasText = el.innerText && el.innerText.trim().length > 0;
            const hasAria = el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || el.getAttribute('title');
            const hasImg = el.querySelector('img[alt], svg[aria-label]');
            if (!hasText && !hasAria && !hasImg) {
                findings.push({
                    rule_id: "a11y-empty-button-unlabeled",
                    severity: "ERROR",
                    selector: `${tag}${el.id ? '#' + el.id : ''}`,
                    message: "Button has no accessible name or visible text.",
                    value: "unlabeled"
                });
            }
        }
    });

    // 3. Rendered Contrast Gate (WCAG 1.4.3)
    const walker = document.createTreeWalker(document.body || docEl, NodeFilter.SHOW_ELEMENT);
    let currNode = walker.nextNode();
    let checkedTexts = 0;

    while (currNode && checkedTexts < 150) {
        const textNodes = Array.from(currNode.childNodes).filter(n => n.nodeType === Node.TEXT_NODE && n.nodeValue.trim().length > 0);
        if (textNodes.length > 0) {
            const style = window.getComputedStyle(currNode);
            const rect = currNode.getBoundingClientRect();
            if (rect.width > 0 && rect.height > 0 && style.visibility !== 'hidden' && style.display !== 'none' && style.opacity !== '0') {
                checkedTexts++;
                const fgColor = parseRgba(style.color);

                let bgColor = [255, 255, 255, 1];
                let p = currNode;
                const layers = [];
                while (p && p !== document) {
                    const bg = parseRgba(window.getComputedStyle(p).backgroundColor);
                    if (bg[3] > 0) layers.unshift(bg);
                    p = p.parentElement;
                }
                for (const l of layers) bgColor = blend(l, bgColor);

                const ratio = Math.round(contrastRatio(fgColor, bgColor) * 100) / 100;
                const fontSize = parseFloat(style.fontSize);
                const isBold = parseInt(style.fontWeight) >= 700 || style.fontWeight === 'bold';
                const minRatio = (fontSize >= 24 || (fontSize >= 18.66 && isBold)) ? 3.0 : 4.5;

                if (ratio < minRatio && fgColor[3] >= 0.5) {
                    const textSample = currNode.innerText.trim().slice(0, 25);
                    findings.push({
                        rule_id: "a11y-rendered-contrast-failure",
                        severity: "ERROR",
                        selector: `${currNode.tagName.toLowerCase()}${currNode.className ? '.' + String(currNode.className).split(' ')[0] : ''}`,
                        message: `Rendered contrast ratio for "${textSample}" is ${ratio}:1 (minimum ${minRatio}:1).`,
                        value: `${ratio}:1 < ${minRatio}:1`
                    });
                } else {
                    passedCount++;
                }
            }
        }
        currNode = walker.nextNode();
    }

    return { passedCount, findings };
}
"""


def detect_active_port(candidate_ports=None) -> int:
    for port in (candidate_ports or [3000, 5173, 8080, 4321, 8000]):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(0.15)
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    return port
        except Exception:
            continue
    return 3000


def resolve_output_dir(output_dir=None, html_path=None) -> Path:
    if output_dir:
        return Path(output_dir)
    if html_path:
        return Path(html_path).resolve().parent
    if Path(".design").exists():
        return Path(".design/screenshots/audit")
    if Path("reference").exists():
        return Path("reference/screenshots/audit")
    return Path(".design/screenshots/audit")


def _capture_viewport(browser, target_url: str, width: int, height: int, is_mobile: bool,
                      label: str, screenshot_path: Path, skip_audit: bool,
                      console_logs: list, page_errors: list, with_folds: bool = False):
    ctx = browser.new_context(viewport={"width": width, "height": height}, is_mobile=is_mobile)
    page = ctx.new_page()
    prefix = "[Mobile] " if is_mobile else ""
    page.on("console", lambda msg: console_logs.append({"type": msg.type, "text": f"{prefix}{msg.text}"}))
    page.on("pageerror", lambda err: page_errors.append(f"{prefix}{err}"))

    print(f"Capturing {label} viewport ({width}x{height})...")
    page.goto(target_url, wait_until="networkidle", timeout=15000)
    audit = None if skip_audit else page.evaluate(DOM_UX_AUDIT_JS)
    page.screenshot(path=str(screenshot_path), full_page=True)
    print(f"Saved: {screenshot_path.as_posix()}")

    if with_folds and not is_mobile:
        # 첫 화면 폴드라인과 스크롤 시 고정 헤더 분리 상태를 분리 캡처
        fold_path = screenshot_path.with_name(f"{screenshot_path.stem}_fold{screenshot_path.suffix}")
        page.screenshot(path=str(fold_path), full_page=False)
        print(f"Saved: {fold_path.as_posix()}")

        max_scroll = page.evaluate("() => Math.max(0, document.documentElement.scrollHeight - window.innerHeight)")
        if max_scroll > 0:
            page.evaluate("y => window.scrollTo(0, y)", min(height, max_scroll))
            page.wait_for_timeout(150)
            scrolled_path = screenshot_path.with_name(f"{screenshot_path.stem}_scrolled{screenshot_path.suffix}")
            page.screenshot(path=str(scrolled_path), full_page=False)
            print(f"Saved: {scrolled_path.as_posix()}")
            page.evaluate("() => window.scrollTo(0, 0)")

    ctx.close()
    return audit


def _handle_missing_browser(reason: str, html_path: Path | None, allow_missing: bool) -> int:
    print(f"\n[ACTION REQUIRED] {reason}", file=sys.stderr)
    print("Install Playwright Chromium to enable headless capture:", file=sys.stderr)
    print("  python -m pip install playwright && python -m playwright install chromium", file=sys.stderr)
    if html_path:
        print(f"Fallback preview: open '{html_path.resolve().as_posix()}' directly in your browser.", file=sys.stderr)
    return 0 if allow_missing else 1


def capture_ui(url=None, html_file=None, output_dir=None, desktop_only=False,
               skip_audit=False, allow_missing=False, advisory=False, with_folds=False) -> int:
    html_path = Path(html_file).resolve() if html_file else None
    if html_path:
        if not html_path.is_file():
            print(f"Error: HTML file not found: {html_path.as_posix()}", file=sys.stderr)
            return 1
        target_url = html_path.as_uri()
    else:
        if not url:
            port = detect_active_port()
            url = f"http://localhost:{port}"
            print(f"Auto-detected active dev server on port {port}: {url}")
        target_url = url

    out_dir = resolve_output_dir(output_dir, html_path)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return _handle_missing_browser("Playwright Python package is not installed.", html_path, allow_missing)

    out_dir.mkdir(parents=True, exist_ok=True)
    console_logs, page_errors, viewport_audits = [], [], {}
    stem = html_path.stem if html_path else None
    desktop_file = out_dir / (f"{stem}_1440.png" if stem else "desktop_1440.png")
    mobile_file = out_dir / (f"{stem}_375.png" if stem else "mobile_375.png")

    print(f"Capturing target: {target_url}")
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
            except Exception as e:
                return _handle_missing_browser(f"Chromium binary missing or failed to launch ({e}).", html_path, allow_missing)

            viewport_audits["desktop_1440"] = _capture_viewport(
                browser, target_url, 1440, 900, False, "Desktop", desktop_file, skip_audit, console_logs, page_errors, with_folds=with_folds
            )
            if not desktop_only:
                viewport_audits["mobile_375"] = _capture_viewport(
                    browser, target_url, 375, 812, True, "Mobile", mobile_file, skip_audit, console_logs, page_errors
                )
            browser.close()
    except Exception as e:
        print(f"Error during UI capture: {e}", file=sys.stderr)
        if html_path:
            print(f"Fallback preview: open '{html_path.as_posix()}' directly in your browser.", file=sys.stderr)
        else:
            print("Ensure local development server is running and accessible.", file=sys.stderr)
        return 0 if allow_missing else 1

    if skip_audit:
        print("Screenshot capture complete (--skip-audit enabled).")
        return 0

    now_iso = datetime.now(timezone.utc).isoformat()
    log_file = out_dir / "console_audit.json"
    log_file.write_text(json.dumps({"timestamp": now_iso, "url": target_url, "errors": page_errors, "logs": console_logs}, indent=2), encoding="utf-8")

    total_errors, total_warnings, all_findings = 0, 0, []
    for vp_name, data in viewport_audits.items():
        if not data:
            continue
        for f in data.get("findings", []):
            item = {**f, "viewport": vp_name}
            all_findings.append(item)
            if item["severity"] == "ERROR":
                total_errors += 1
            else:
                total_warnings += 1

    receipt_file = out_dir / "ux_audit_receipt.json"
    receipt_file.write_text(json.dumps({
        "timestamp": now_iso,
        "url": target_url,
        "viewports": viewport_audits,
        "total_errors": total_errors,
        "total_warnings": total_warnings,
        "status": "FAILED" if total_errors > 0 else "PASSED",
    }, indent=2), encoding="utf-8")

    print("\n=== UX & Runtime Audit Summary ===")
    print(f"Saved audit receipt: {receipt_file.as_posix()}")
    print(f"Runtime Errors: {len(page_errors)}, UX Errors: {total_errors}, UX Warnings: {total_warnings}")
    for fd in all_findings:
        print(f"  [{fd['severity']}] ({fd['viewport']}) {fd['rule_id']}: {fd['message']}")

    if page_errors and not advisory:
        return 1
    if total_errors > 0 and not advisory:
        print("\nUX Audit FAILED. Fix target size, contrast, or overflow errors.", file=sys.stderr)
        return 1
    print("Headless capture & UX audit complete.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Headless Browser UI Capture & Deterministic UX Auditor")
    parser.add_argument("--url", default=None, help="Target URL (default: auto-detected localhost port)")
    parser.add_argument("--html", default=None, help="Local HTML file path to capture (e.g. .design/style-tiles/tiles.html)")
    parser.add_argument("--output", default=None, help="Output directory for screenshots and audit files")
    parser.add_argument("--desktop-only", action="store_true", help="Capture 1440x900 desktop viewport only")
    parser.add_argument("--skip-audit", action="store_true", help="Save screenshots only without DOM UX audit receipt")
    parser.add_argument("--allow-missing", action="store_true", help="Exit 0 if Playwright or target server is unavailable")
    parser.add_argument("--advisory", action="store_true", help="Report UX findings without exiting with code 1")
    parser.add_argument("--with-folds", action="store_true", help="Also capture desktop opening viewport (_fold.png) and scrolled state (_scrolled.png)")
    args = parser.parse_args()

    sys.exit(capture_ui(
        url=args.url, html_file=args.html, output_dir=args.output,
        desktop_only=args.desktop_only, skip_audit=args.skip_audit,
        allow_missing=args.allow_missing, advisory=args.advisory,
        with_folds=args.with_folds,
    ))
