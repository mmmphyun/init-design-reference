#!/usr/bin/env python3
"""Repository integrity and v2 Brief-First architecture verification suite."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _log(msg: str, status: str = "INFO") -> None:
    print(f"[{status}] {msg}")


def _run(cmd, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)


def check_python_syntax() -> bool:
    _log("Validating Python syntax for v2 scripts...", "TEST")
    for name in ("adapter.py", "lint_ui.py", "capture_ui.py", "verify_repo.py"):
        res = _run([sys.executable, "-m", "py_compile", str(REPO_ROOT / "scripts" / name)])
        if res.returncode != 0:
            _log(f"Syntax error in scripts/{name}:\n{res.stderr}", "FAIL")
            return False
    _log("All 4 v2 scripts compiled cleanly.", "PASS")
    return True


def check_v2_layout_and_json() -> bool:
    _log("Validating v2 file layout, token schemas, and removal of v1 bloat...", "TEST")
    required = [
        "SKILL.md", "README.md", "README.en.md", "CONTRIBUTING.md", "CONTRIBUTING.en.md",
        "LICENSE", "NOTICE.md", "templates/root/BRIEF.md", "templates/root/REVIEW_CHECKLIST.md",
        "templates/tokens/colors.json", "templates/tokens/typography.json",
        "templates/tokens/spacing.json", "templates/tokens/radii.json",
        "templates/tokens/shadows.json", "templates/tokens/motion.json",
        "scripts/adapter.py", "scripts/lint_ui.py", "scripts/capture_ui.py", "scripts/verify_repo.py",
    ]
    missing = [p for p in required if not (REPO_ROOT / p).exists()]
    if missing:
        _log(f"Missing required v2 files: {missing}", "FAIL")
        return False

    removed_v1 = [
        "templates/patterns", "templates/presets", "templates/notes", "templates/fonts",
        "templates/root/DESIGN.md", "templates/root/COMPONENTS.md",
        "scripts/sync_figma.py", "scripts/verify_motion_scenarios.py",
    ]
    leftovers = [p for p in removed_v1 if (REPO_ROOT / p).exists()]
    if leftovers:
        _log(f"Legacy v1 files/dirs still exist: {leftovers}", "FAIL")
        return False

    tokens = {}
    for jf in (REPO_ROOT / "templates/tokens").glob("*.json"):
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
        except Exception as e:
            _log(f"Invalid JSON in {jf.name}: {e}", "FAIL")
            return False
        if not isinstance(data, dict):
            _log(f"{jf.name} root must be a JSON object.", "FAIL")
            return False
        tokens[jf.stem] = data

    if "secondary" not in tokens["colors"].get("text", {}) or "hover" not in tokens["colors"].get("accent", {}):
        _log("colors.json missing text.secondary or accent.hover.", "FAIL")
        return False
    if tokens["typography"].get("imports") != [] or "sans" not in tokens["typography"].get("families", {}):
        _log("typography.json must use neutral imports=[] and families.sans.", "FAIL")
        return False
    if len(tokens["spacing"].get("scale", {})) != 13:
        _log("spacing.json must define the 13-step spacing scale.", "FAIL")
        return False
    if "hairline" not in tokens["shadows"] or "ambient-glow" in tokens["shadows"]:
        _log("shadows.json must include hairline and exclude ambient-glow.", "FAIL")
        return False

    _log("v2 layout, JSON token schemas, and v1 cleanup verified.", "PASS")
    return True


def check_decoupled_architecture() -> bool:
    _log("Verifying decoupled architecture in scripts/adapter.py...", "TEST")
    content = (REPO_ROOT / "scripts/adapter.py").read_text(encoding="utf-8")
    prohibited = [
        "Pretendard", "Space Grotesk", "## 1. Product & Primary Task",
        "# System Design Principles", "# Component Architecture Guidelines",
    ]
    found = [s for s in prohibited if s in content]
    if found:
        _log(f"adapter.py contains prohibited template literals: {found}", "FAIL")
        return False
    _log("Decoupled architecture verified.", "PASS")
    return True


def check_scaffold_and_brief_hard_guard() -> bool:
    _log("Testing scaffolding, BRIEF.md hard-guard, idempotency, and token preservation...", "TEST")
    adapter_py = str(REPO_ROOT / "scripts/adapter.py")
    temp_dir = Path(tempfile.mkdtemp(prefix="v2_scaffold_"))
    try:
        design_dir = temp_dir / ".design"
        r1 = _run([sys.executable, adapter_py, str(design_dir)], cwd=str(temp_dir))
        if r1.returncode != 0 or "Created:" not in r1.stdout:
            _log(f"Initial scaffold failed:\n{r1.stderr}\n{r1.stdout}", "FAIL")
            return False
        if (design_dir / "patterns").exists() or not (design_dir / "BRIEF.md").is_file() or not (design_dir / "style-tiles/.gitkeep").is_file():
            _log("Scaffold directory structure mismatch for v2.", "FAIL")
            return False

        # 1. --verify-spec must FAIL while [TBD] placeholders remain
        r_fail = _run([sys.executable, adapter_py, str(design_dir), "--verify-spec"], cwd=str(temp_dir))
        if r_fail.returncode == 0:
            _log("--verify-spec unexpectedly passed with unresolved [TBD] placeholders.", "FAIL")
            return False

        # 2. Fill all [TBD] placeholders -> must PASS
        brief_path = design_dir / "BRIEF.md"
        orig_brief = brief_path.read_text(encoding="utf-8")
        filled_brief = re.sub(r"\[TBD[^\]]*\]", "Concrete agreed value", orig_brief)
        brief_path.write_text(filled_brief, encoding="utf-8")
        r_pass = _run([sys.executable, adapter_py, str(design_dir), "--verify-spec"], cwd=str(temp_dir))
        if r_pass.returncode != 0:
            _log(f"--verify-spec failed on completed BRIEF.md:\n{r_pass.stderr}", "FAIL")
            return False

        # 3. Missing required section -> must FAIL
        brief_path.write_text(filled_brief.replace("## 6. Signature Focal Element", "## 6. Custom"), encoding="utf-8")
        if _run([sys.executable, adapter_py, str(design_dir), "--verify-spec"], cwd=str(temp_dir)).returncode == 0:
            _log("--verify-spec failed to detect missing BRIEF.md section.", "FAIL")
            return False
        brief_path.write_text(filled_brief, encoding="utf-8")

        # 4. Idempotency & --force
        r2 = _run([sys.executable, adapter_py, str(design_dir)], cwd=str(temp_dir))
        if r2.returncode != 0 or "Created:" in r2.stdout or "Skipped existing:" not in r2.stdout:
            _log(f"Idempotency check failed:\n{r2.stdout}", "FAIL")
            return False
        r_force = _run([sys.executable, adapter_py, str(design_dir), "--force"], cwd=str(temp_dir))
        if r_force.returncode != 0 or "Created:" not in r_force.stdout:
            _log("--force failed to recreate files.", "FAIL")
            return False

        # 5. --bridge-only 4/8-digit status hex alpha derivation
        colors_path = design_dir / "tokens/colors.json"
        colors = json.loads(colors_path.read_text(encoding="utf-8"))
        colors["status"]["error"] = "#f00f"
        colors["status"]["warning"] = "#00ff00aa"
        colors_path.write_text(json.dumps(colors, indent=2), encoding="utf-8")
        r_br = _run([sys.executable, adapter_py, str(design_dir), "--bridge-only"], cwd=str(temp_dir))
        t_css = (design_dir / "tokens/tokens.css").read_text(encoding="utf-8")
        if r_br.returncode != 0 or "--status-error-bg: rgba(255, 0, 0, 0.12);" not in t_css or "--status-warning-border: rgba(0, 255, 0, 0.25);" not in t_css:
            _log("Dynamic status alpha derivation in --bridge-only failed.", "FAIL")
            return False

        # 6. Pre-existing custom token preservation when BRIEF.md is absent
        iso_dir = temp_dir / "iso/.design"
        (iso_dir / "tokens").mkdir(parents=True)
        (iso_dir / "tokens/colors.json").write_text(json.dumps({"background": {"primary": "#112233"}, "custom": {"brand": "#445566"}}), encoding="utf-8")
        _run([sys.executable, adapter_py, str(iso_dir)], cwd=str(temp_dir / "iso"))
        preserved = json.loads((iso_dir / "tokens/colors.json").read_text(encoding="utf-8"))
        if preserved["background"]["primary"] != "#112233" or preserved["custom"]["brand"] != "#445566":
            _log("Pre-existing custom colors.json was overwritten.", "FAIL")
            return False

        _log("Scaffolding, BRIEF.md hard-guard, idempotency, and token preservation verified.", "PASS")
        return True
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def check_css_bridge_completeness() -> bool:
    _log("Verifying complete CSS/Tailwind bridge generation (including v1 bug fixes)...", "TEST")
    temp_dir = Path(tempfile.mkdtemp(prefix="v2_bridge_"))
    try:
        sys.path.insert(0, str(REPO_ROOT / "scripts"))
        import adapter

        design_dir = temp_dir / ".design"
        adapter.scaffold_reference(str(design_dir))

        tokens_css = (design_dir / "tokens/tokens.css").read_text(encoding="utf-8")
        for expected in (
            "--text-secondary:", "--accent-hover:", "--font-sans:",
            "--shadow-hairline:", "--shadow-sm:", "--shadow-md:", "--shadow-lg:",
            "--space-md:", "--gutter-desktop:", "--text-page-title-size:", "--text-body-line-height:",
        ):
            if expected not in tokens_css:
                _log(f"tokens.css missing '{expected}'.", "FAIL")
                return False

        adapter.generate_css_bridges(str(design_dir), "tailwind-v4", force=True)
        theme_css = (design_dir / "tokens/theme.css").read_text(encoding="utf-8")
        for expected in (
            "--color-text-secondary:", "--color-accent-hover:", "--font-sans:",
            "--shadow-hairline:", "--spacing-md:", "--font-size-page-title:",
        ):
            if expected not in theme_css:
                _log(f"theme.css missing '{expected}'.", "FAIL")
                return False

        adapter.generate_css_bridges(str(design_dir), "tailwind-v3", force=True)
        preset_js = (design_dir / "tokens/tailwind.preset.js").read_text(encoding="utf-8")
        for expected in ('"text-secondary"', '"accent-hover"', '"sans"', '"hairline"', '"page-title"', '"spacing"', '"fontSize"'):
            if expected not in preset_js:
                _log(f"tailwind.preset.js missing {expected}.", "FAIL")
                return False

        # Legacy typography.json compatibility: families.body must alias to --font-sans
        typo_path = design_dir / "tokens/typography.json"
        typo = json.loads(typo_path.read_text(encoding="utf-8"))
        typo["families"] = {"body": ["Pretendard", "sans-serif"]}
        typo_path.write_text(json.dumps(typo), encoding="utf-8")
        adapter.generate_css_bridges(str(design_dir), "tailwind-v4", force=True)
        if "--font-sans:" not in (design_dir / "tokens/tokens.css").read_text(encoding="utf-8"):
            _log("Legacy families.body did not generate --font-sans alias.", "FAIL")
            return False

        _log("CSS/Tailwind bridge completeness verified.", "PASS")
        return True
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def check_workspace_and_css_paths() -> bool:
    _log("Verifying framework detection, monorepo targeting, and CSS path resolution...", "TEST")
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    import adapter

    temp_dir = Path(tempfile.mkdtemp(prefix="v2_ws_"))
    try:
        matrix = [
            ({"next": "^14.0.0"}, "nextjs", None), ({"react": "^18.0.0"}, "react", None),
            ({"nuxt": "^3.0.0"}, "nuxt", None), ({"vue": "^3.3.0"}, "vue", None),
            ({"@sveltejs/kit": "^2.0.0"}, "sveltekit", None), ({"svelte": "^5.0.0"}, "svelte", None),
            ({"react": "^18.0.0", "vite": "^5.0.0"}, "react", "vite"), ({"vite": "^5.0.0"}, "unknown", "vite"),
            ({}, "unknown", None),
        ]
        for idx, (deps, fw, bt) in enumerate(matrix):
            cdir = temp_dir / f"case_{idx}"
            cdir.mkdir()
            (cdir / "package.json").write_text(json.dumps({"dependencies": deps}), encoding="utf-8")
            ctx = adapter.detect_project_context(base_dir=str(cdir))
            if ctx["framework"] != fw or ctx["build_tool"] != bt:
                _log(f"Framework detection mismatch for {deps}: {ctx}", "FAIL")
                return False

        mono = temp_dir / "mono"
        (mono / "apps/web/src/styles/deep").mkdir(parents=True)
        (mono / "apps/web/node_modules/pkg").mkdir(parents=True)
        (mono / "apps/docs").mkdir(parents=True)
        (mono / "package.json").write_text(json.dumps({"name": "mono", "devDependencies": {"tailwindcss": "^3.4.0"}}), encoding="utf-8")
        (mono / "apps/web/package.json").write_text(json.dumps({"name": "web", "dependencies": {"next": "^14.0.0"}}), encoding="utf-8")
        (mono / "apps/docs/package.json").write_text(json.dumps({"name": "docs", "dependencies": {"nuxt": "^3.0.0"}}), encoding="utf-8")
        (mono / "apps/web/tailwind.config.js").write_text("module.exports = {};", encoding="utf-8")
        (mono / "apps/web/node_modules/pkg/ignored.css").write_text("/* ignore */", encoding="utf-8")
        deep_css = mono / "apps/web/src/styles/deep/app.css"
        deep_css.write_text("/* app */", encoding="utf-8")

        mono_ctx = adapter.detect_project_context(base_dir=str(mono))
        if len(mono_ctx["ambiguous_apps"]) != 2:
            _log(f"Monorepo failed to report ambiguous apps: {mono_ctx}", "FAIL")
            return False

        web_ctx = adapter.detect_project_context(base_dir=str(mono), app_dir="apps/web")
        if web_ctx["framework"] != "nextjs" or web_ctx["style_engine"] != "tailwind-v3":
            _log(f"Monorepo --app targeting failed: {web_ctx}", "FAIL")
            return False

        paths = adapter.resolve_css_integration_paths(str(mono), str(mono / ".design"), subproject_dir="apps/web", custom_css=str(deep_css))
        if paths["import_preset"] != "../../.design/tokens/tailwind.preset.js" or paths["import_theme"] != "../../../../../.design/tokens/theme.css":
            _log(f"Monorepo relative CSS/preset paths wrong: {paths}", "FAIL")
            return False

        adapter_py = str(REPO_ROOT / "scripts/adapter.py")
        if _run([sys.executable, adapter_py, str(mono / ".design"), "--app", "apps/missing"], cwd=str(mono)).returncode == 0:
            _log("Invalid --app directory unexpectedly succeeded.", "FAIL")
            return False

        _log("Workspace monorepo and CSS path resolution verified.", "PASS")
        return True
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def check_linter_and_capture_cli() -> bool:
    _log("Testing objective lint_ui.py rules and capture_ui.py --html CLI...", "TEST")
    linter_py = str(REPO_ROOT / "scripts/lint_ui.py")
    capture_py = str(REPO_ROOT / "scripts/capture_ui.py")
    temp_dir = Path(tempfile.mkdtemp(prefix="v2_lint_"))
    try:
        # 1. All 7 ERROR + 2 WARN objective rules
        bad_tsx = temp_dir / "bad_objective.tsx"
        bad_tsx.write_text(
            'export function Bad() {\n'
            '  return (\n'
            '    <div className="text-[#6366f1]" onClick={() => {}}>\n'
            '      <meta name="viewport" content="width=device-width, user-scalable=no" />\n'
            '      <img src="/a.png" />\n'
            '      <button><svg /></button>\n'
            '      <input type="text" className="outline-none transition-all" onPaste={(e) => e.preventDefault()} />\n'
            '    </div>\n'
            '  );\n'
            '}\n',
            encoding="utf-8",
        )
        res_bad = _run([sys.executable, linter_py, str(bad_tsx)])
        if res_bad.returncode == 0:
            _log("lint_ui.py failed to exit nonzero on objective ERROR violations.", "FAIL")
            return False
        expected_rules = (
            "hardcoded-hex", "a11y-naked-outline-none", "a11y-missing-alt",
            "a11y-non-semantic-interactive", "a11y-icon-button-missing-label",
            "ux-paste-blocking", "ux-viewport-zoom-disabled",
            "layout-thrashing-animation", "ux-form-control-unlabeled",
        )
        missing_rules = [r for r in expected_rules if r not in res_bad.stdout]
        if missing_rules:
            _log(f"lint_ui.py missed objective rules: {missing_rules}\n{res_bad.stdout}", "FAIL")
            return False
        if "bg-background" not in res_bad.stdout or "bg-surface" not in res_bad.stdout:
            _log(f"lint_ui.py hardcoded-hex suggestion missing semantic bg tokens:\n{res_bad.stdout}", "FAIL")
            return False

        # 2. Deleted aesthetic taste rules must produce ZERO warnings/errors
        aesthetic_tsx = temp_dir / "aesthetic_ok.tsx"
        aesthetic_tsx.write_text(
            'export function Editorial() {\n'
            '  return (\n'
            '    <section className="bg-gradient-to-r border-b shadow-purple-500/20">\n'
            '      <span className="uppercase tracking-widest italic bg-clip-text text-transparent">Supercharge</span>\n'
            '      <p className="bg-slate-900"><span>✨</span> Editorial copy</p>\n'
            '    </section>\n'
            '  );\n'
            '}\n',
            encoding="utf-8",
        )
        res_aes = _run([sys.executable, linter_py, str(aesthetic_tsx)])
        if res_aes.returncode != 0 or "Findings: 0 errors (blocking), 0 warnings." not in res_aes.stdout:
            _log(f"lint_ui.py still emits deleted aesthetic warnings:\n{res_aes.stdout}", "FAIL")
            return False

        # 3. Clean file with commented hex and multiline valid input
        clean_tsx = temp_dir / "clean.tsx"
        clean_tsx.write_text(
            '// comment #6366f1\n'
            '/* block #123456 */\n'
            '<input\n  id="email"\n  className="outline-none focus-visible:ring-2"\n/>\n',
            encoding="utf-8",
        )
        res_clean = _run([sys.executable, linter_py, str(clean_tsx)])
        if res_clean.returncode != 0 or "Findings: 0 errors (blocking), 0 warnings." not in res_clean.stdout:
            _log(f"lint_ui.py falsely flagged clean file:\n{res_clean.stdout}", "FAIL")
            return False

        # 4. Vanilla CSS transition: all 및 안전 속성 구분 검증
        bad_css = temp_dir / "thrash.css"
        bad_css.write_text(
            ".btn { transition: all 0.2s ease; }\n"
            ".box { transition-property: all; }\n",
            encoding="utf-8",
        )
        res_css_warn = _run([sys.executable, linter_py, str(bad_css)])
        if res_css_warn.returncode != 0 or "Findings: 0 errors (blocking), 2 warnings." not in res_css_warn.stdout:
            _log(f"lint_ui.py failed to flag Vanilla CSS transition: all:\n{res_css_warn.stdout}", "FAIL")
            return False

        good_css = temp_dir / "safe.css"
        good_css.write_text(
            ".btn { transition: transform 200ms ease-out, opacity 200ms ease-out; }\n",
            encoding="utf-8",
        )
        res_css_ok = _run([sys.executable, linter_py, str(good_css)])
        if res_css_ok.returncode != 0 or "Findings: 0 errors (blocking), 0 warnings." not in res_css_ok.stdout:
            _log(f"lint_ui.py falsely flagged safe CSS transition:\n{res_css_ok.stdout}", "FAIL")
            return False

        # 5. capture_ui.py smoke checks (URL advisory + local HTML style tile + --with-folds mode)
        if _run([sys.executable, capture_py, "--allow-missing", "--advisory"]).returncode != 0:
            _log("capture_ui.py --allow-missing --advisory failed.", "FAIL")
            return False
        tiles_html = temp_dir / "tiles.html"
        tiles_html.write_text("<!doctype html><html><body style='min-height:1800px'><h1>Style Tile A</h1></body></html>", encoding="utf-8")
        res_html = _run([sys.executable, capture_py, "--html", str(tiles_html), "--desktop-only", "--skip-audit", "--allow-missing", "--with-folds"])
        if res_html.returncode != 0:
            _log(f"capture_ui.py --html --with-folds mode failed:\n{res_html.stderr}", "FAIL")
            return False

        _log("Objective linter (7 ERROR / 2 WARN, Vanilla CSS transition: all, zero aesthetic noise) and capture_ui.py --html verified.", "PASS")
        return True
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def main() -> None:
    print("=" * 60)
    print("init-design-reference v2: Integrity & Architecture Check")
    print("=" * 60)
    checks = (
        check_python_syntax,
        check_v2_layout_and_json,
        check_decoupled_architecture,
        check_scaffold_and_brief_hard_guard,
        check_css_bridge_completeness,
        check_workspace_and_css_paths,
        check_linter_and_capture_cli,
    )
    for fn in checks:
        if not fn():
            print("=" * 60)
            print("[SUMMARY] INTEGRITY CHECKS FAILED.")
            sys.exit(1)
    print("=" * 60)
    print("[SUMMARY] ALL INTEGRITY CHECKS PASSED.")
    sys.exit(0)


if __name__ == "__main__":
    main()
