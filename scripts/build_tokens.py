#!/usr/bin/env python3
"""Génère les déclinaisons de chaque charte depuis design-system/brands/<marque>/tokens.json + BRAND.md.

Sorties par charte (ne jamais les éditer à la main), dans design-system/brands/<marque>/ :
  DESIGN.md                lu par Hallmark (corps) et HyperFrames (frontmatter YAML)
  build/tokens.css         variables CSS : web, HyperFrames, slides
  build/theme.ts           objet thème Remotion (couleurs, polices, easings, springs)
  build/brand.json         charte pour ffmpeg-skill (--brand brand.json)
  build/shorts-theme.json  thème pour remotion-shorts-skill

Usage : python3 scripts/build_tokens.py [--brand perso] [--check]
  sans --brand : toutes les chartes ; --check : échoue si une sortie est périmée
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRANDS = ROOT / "design-system" / "brands"
HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
SHORTS_FONTS = {"Anton", "Poppins", "Inter"}
GENERATED = "Généré par scripts/build_tokens.py depuis design-system/brands/<marque>/tokens.json — ne pas éditer."


def luminance(hex_: str) -> float:
    def ch(c: int) -> float:
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def validate(t: dict) -> list[str]:
    errors, warns = [], []
    for k in ("paper", "ink", "accent", "accent-ink", "muted", "rule"):
        if k not in t["color"]:
            errors.append(f"color.{k} manquant")
    for k, v in t["color"].items():
        if not HEX.match(v):
            errors.append(f"color.{k} = {v!r} : attendu #RRGGBB")
    if errors:
        raise SystemExit("tokens.json invalide :\n  - " + "\n  - ".join(errors))
    c = t["color"]
    for fg, bg, floor in (("ink", "paper", 7.0), ("accent-ink", "accent", 4.5), ("muted", "paper", 4.5)):
        r = contrast(c[fg], c[bg])
        if r < floor:
            warns.append(f"contraste {fg}/{bg} = {r:.1f}:1 (< {floor}:1)")
    if t["font"]["display"].get("shorts", "Inter") not in SHORTS_FONTS:
        errors.append(f"font.display.shorts doit être l'une de {sorted(SHORTS_FONTS)}")
    if errors:
        raise SystemExit("tokens.json invalide :\n  - " + "\n  - ".join(errors))
    return warns


def font_stack(f: dict) -> str:
    return f'"{f["family"]}", {f["fallback"]}'


def bezier(e: dict) -> str:
    return "cubic-bezier(" + ", ".join(str(x) for x in e["bezier"]) + ")"


def asset_name(path: str | None) -> str | None:
    """Les fichiers de marque sont copiés dans <projet>/assets/{fonts,logos}/ par new_project.py."""
    if not path:
        return None
    p = Path(path)
    sub = "fonts" if p.suffix.lower() in {".ttf", ".otf", ".woff", ".woff2"} else "logos"
    return f"assets/{sub}/{p.name}"


def build_css(t: dict) -> str:
    c, f, m, v = t["color"], t["font"], t["motion"], t["video"]
    lines = [f"/* {GENERATED} */"]
    for role, spec in f.items():
        if spec.get("file"):
            lines.append(f'@font-face {{ font-family: "{spec["family"]}"; src: url("{asset_name(spec["file"])}"); '
                         f'font-weight: {spec["weight"]}; font-display: block; }}')
    lines.append(":root {")
    lines += [f"  --color-{k}: {val};" for k, val in c.items()]
    lines += [f"  --font-{role}: {font_stack(spec)};" for role, spec in f.items()]
    lines += [f"  --weight-{role}: {spec['weight']};" for role, spec in f.items()]
    lines += [f"  --radius-{k}: {val}px;" for k, val in t["radius"].items()]
    lines.append(f"  --space-unit: {t['space']['unit_px']}px;")
    lines += [f"  --ease-{k}: {bezier(e)};" for k, e in m["easing"].items()]
    lines += [f"  --dur-{k}: {val}s;" for k, val in m["duration_s"].items()]
    lines.append(f"  --stagger: {m['stagger_s']}s;")
    lines.append(f"  --safe-action: {v['safe']['action']};")
    lines.append(f"  --safe-title: {v['safe']['title']};")
    ts = t["type_scale"]
    lines += [f"  --type-video-{k.split('_')[1]}: {ts[k]}cqw;" for k in ("video_hero_cqw", "video_title_cqw", "video_body_cqw")]
    lines.append(f"  --frame-pad: {t['space']['frame_pad_cqw']}cqw;")
    lines.append("}")
    return "\n".join(lines) + "\n"


def build_ts(t: dict) -> str:
    c, f, m, v = t["color"], t["font"], t["motion"], t["video"]
    camel = lambda s: re.sub(r"-(\w)", lambda x: x.group(1).upper(), s)  # noqa: E731
    colors = ",\n".join(f'    {camel(k)}: "{val}"' for k, val in c.items())
    fonts = ",\n".join(f'    {k}: {{ family: "{s["family"]}", weight: {s["weight"]}, stack: {json.dumps(font_stack(s))}, '
                       f'file: {json.dumps(asset_name(s.get("file")))} }}' for k, s in f.items())
    eases = ",\n".join(f"    {k}: Easing.bezier({', '.join(str(x) for x in e['bezier'])})" for k, e in m["easing"].items())
    springs = ",\n".join(f"    {k}: {json.dumps(s)}" for k, s in m["spring"].items())
    return f"""// {GENERATED}
