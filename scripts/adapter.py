#!/usr/bin/env python3
"""Design reference scaffolder, CSS/Tailwind bridge generator, and BRIEF spec hard-guard."""

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

_SCRIPT_DIR = Path(__file__).resolve().parent
_TEMPLATES_DIR = _SCRIPT_DIR.parent / "templates"
_IGNORED_SCAN_DIRS = {
    "node_modules", "dist", "build", "reference", ".design",
    "public", ".next", ".nuxt", "coverage",
}
_STD_CSS_CANDIDATES = (
    "src/index.css", "src/app/globals.css", "src/globals.css",
    "src/main.css", "src/styles.css", "src/style.css",
    "app/globals.css", "index.css", "styles.css", "style.css",
)
_TAILWIND_CONFIGS = (
    "tailwind.config.js", "tailwind.config.ts",
    "tailwind.config.cjs", "tailwind.config.mjs",
)
_HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def _load_json(path):
    """JSON 파일을 로드하고 파싱 실패 시 None을 반환."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def _inspect_package_json(pkg_path):
    """package.json 의존성으로 프레임워크·번들러·스타일 엔진을 판별."""
    pkg = _load_json(pkg_path)
    if not isinstance(pkg, dict):
        return None
    deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}

    fw = "unknown"
    for pkg_name, label in (
        ("next", "nextjs"), ("nuxt", "nuxt"), ("@sveltejs/kit", "sveltekit"),
        ("svelte", "svelte"), ("vue", "vue"), ("react", "react"),
    ):
        if pkg_name in deps:
            fw = label
            break

    style = "css"
    if "@tailwindcss/postcss" in deps or "@tailwindcss/vite" in deps:
        style = "tailwind-v4"
    elif "tailwindcss" in deps:
        tw_ver = str(deps.get("tailwindcss", "")).strip()
        style = "tailwind-v4" if re.match(r"^[\^~>=]?\s*4\.", tw_ver) else "tailwind-v3"
    elif "@pandacss/dev" in deps:
        style = "pandacss"

    return {
        "framework": fw,
        "build_tool": "vite" if "vite" in deps else None,
        "style_engine": style,
    }


def detect_project_context(base_dir=".", app_dir=None):
    """단일 앱 또는 워크스페이스 모노레포의 프레임워크와 스타일 엔진을 탐지."""
    base_path = Path(base_dir)
    ctx = {
        "framework": "unknown", "build_tool": None, "style_engine": "css",
        "has_package_json": False, "subproject_dir": None, "ambiguous_apps": [],
    }
    root_pkg = base_path / "package.json"
    root_info = _inspect_package_json(root_pkg) if root_pkg.is_file() else None

    if app_dir:
        clean_app = app_dir.replace("\\", "/").strip("./")
        app_path = base_path / clean_app
        if not app_path.is_dir():
            raise FileNotFoundError(f"Specified --app directory does not exist: '{clean_app}'")
        sub_pkg = app_path / "package.json"
        if not sub_pkg.is_file():
            raise FileNotFoundError(f"Specified --app directory does not contain package.json: '{clean_app}'")

        ctx["subproject_dir"] = clean_app
        sub_info = _inspect_package_json(sub_pkg)
        if sub_info:
            ctx.update(sub_info, has_package_json=True)
        # 워크스페이스 하위 앱에 빠진 도구 의존성을 루트 package.json에서 보완
        if root_info:
            ctx["has_package_json"] = True
            if ctx["framework"] == "unknown" and root_info["framework"] != "unknown":
                ctx["framework"] = root_info["framework"]
            if not ctx["build_tool"] and root_info["build_tool"]:
                ctx["build_tool"] = root_info["build_tool"]
            if ctx["style_engine"] == "css" and root_info["style_engine"] != "css":
                ctx["style_engine"] = root_info["style_engine"]
    else:
        discovered, ui_apps = [], []
        for s_dir in ("apps", "packages"):
            parent = base_path / s_dir
            if not parent.is_dir():
                continue
            for entry in sorted(parent.iterdir()):
                sub_pkg = entry / "package.json"
                if entry.is_dir() and sub_pkg.is_file():
                    rel = f"{s_dir}/{entry.name}"
                    discovered.append(rel)
                    info = _inspect_package_json(sub_pkg)
                    if info and (info["framework"] != "unknown" or info["style_engine"] != "css"):
                        ui_apps.append((rel, info))

        if root_info and root_info["framework"] != "unknown":
            ctx.update(root_info, has_package_json=True)
            if ui_apps:
                ctx["ambiguous_apps"] = [rel for rel, _ in ui_apps]
        elif len(ui_apps) == 1:
            rel, info = ui_apps[0]
            ctx.update(info, subproject_dir=rel, has_package_json=True)
            if ctx["style_engine"] == "css" and root_info and root_info["style_engine"] != "css":
                ctx["style_engine"] = root_info["style_engine"]
        elif len(ui_apps) > 1:
            ctx["ambiguous_apps"] = [rel for rel, _ in ui_apps]
            ctx["has_package_json"] = True
            fws = {info["framework"] for _, info in ui_apps}
            if len(fws) == 1:
                ctx["framework"] = next(iter(fws))
        elif len(discovered) == 1 and not root_info:
            info = _inspect_package_json(base_path / discovered[0] / "package.json")
            ctx["subproject_dir"] = discovered[0]
            ctx["has_package_json"] = True
            if info:
                ctx.update(info)
        elif root_info:
            ctx.update(root_info, has_package_json=True)

    # package.json에 명시되지 않은 Tailwind v3 설정 파일 폴백 탐지
    if ctx["style_engine"] == "css":
        roots = [base_path / ctx["subproject_dir"]] if ctx.get("subproject_dir") else []
        roots.append(base_path)
        for root in roots:
            if any((root / cfg).is_file() for cfg in _TAILWIND_CONFIGS):
                ctx["style_engine"] = "tailwind-v3"
                break
    return ctx


def resolve_css_integration_paths(project_base, target_dir, subproject_dir=None, custom_css=None):
    """전역 CSS 진입점과 Tailwind 설정 경로를 탐색하고 토큰 상대 경로를 계산."""
    base_path = Path(project_base).resolve()
    target_path = Path(target_dir).resolve()
    roots = [base_path / subproject_dir] if subproject_dir else []
    roots.append(base_path)

    is_inferred, ambiguous = False, False
    if custom_css:
        chosen = Path(custom_css) if os.path.isabs(custom_css) else base_path / custom_css
        is_inferred = not chosen.exists()
        candidates = [os.path.relpath(chosen, base_path).replace("\\", "/")]
    else:
        std_found = [r / name for r in roots for name in _STD_CSS_CANDIDATES if (r / name).is_file()]
        std_found = list(dict.fromkeys(std_found))
        if std_found:
            chosen = std_found[0]
            ambiguous = len(std_found) > 1
            candidates = [os.path.relpath(c, base_path).replace("\\", "/") for c in std_found]
        else:
            scanned = []
            for r in roots:
                if not r.is_dir():
                    continue
                for cur, dirs, files in os.walk(r):
                    # 불필요 디렉토리와 깊이 3 초과 하위는 진입 전에 차단
                    dirs[:] = [
                        d for d in sorted(dirs)
                        if not d.startswith(".") and d not in _IGNORED_SCAN_DIRS
                    ]
                    rel = os.path.relpath(cur, r)
                    depth = 0 if rel == "." else len(rel.split(os.sep))
                    if depth >= 3:
                        dirs[:] = []
                    for fn in sorted(files):
                        if fn.endswith(".css"):
                            scanned.append(Path(cur) / fn)
            scanned = list(dict.fromkeys(scanned))
            if scanned:
                chosen = scanned[0]
                ambiguous = len(scanned) > 1
                candidates = [os.path.relpath(c, base_path).replace("\\", "/") for c in scanned]
            else:
                chosen = roots[0] / "src/index.css"
                is_inferred = True
                candidates = [os.path.relpath(chosen, base_path).replace("\\", "/")]

    tw_dir = next((r for r in roots if any((r / cfg).is_file() for cfg in _TAILWIND_CONFIGS)), roots[0])
    css_dir = chosen.resolve().parent
    tokens_dir = target_path / "tokens"

    def _rel(dst, src_dir):
        p = os.path.relpath(dst, src_dir).replace("\\", "/")
        return p if p.startswith(".") else f"./{p}"

    return {
        "display_entry": os.path.relpath(chosen, base_path).replace("\\", "/"),
        "is_inferred": is_inferred,
        "ambiguous": ambiguous,
        "candidates": candidates,
        "import_theme": _rel(tokens_dir / "theme.css", css_dir),
        "import_tokens": _rel(tokens_dir / "tokens.css", css_dir),
        "import_preset": _rel(tokens_dir / "tailwind.preset.js", tw_dir.resolve()),
        "tailwind_cfg_dir": os.path.relpath(tw_dir, base_path).replace("\\", "/"),
    }


def hex_to_rgba(hex_code, alpha):
    """3·4·6·8자리 HEX 색상을 지정 알파값의 rgba() 문자열로 변환."""
    h = str(hex_code).lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    elif len(h) == 8:
        h = h[:6]
    try:
        return f"rgba({int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}, {alpha})"
    except Exception:
        return str(hex_code)


def _to_kebab(s):
    return re.sub(r"([A-Z])", r"-\1", s).lower().lstrip("-")


def _safe_copy(src, dst, force=False):
    if dst.exists() and not force:
        print(f"Skipped existing: {dst}")
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    print(f"Created: {dst}")
    return True


def _safe_write(dst, content, force=False):
    if dst.exists() and not force:
        print(f"Skipped existing: {dst}")
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Created: {dst}")
    return True


def _update_gitignore(target_dir):
    project_base = Path(target_dir).resolve().parent
    gi_path = project_base / ".gitignore"
    clean_dir = os.path.relpath(Path(target_dir).resolve(), project_base).replace("\\", "/").strip("./")
    marker = f"{clean_dir}/screenshots/*"
    tile_rule = f"{clean_dir}/style-tiles/*.png"
    block = f"\n# Design Reference\n{marker}\n!{clean_dir}/screenshots/.gitkeep\n{tile_rule}\n"

    if gi_path.is_file():
        content = gi_path.read_text(encoding="utf-8")
        additions = []
        if marker not in content:
            additions.append(block)
        elif tile_rule not in content:
            additions.append(f"{tile_rule}\n")
        if additions:
            with open(gi_path, "a", encoding="utf-8") as f:
                f.write("".join(additions))
            print("Updated .gitignore with design artifact exclusion rules.")
    else:
        gi_path.write_text(block.lstrip(), encoding="utf-8")
        print(f"Created {gi_path} with design artifact exclusion rules.")


def generate_css_bridges(target_dir, style_engine, force=False):
    """JSON 토큰으로부터 tokens.css 및 Tailwind v4/v3 브리지 파일을 생성."""
    tokens_dir = Path(target_dir) / "tokens"
    colors = _load_json(tokens_dir / "colors.json") or {}
    shadows = _load_json(tokens_dir / "shadows.json") or {}
    typography = _load_json(tokens_dir / "typography.json") or {}
    spacing = _load_json(tokens_dir / "spacing.json") or {}
    radii = _load_json(tokens_dir / "radii.json") or {}
    motion = _load_json(tokens_dir / "motion.json") or {}

    bg = colors.get("background", {})
    txt = colors.get("text", {})
    acc = colors.get("accent", {})
    brd = colors.get("border", {})
    st = colors.get("status", {})

    bg_primary = bg.get("primary", "#ffffff")
    bg_surface = bg.get("surface", "#fafafa")
    bg_secondary = bg.get("secondary", "#f4f4f5")
    text_primary = txt.get("primary", "#18181b")
    text_secondary = txt.get("secondary", "#52525b")
    text_muted = txt.get("muted", "#71717a")
    accent_primary = acc.get("primary", "#18181b")
    accent_hover = acc.get("hover", "#27272a")
    accent_fg = acc.get(
        "foreground",
        "#09090b" if accent_primary.lower() in {"#f4f4f5", "#ffffff", "#fafafa", "#e4e4e7"} else "#ffffff",
    )
    border_default = brd.get("default", "#e4e4e7")
    border_subtle = brd.get("subtle", "#f4f4f5")
    border_strong = brd.get("strong", "#d4d4d8")
    st_err, st_ok, st_warn, st_info = (
        st.get("error", "#b91c1c"), st.get("success", "#15803d"),
        st.get("warning", "#b45309"), st.get("info", "#1d4ed8"),
    )

    font_imports = typography.get("imports", [])
    families = dict(typography.get("families", {}))
    # 레거시 토큰(body 키만 정의) 호환을 위해 --font-sans 별칭 보장
    if "sans" not in families and "body" in families:
        families["sans"] = families["body"]
    typo_roles = typography.get("roles", {})
    sp_scale = spacing.get("scale", {})
    sp_gutter = spacing.get("gutter", {})

    color_vars = {
        "background": bg_primary, "surface": bg_surface, "surface-secondary": bg_secondary,
        "foreground": text_primary, "text-secondary": text_secondary, "muted": text_muted,
        "accent": accent_primary, "accent-hover": accent_hover, "accent-foreground": accent_fg,
        "primary": accent_primary, "primary-foreground": accent_fg,
        "border": border_default, "border-default": border_default,
        "border-subtle": border_subtle, "border-strong": border_strong,
        "danger": st_err, "danger-foreground": "#ffffff",
        "status-error": st_err, "status-error-bg": hex_to_rgba(st_err, 0.12), "status-error-border": hex_to_rgba(st_err, 0.25),
        "status-success": st_ok, "status-success-bg": hex_to_rgba(st_ok, 0.12), "status-success-border": hex_to_rgba(st_ok, 0.25),
        "status-warning": st_warn, "status-warning-bg": hex_to_rgba(st_warn, 0.12), "status-warning-border": hex_to_rgba(st_warn, 0.25),
        "status-info": st_info, "skeleton": bg_surface, "skeleton-subtle": bg_primary,
    }

    # 1. 표준 CSS Custom Properties (tokens.css)
    css_lines = ["/* Generated by init-design-reference v2 adapter */"]
    css_lines.extend(f'@import url("{u}");' for u in font_imports)
    css_lines.extend(["", ":root {"])
    css_lines.extend(f"  --{k}: {v};" for k, v in color_vars.items())
    for fk, flist in families.items():
        css_lines.append(f'  --font-{fk}: {", ".join(f"\"{f}\"" if " " in f else f for f in flist)};')
    css_lines.extend(f"  --shadow-{k}: {v};" for k, v in shadows.items())
    css_lines.extend(f"  --radius-{k}: {v};" for k, v in radii.items())
    css_lines.extend(f"  --space-{k}: {v};" for k, v in sp_scale.items())
    css_lines.extend(f"  --gutter-{k}: {v};" for k, v in sp_gutter.items())
    for r_name, r_val in typo_roles.items():
        rk = _to_kebab(r_name)
        for prop, css_prop in (("size", "size"), ("weight", "weight"), ("lineHeight", "line-height"), ("letterSpacing", "letter-spacing")):
            if prop in r_val:
                css_lines.append(f"  --text-{rk}-{css_prop}: {r_val[prop]};")
    css_lines.extend(f"  --duration-{k}: {v};" for k, v in motion.get("duration", {}).items())
    css_lines.extend(f"  --ease-{k}: {v};" for k, v in motion.get("easing", {}).items())
    css_lines.append("}\n")
    _safe_write(tokens_dir / "tokens.css", "\n".join(css_lines), force=force)

    # 2. Tailwind v4 @theme 브리지
    if style_engine == "tailwind-v4":
        th_lines = ["/* Tailwind v4 @theme bridge */"]
        th_lines.extend(f'@import url("{u}");' for u in font_imports)
        th_lines.extend(['@import "./tokens.css";', "", "@theme {"])
        th_lines.extend(f"  --color-{k}: var(--{k});" for k in color_vars)
        for fk, flist in families.items():
            th_lines.append(f'  --font-{fk}: {", ".join(f"\"{f}\"" if " " in f else f for f in flist)};')
        th_lines.extend(f"  --shadow-{k}: var(--shadow-{k});" for k in shadows)
        th_lines.extend(f"  --radius-{k}: var(--radius-{k});" for k in radii)
        th_lines.extend(f"  --spacing-{k}: var(--space-{k});" for k in sp_scale)
        for r_name in typo_roles:
            rk = _to_kebab(r_name)
            th_lines.extend([
                f"  --font-size-{rk}: var(--text-{rk}-size);",
                f"  --font-weight-{rk}: var(--text-{rk}-weight);",
                f"  --line-height-{rk}: var(--text-{rk}-line-height);",
                f"  --letter-spacing-{rk}: var(--text-{rk}-letter-spacing);",
            ])
        th_lines.extend(f"  --duration-{k}: var(--duration-{k});" for k in motion.get("duration", {}))
        th_lines.extend(f"  --ease-{k}: var(--ease-{k});" for k in motion.get("easing", {}))
        th_lines.append("}\n")
        _safe_write(tokens_dir / "theme.css", "\n".join(th_lines), force=force)

    # 3. Tailwind v3 preset 브리지
    elif style_engine == "tailwind-v3":
        preset = {
            "theme": {
                "extend": {
                    "fontFamily": {fk: [f"var(--font-{fk})"] for fk in families},
                    "fontSize": {
                        _to_kebab(rn): [
                            f"var(--text-{_to_kebab(rn)}-size)",
                            {
                                "lineHeight": f"var(--text-{_to_kebab(rn)}-line-height)",
                                "letterSpacing": f"var(--text-{_to_kebab(rn)}-letter-spacing)",
                                "fontWeight": f"var(--text-{_to_kebab(rn)}-weight)",
                            },
                        ]
                        for rn in typo_roles
                    },
                    "spacing": {k: f"var(--space-{k})" for k in sp_scale},
                    "colors": {k: f"var(--{k})" for k in color_vars},
                    "borderRadius": {k: f"var(--radius-{k})" for k in radii},
                    "transitionDuration": {k: f"var(--duration-{k})" for k in motion.get("duration", {})},
                    "transitionTimingFunction": {k: f"var(--ease-{k})" for k in motion.get("easing", {})},
                    "boxShadow": {k: f"var(--shadow-{k})" for k in shadows},
                }
            }
        }
        js = f"/** Tailwind v3 preset bridge */\nmodule.exports = {json.dumps(preset, indent=2)};\n"
        _safe_write(tokens_dir / "tailwind.preset.js", js, force=force)


def resolve_design_target(custom_target=None):
    if custom_target:
        return custom_target
    if os.path.exists(".design"):
        return ".design"
    if os.path.exists("reference"):
        return "reference"
    return ".design"


def _expected_brief_headers():
    """템플릿 BRIEF.md에서 필수 H2 헤더를 동적 추출해 하드코딩 중복 방지."""
    tpl_brief = _TEMPLATES_DIR / "root" / "BRIEF.md"
    if tpl_brief.is_file():
        headers = re.findall(r"^##\s+[1-7]\.\s+.+$", tpl_brief.read_text(encoding="utf-8"), re.MULTILINE)
        if len(headers) == 7:
            return headers
    return None


def verify_design_spec(target_dir=None):
    """v2 하드가드: BRIEF.md 7개 섹션, 미정([TBD]) 0건, 핵심 토큰 유효성을 검증."""
    resolved = Path(resolve_design_target(target_dir))
    brief_path = resolved / "BRIEF.md"
    if not brief_path.is_file():
        print(f"[HARD-GUARD FAIL] {brief_path} does not exist.", file=sys.stderr)
        return False

    brief_text = brief_path.read_text(encoding="utf-8")
    expected_headers = _expected_brief_headers()
    if expected_headers:
        missing = [h for h in expected_headers if h not in brief_text]
        if missing:
            print(f"[HARD-GUARD FAIL] {brief_path} missing required sections: {', '.join(missing)}", file=sys.stderr)
            return False
    else:
        found_nums = set(re.findall(r"^##\s+([1-7])\.\s+\S+", brief_text, re.MULTILINE))
        if len(found_nums) < 7:
            print(f"[HARD-GUARD FAIL] {brief_path} must contain all 7 numbered sections (## 1. through ## 7.).", file=sys.stderr)
            return False

    if re.search(r"\[TBD\]|<!--\s*TBD\s*-->", brief_text, re.IGNORECASE):
        print(f"[HARD-GUARD FAIL] {brief_path} still contains unresolved [TBD] placeholders.", file=sys.stderr)
        return False

    tokens_dir = resolved / "tokens"
    colors = _load_json(tokens_dir / "colors.json")
    if not isinstance(colors, dict):
        print(f"[HARD-GUARD FAIL] Invalid or missing {tokens_dir / 'colors.json'}.", file=sys.stderr)
        return False

    required_colors = (
        ("background", "primary"), ("background", "surface"),
        ("text", "primary"), ("text", "secondary"), ("text", "muted"),
        ("accent", "primary"), ("border", "default"),
    )
    for sec, key in required_colors:
        val = colors.get(sec, {}).get(key)
        if not val or not _HEX_RE.match(str(val)):
            print(f"[HARD-GUARD FAIL] colors.json invalid or missing '{sec}.{key}' ({val}).", file=sys.stderr)
            return False

    typo = _load_json(tokens_dir / "typography.json")
    fams = typo.get("families", {}) if isinstance(typo, dict) else {}
    sans_stack = fams.get("sans") or fams.get("body")
    if not isinstance(sans_stack, list) or not sans_stack:
        print(f"[HARD-GUARD FAIL] typography.json requires non-empty families.sans (or body).", file=sys.stderr)
        return False

    radii = _load_json(tokens_dir / "radii.json")
    spacing = _load_json(tokens_dir / "spacing.json")
    if not isinstance(radii, dict) or not radii:
        print(f"[HARD-GUARD FAIL] Invalid or missing {tokens_dir / 'radii.json'}.", file=sys.stderr)
        return False
    if not isinstance(spacing, dict) or not isinstance(spacing.get("scale"), dict):
        print(f"[HARD-GUARD FAIL] spacing.json must define a 'scale' object.", file=sys.stderr)
        return False

    print(f"[HARD-GUARD PASS] BRIEF.md and tokens in '{resolved}' are complete and valid.")
    return True


def scaffold_reference(target_dir=None, force=False, app_dir=None, css_entry=None):
    """스캐폴딩 실행: 중립 토큰과 BRIEF.md 템플릿을 복사하고 CSS 브리지를 생성."""
    target_path = Path(resolve_design_target(target_dir))
    if not _TEMPLATES_DIR.is_dir():
        print(f"Error: Templates directory not found at {_TEMPLATES_DIR}", file=sys.stderr)
        sys.exit(1)

    for sub in ("screenshots", "style-tiles", "tokens"):
        (target_path / sub).mkdir(parents=True, exist_ok=True)
        if sub in ("screenshots", "style-tiles"):
            gk = target_path / sub / ".gitkeep"
            if not gk.exists() or force:
                gk.write_text("", encoding="utf-8")

    tok_src = _TEMPLATES_DIR / "tokens"
    if tok_src.is_dir():
        for f in sorted(tok_src.iterdir()):
            if f.is_file():
                _safe_copy(f, target_path / "tokens" / f.name, force=force)

    brief_src = _TEMPLATES_DIR / "root" / "BRIEF.md"
    if brief_src.is_file():
        _safe_copy(brief_src, target_path / "BRIEF.md", force=force)

    _update_gitignore(target_path)
    project_base = target_path.resolve().parent
    try:
        ctx = detect_project_context(base_dir=project_base, app_dir=app_dir)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    generate_css_bridges(target_path, ctx["style_engine"], force=force)

    sub_info = f" (detected in ./{ctx['subproject_dir']})" if ctx.get("subproject_dir") else ""
    bt_info = f" (build_tool={ctx['build_tool']})" if ctx.get("build_tool") else ""
    print(f"\nScaffolding complete in: {target_path.resolve()}")
    print(f"Detected Environment: Framework={ctx['framework']}, StyleEngine={ctx['style_engine']}{sub_info}{bt_info}")
    if ctx.get("ambiguous_apps"):
        print(f"Notice: Multiple workspace apps detected: [{', '.join(ctx['ambiguous_apps'])}]. Pass '--app <dir>' to target one.")

    paths = resolve_css_integration_paths(project_base, target_path, subproject_dir=ctx.get("subproject_dir"), custom_css=css_entry)
    entry = paths["display_entry"]
    hint = " (inferred; adjust if your CSS location differs)" if paths["is_inferred"] else ""
    if paths.get("ambiguous"):
        print(f"Notice: Multiple CSS candidates found: [{', '.join(paths['candidates'])}]. Pass '--css <path>' to confirm.")

    clean_target = str(target_path).replace("\\", "/").strip("./")
    if ctx["style_engine"] == "tailwind-v4":
        print(f"Integration: Generated {clean_target}/tokens/theme.css. Add '@import \"{paths['import_theme']}\";' at Line 1 of {entry}{hint}.")
    elif ctx["style_engine"] == "tailwind-v3":
        print(f"Integration: Generated {clean_target}/tokens/tailwind.preset.js. Add 'presets: [require(\"{paths['import_preset']}\")]' to tailwind.config.js, and import '{paths['import_tokens']}' in {entry}{hint}.")
    else:
        print(f"Integration: Generated {clean_target}/tokens/tokens.css. Add '@import \"{paths['import_tokens']}\";' to {entry}{hint}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scaffold Brief-First UI design tokens and CSS/Tailwind bridges")
    parser.add_argument("target", nargs="?", default=None, help="Target directory (default: .design or reference fallback)")
    parser.add_argument("-f", "--force", action="store_true", help="Force overwrite existing template files")
    parser.add_argument("--app", default=None, help="Subproject directory path in a monorepo (e.g. 'apps/web')")
    parser.add_argument("--css", default=None, help="Explicit CSS entrypoint file path (e.g. 'src/styles/main.css')")
    parser.add_argument("--verify-spec", action="store_true", help="Verify BRIEF.md completeness and token validity")
    parser.add_argument("--bridge-only", action="store_true", help="Regenerate CSS and Tailwind bridges from tokens")
    args = parser.parse_args()

    if args.verify_spec:
        sys.exit(0 if verify_design_spec(args.target) else 1)

    if args.bridge_only:
        target = resolve_design_target(args.target)
        project_base = Path(target).resolve().parent
        try:
            ctx = detect_project_context(base_dir=project_base, app_dir=args.app)
        except FileNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        generate_css_bridges(target, ctx["style_engine"], force=True)
        print(f"Regenerated CSS bridges for '{target}'.")
        sys.exit(0)

    scaffold_reference(args.target, force=args.force, app_dir=args.app, css_entry=args.css)
