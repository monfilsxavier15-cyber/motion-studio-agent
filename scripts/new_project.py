#!/usr/bin/env python3
"""Crée un projet dans projects/<slug>/ et y applique le design system.

  python3 scripts/new_project.py <slug> --engine remotion|hyperframes|ffmpeg|web|static [--format vertical]
  python3 scripts/new_project.py --apply-brand <dossier> --engine <moteur>

Le premier usage crée le dossier projet (BRIEF.md, project.json, assets/, renders/) et y pose le kit de marque.
Le second re-applique le kit dans un dossier existant : à lancer APRÈS l'échafaudage du moteur
(npx create-video, npx hyperframes init…) dans la racine de ce moteur, et après chaque modification de la charte.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DS = ROOT / "design-system"
BUILD = DS / "build"
ENGINES = ("remotion", "hyperframes", "ffmpeg", "web", "static")

# Ce que chaque moteur lit, et où.
KIT = {
    "remotion":    [("DESIGN.md", DS / "DESIGN.md"), ("src/theme.ts", BUILD / "theme.ts"), ("shorts-theme.json", BUILD / "shorts-theme.json")],
    "hyperframes": [("DESIGN.md", DS / "DESIGN.md"), ("tokens.css", BUILD / "tokens.css")],
    "ffmpeg":      [("brand.json", BUILD / "brand.json"), ("DESIGN.md", DS / "DESIGN.md")],
    "web":         [("DESIGN.md", DS / "DESIGN.md"), ("tokens.css", BUILD / "tokens.css")],
    "static":      [("DESIGN.md", DS / "DESIGN.md"), ("tokens.css", BUILD / "tokens.css")],
}

BRIEF = """# Brief — {slug}

> Rempli avec la personne avant toute fabrication (commande `/brief`). Une ligne par champ ; « ? » = à demander.

- **Livrable** : {engine} · format {fmt}
- **Objectif** (ce que le spectateur doit penser/faire après) : ?
- **Public & plateforme(s)** : ?
- **Durée cible** : ?
- **Matière fournie** (rushes, photos, logos, voix, musique, chiffres sourcés) : ?
- **Ton / références** : ?
- **Contraintes** (mentions légales, sous-titres, langues, deadline) : ?
- **Critères d'acceptation** (vérifiables) : ?

## Décisions
<!-- Moteur retenu et pourquoi, storyline choisie, écarts à la charte. -->
"""


def apply_brand(target: Path, engine: str) -> list[str]:
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_tokens.py")], check=True, capture_output=True)
    written = []
    if engine == "hyperframes":  # politique zéro coût : tout appel payant de media-use est refusé par le code
        lock = target / ".hyperframes" / "credit-limit.json"
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.write_text('{"credits": 0}\n')
        written.append(".hyperframes/credit-limit.json (0 crédit)")
    for rel, src in KIT[engine]:
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        written.append(rel)
    for sub in ("fonts", "logos"):
        src_dir = DS / "assets" / sub
        for f in src_dir.glob("*"):
            if f.is_file() and not f.name.startswith("."):
                dst = target / "assets" / sub / f.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dst)
                written.append(f"assets/{sub}/{f.name}")
    return written


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--engine", choices=ENGINES, required=True)
    ap.add_argument("--format", default="landscape", choices=("landscape", "vertical", "square", "portrait"))
    ap.add_argument("--apply-brand", metavar="DOSSIER", help="ré-appliquer le kit de marque dans un dossier existant")
    a = ap.parse_args()

    if a.apply_brand:
        target = Path(a.apply_brand).resolve()
        if not target.is_dir():
            raise SystemExit(f"Dossier introuvable : {target}")
        for w in apply_brand(target, a.engine):
            print(f"  ✓ {w}")
        return 0

    if not a.slug or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,60}", a.slug):
        raise SystemExit("slug requis : minuscules, chiffres et tirets (ex. lancement-app-2026)")
    proj = ROOT / "projects" / a.slug
    if proj.exists():
        raise SystemExit(f"{proj.relative_to(ROOT)} existe déjà. Pour ré-appliquer la charte : --apply-brand {proj.relative_to(ROOT)}")
    for sub in ("assets/footage", "assets/audio", "assets/images", "renders", "review"):
        (proj / sub).mkdir(parents=True)
    tokens = json.loads((DS / "tokens.json").read_text())
    w, h = tokens["video"]["formats"][a.format]
    (proj / "BRIEF.md").write_text(BRIEF.format(slug=a.slug, engine=a.engine, fmt=f"{a.format} {w}×{h}"))
    (proj / "project.json").write_text(json.dumps({
        "slug": a.slug, "engine": a.engine, "format": a.format, "size": [w, h], "fps": tokens["video"]["fps"],
        "design_system": {"name": tokens["meta"]["name"], "version": tokens["meta"]["version"], "status": tokens["meta"]["status"]},
        "created": dt.date.today().isoformat(), "status": "brief",
    }, indent=2, ensure_ascii=False) + "\n")
    written = apply_brand(proj, a.engine) if a.engine in ("ffmpeg", "web", "static") else []
    print(f"Projet créé : {proj.relative_to(ROOT)}  ({a.engine}, {a.format} {w}×{h})")
    for f in ["BRIEF.md", "project.json", *written]:
        print(f"  ✓ {f}")
    if a.engine in ("remotion", "hyperframes"):
        print(f"Étape suivante : échafauder le moteur dans {proj.relative_to(ROOT)}/video/ via son skill, puis :")
        print(f"  python3 scripts/new_project.py --apply-brand {proj.relative_to(ROOT)}/video --engine {a.engine}")
    if tokens["meta"]["status"] == "placeholder":
        print("  ! Charte provisoire (placeholder) : le signaler avant toute livraison.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