// Usage : import {{theme, ease, sec}} from "./theme";
//   interpolate(frame, [0, sec(theme.motion.duration.base)], [0, 1], {{easing: ease.enter, extrapolateLeft: "clamp", extrapolateRight: "clamp"}})
//   spring({{frame, fps, config: theme.motion.spring.snappy}})
import {{ Easing }} from "remotion";

export const theme = {{
  name: {json.dumps(t["meta"]["name"])},
  colors: {{
{colors}
  }},
  fonts: {{
{fonts}
  }},
  radius: {json.dumps(t["radius"])},
  motion: {{
    character: {json.dumps(m["character"])},
    current: {json.dumps(m["current"])},
    duration: {json.dumps(m["duration_s"])},
    stagger: {m["stagger_s"]},
    spring: {{
{springs}
    }},
  }},
  video: {json.dumps(v, ensure_ascii=False)},
}} as const;

export const ease = {{
{eases}
}};

/** Secondes → frames au fps du design system (préférer useVideoConfig().fps dans un composant). */
export const sec = (s: number, fps: number = theme.video.fps) => Math.round(s * fps);
"""


def build_brand_json(t: dict) -> dict:
    c, f, v = t["color"], t["font"], t["video"]
    cap = v["captions"]
    cap_font = f[cap["font"]] if cap["font"] in f else f["body"]
    safe_margin = round((1 - v["safe"]["action"]) / 2 * 1080)
    return {
        "font": f["display"]["family"],
        "font_file": asset_name(f["display"].get("file")),
        "colors": {
            "primary": c["accent"][1:], "text": c["ink"][1:], "outline": c["paper"][1:],
            "background": c["paper"][1:], "accent": c["accent"][1:], "upcoming": c["muted"][1:],
        },
        "logo": asset_name(v["logo"].get("file")),
        "logo_position": v["logo"]["position"],
        "logo_scale": v["logo"]["width_px_1080"],
        "logo_opacity": v["logo"]["opacity"],
        "safe_margin": safe_margin,
        "styles": {"caption": {
            "font": cap_font["family"], "size": round(cap["size_px_1080"] * 288 / 1080),  # ffmpeg-skill : points ASS sur 288 lignes
            "position": cap["position"], "animate": cap["animate"], "bold": cap["weight"] >= 600,
            "outline": cap["outline_px"], "box": cap["box"],
        }},
    }


def build_shorts(t: dict) -> dict:
    c, d = t["color"], t["font"]["display"]
    return {"bg": c["paper"], "fg": c["ink"], "accent": c["accent"], "accentText": c["accent-ink"],
            "font": d.get("shorts", "Inter"), "uppercase": bool(d.get("uppercase", False))}


def yq(s) -> str:
    return json.dumps(s, ensure_ascii=False)


def build_design_md(t: dict, brand_md: str, brand_id: str) -> str:
    c, f, m, v, meta = t["color"], t["font"], t["motion"], t["video"], t["meta"]
    ts = t["type_scale"]
    fm = ["---", "version: alpha", f"name: {yq(meta['name'])}",
          f"description: {yq('Design system du studio (' + meta['status'] + '). ' + GENERATED)}",
          "unit: the frame — 1920×1080 primary; 1080×1920, 1080×1080 and 1080×1350 documented", "", "colors:"]
    fm += [f"  {k}: {yq(val)}" for k, val in c.items()]
    fm += ["", "typography:",
           f"  hero-title: {{ fontFamily: {yq(f['display']['family'])}, cqw: {ts['video_hero_cqw']}, weight: {f['display']['weight']}, lineHeight: 0.95 }}",
           f"  section-headline: {{ fontFamily: {yq(f['display']['family'])}, cqw: {ts['video_title_cqw']}, weight: {f['display']['weight']}, lineHeight: 1.0 }}",
           f"  body: {{ fontFamily: {yq(f['body']['family'])}, cqw: {ts['video_body_cqw']}, weight: {f['body']['weight']}, lineHeight: 1.4 }}",
           f"  caption: {{ fontFamily: {yq(f[v['captions']['font']]['family'])}, px: {v['captions']['size_px_1080']}, weight: {v['captions']['weight']} }}",
           f"  code: {{ fontFamily: {yq(f['mono']['family'])}, cqw: {ts['video_body_cqw']}, weight: {f['mono']['weight']} }}",
           "", "spacing:", f"  pad-x: \"{t['space']['frame_pad_cqw']}cqw\"", f"  unit: \"{t['space']['unit_px']}px\"",
           "", "components:",
           "  card:", f"    rounded: \"{t['radius']['card']}px\"", "    background: \"{colors.paper-2}\"",
           "  pill:", f"    rounded: \"{t['radius']['pill']}px\"", "    background: \"{colors.accent}\"", "    color: \"{colors.accent-ink}\"",
           "---", ""]
    css_roles = "\n".join(f"  --color-{k}: {val};" for k, val in c.items())
    body = f"""# Design: {meta['name']}

