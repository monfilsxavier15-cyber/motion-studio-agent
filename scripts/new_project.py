#!/usr/bin/env python3
"""Crée un projet dans projects/<slug>/, rattaché à une charte, et y applique cette charte.

  python3 scripts/new_project.py <slug> --brand perso|entreprise [--engine …] [--format vertical]
  python3 scripts/new_project.py --apply-brand <dossier> --engine <moteur> [--brand …]

Sans --engine, le moteur par défaut de la charte (studio.config.json → brands) est utilisé.
--apply-brand re-pose le kit de marque dans un dossier existant : à lancer APRÈS l'échafaudage du moteur
(npx create-video, npx hyperframes init…) dans la racine de ce moteur, et après chaque modification de la charte.
Sans --brand, la charte est lue dans le project.json le plus proche.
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
BRANDS = ROOT / "design-system" / "brands"
CONFIG = json.loads((ROOT / "studio.config.json").read_text())
ENGINES = ("remotion", "hyperframes", "ffmpeg", "web", "static")

# Ce que chaque moteur lit, et où (chemins relatifs à la racine du moteur → fichier de la charte).
KIT = {
    "remotion":    [("DESIGN.md", "DESIGN.md"), ("src/theme.ts", "build/theme.ts"), ("shorts-theme.json", "build/shorts-theme.json")],
    "hyperframes": [("DESIGN.md", "DESIGN.md"), ("tokens.css", "build/tokens.css")],
    "ffmpeg":      [("brand.json", "build/brand.json"), ("DESIGN.md", "DESIGN.md")],
    "web":         [("DESIGN.md", "DESIGN.md"), ("tokens.css", "build/tokens.css")],
    "static":      [("DESIGN.md", "DESIGN.md"), ("tokens.css", "build/tokens.css")],
}

BRIEF = """# Brief — {slug}

> Rempli avec la personne avant toute fabrication (commande `/brief`). Une ligne par champ ; « ? » = à demander.

- **Charte** : {brand} ({label})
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


def brand_ids() -> list[str]:
    return sorted(d.name for d in BRANDS.iterdir() if (d / "tokens.json").is_file())


def check_engine(brand: str, engine: str) -> None:
    policy = CONFIG.get("brands", {}).get(brand, {})
    if engine == "remotion" and policy.get("remotion_allowed") is False:
        raise SystemExit(
            f"Refus : Remotion n'est pas autorisé pour la charte « {brand} » (licence payante au-delà de 3 personnes).\n"
            f"Utiliser --engine {policy.get('default_engine', 'hyperframes')}, ou passer brands.{brand}.remotion_allowed "
            "à true dans studio.config.json si l'organisation compte 3 personnes ou moins.")


def brand_of(folder: Path) -> str | None:
    for d in (folder, *folder.parents):
        pj = d / "project.json"
        if pj.is_file():
            return json.loads(pj.read_text()).get("brand")
        if d == ROOT:
            break
    return None


def apply_brand(target: Path, engine: str, brand: str) -> list[str]:
    check_engine(brand, engine)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_tokens.py"), "--brand", brand], check=True, capture_output=True)
    bdir = BRANDS / brand
    written = []
    if engine == "hyperframes":  # politique zéro coût : tout appel payant de media-use est refusé par le code
        lock = target / ".hyperframes" / "credit-limit.json"
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.write_text('{"credits": 0}\n')
        written.append(".hyperframes/credit-limit.json (0 crédit)")
    for rel, src in KIT[engine]:
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(bdir / src, dst)
        written.append(rel)
    for sub in ("fonts", "logos"):
        for f in (bdir / "assets" / sub).glob("*"):
            if f.is_file() and not f.name.startswith("."):
                dst = target / "assets" / sub / f.name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dst)
                written.append(f"assets/{sub}/{f.name}")
    return written


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--brand", choices=brand_ids())
    ap.add_argument("--engine", choices=ENGINES)
    ap.add_argument("--format", default=CONFIG.get("default_format", "landscape"),
                    choices=("landscape", "vertical", "square", "portrait"))
    ap.add_argument("--apply-brand", metavar="DOSSIER", help="ré-appliquer le kit de marque dans un dossier existant")
    a = ap.parse_args()

    if a.apply_brand:
        target = Path(a.apply_brand).resolve()
        if not target.is_dir():
            raise SystemExit(f"Dossier introuvable : {target}")
        brand = a.brand or brand_of(target)
        if not brand or not a.engine:
            raise SystemExit("--apply-brand exige --engine, et --brand si aucun project.json n'est trouvé au-dessus du dossier")
        for w in apply_brand(target, a.engine, brand):
            print(f"  ✓ {w}")
        return 0

    if not a.brand:
        raise SystemExit(f"--brand requis : {' ou '.join(brand_ids())} (projet personnel ou d'entreprise ?)")
    if not a.slug or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,60}", a.slug):
        raise SystemExit("slug requis : minuscules, chiffres et tirets (ex. lancement-app-2026)")
    policy = CONFIG.get("brands", {}).get(a.brand, {})
    engine = a.engine or policy.get("default_engine", "hyperframes")
    check_engine(a.brand, engine)
    proj = ROOT / "projects" / a.slug
    if proj.exists():
        raise SystemExit(f"{proj.relative_to(ROOT)} existe déjà. Pour ré-appliquer la charte : --apply-brand {proj.relative_to(ROOT)}")
    tokens = json.loads((BRANDS / a.brand / "tokens.json").read_text())
    w, h = tokens["video"]["formats"][a.format]
    for sub in ("assets/footage", "assets/audio", "assets/images", "renders/work", "review"):
        (proj / sub).mkdir(parents=True)
    (proj / "BRIEF.md").write_text(BRIEF.format(slug=a.slug, brand=a.brand, label=policy.get("label", a.brand),
                                                engine=engine, fmt=f"{a.format} {w}×{h}"))
    (proj / "project.json").write_text(json.dumps({
        "slug": a.slug, "brand": a.brand, "engine": engine, "format": a.format, "size": [w, h], "fps": tokens["video"]["fps"],
        "design_system": {"name": tokens["meta"]["name"], "version": tokens["meta"]["version"], "status": tokens["meta"]["status"]},
        "created": dt.date.today().isoformat(), "status": "brief",
    }, indent=2, ensure_ascii=False) + "\n")
    written = apply_brand(proj, engine, a.brand) if engine in ("ffmpeg", "web", "static") else []
    print(f"Projet créé : {proj.relative_to(ROOT)}  (charte {a.brand}, {engine}, {a.format} {w}×{h})")
    for f in ["BRIEF.md", "project.json", *written]:
        print(f"  ✓ {f}")
    if engine in ("remotion", "hyperframes"):
        print(f"Étape suivante : échafauder le moteur dans {proj.relative_to(ROOT)}/video/ via son skill, puis :")
        print(f"  python3 scripts/new_project.py --apply-brand {proj.relative_to(ROOT)}/video --engine {engine}")
    if tokens["meta"]["status"] == "placeholder":
        print(f"  ! Charte « {a.brand} » provisoire : le signaler avant toute livraison.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