The locked system. Every Hallmark run reads this first and pages share it. Change it on purpose; the file is the rule.
Charte : **{brand_id}**. Ce fichier est **généré** : on modifie `design-system/brands/{brand_id}/tokens.json` et `BRAND.md`, puis `python3 scripts/build_tokens.py`.

## System
- Genre: {meta['genre']}
- Shape of the first page: (choisie par projet)
- Theme: custom (vibe: "{meta['theme_vibe']}")
- Status: {meta['status']} · version {meta['version']}

## Tokens
`tokens.css` (copié à côté de ce fichier dans chaque projet) is the source of truth for the web. The roles:
```css
:root {{
{css_roles}
  --font-display: {font_stack(f['display'])};  --font-body: {font_stack(f['body'])};  --font-mono: {font_stack(f['mono'])};
  --radius-card: {t['radius']['card']}px;  --radius-pill: {t['radius']['pill']}px;
}}
```

## Controls
- Primary: fill `accent`, text `accent-ink` · radius {t['radius']['pill']}px
- Secondary: outline `ink` · same radius and height

## Motion
- Character: {m['character']}; dominant direction (the current): **{m['current']}**; one reveal at most per screen; under reduced motion everything ends at once.
- Easings: {', '.join(f"{k} = `{bezier(e)}` / GSAP `{e['gsap']}`" for k, e in m['easing'].items())}.
- Durations (s): {', '.join(f'{k} {val}' for k, val in m['duration_s'].items())} · stagger {m['stagger_s']} s · exits faster than entrances.
- Remotion springs: {', '.join(f"{k} {json.dumps(s)}" for k, s in m['spring'].items())}.

## Video
- {v['fps']} fps · formats: {', '.join(f"{k} {w}×{h}" for k, (w, h) in v['formats'].items())}.
- Safe zones: action {int(v['safe']['action'] * 100)} %, title {int(v['safe']['title'] * 100)} %.
- Loudness: {v['loudness']['lufs']} LUFS intégré, true peak {v['loudness']['true_peak']} dBTP.
- Captions: `{f[v['captions']['font']]['family']}` {v['captions']['weight']}, {v['captions']['size_px_1080']} px @1080, {v['captions']['position']}, animation `{v['captions']['animate']}`, ≤ {v['captions']['max_words']} mots par groupe.
- Logo: {v['logo']['file'] or 'aucun (à fournir)'} · {v['logo']['position']} · opacité {v['logo']['opacity']}.
- Texture: grain {v['texture']['grain']}, vignette {v['texture']['vignette']}.

## Marque
{brand_md.strip()}

## Exports
`tokens.css` (web, HyperFrames), `theme.ts` (Remotion), `brand.json` (ffmpeg-skill `--brand`), `shorts-theme.json` (remotion-shorts-skill `theme`). Générés dans `design-system/brands/{brand_id}/build/`, copiés dans chaque projet par `scripts/new_project.py`.
"""
    return "\n".join(fm) + body


def brand_ids() -> list[str]:
    return sorted(d.name for d in BRANDS.iterdir() if (d / "tokens.json").is_file())


def build_brand(brand_id: str, check_only: bool) -> bool:
    """Construit (ou vérifie) une charte. Renvoie True si tout est à jour / écrit."""
    bdir = BRANDS / brand_id
    build = bdir / "build"
    t = json.loads((bdir / "tokens.json").read_text())
    warns = validate(t)
    brand_md = re.sub(r"<!--.*?-->", "", (bdir / "BRAND.md").read_text(), flags=re.S)
    outputs = {
        bdir / "DESIGN.md": build_design_md(t, brand_md, brand_id),
        build / "tokens.css": build_css(t),
        build / "theme.ts": build_ts(t),
        build / "brand.json": json.dumps(build_brand_json(t), indent=2, ensure_ascii=False) + "\n",
        build / "shorts-theme.json": json.dumps(build_shorts(t), indent=2, ensure_ascii=False) + "\n",
    }
    stale = [p for p, s in outputs.items() if not p.exists() or p.read_text() != s]
    if check_only:
        for p in stale:
            print(f"périmé : {p.relative_to(ROOT)}")
        return not stale
    build.mkdir(parents=True, exist_ok=True)
    print(f"[{brand_id}] {t['meta']['name']}")
    for p, s in outputs.items():
        p.write_text(s)
        print(f"  ✓ {p.relative_to(ROOT)}")
    for w in warns:
        print(f"  ! {w}")
    if t["meta"]["status"] == "placeholder":
        print("  ! meta.status = placeholder : charte provisoire, à remplacer par la vraie charte.")
    return True


def main() -> int:
    args = sys.argv[1:]
    check_only = "--check" in args
    ids = brand_ids()
    if "--brand" in args:
        wanted = args[args.index("--brand") + 1]
        if wanted not in ids:
            raise SystemExit(f"Charte inconnue : {wanted} (disponibles : {', '.join(ids)})")
        ids = [wanted]
    ok = all([build_brand(b, check_only) for b in ids])
    if check_only and ok:
        print(f"Chartes à jour : {', '.join(ids)}.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
