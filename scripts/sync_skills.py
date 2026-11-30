#!/usr/bin/env python3
"""Vendorise les skills tiers déclarés dans skills.manifest.json dans .claude/skills/.

Usage :
  python3 scripts/sync_skills.py            # reproduit exactement skills.lock.json (commits épinglés)
  python3 scripts/sync_skills.py --update   # va chercher la dernière version de chaque `ref` et réécrit le lock
  python3 scripts/sync_skills.py --update --only hyperframes
  python3 scripts/sync_skills.py --check    # hors ligne : vérifie que les dossiers vendorisés = lock

Seuls les dossiers listés dans le manifeste ou dans le lock sont écrits ou supprimés :
les skills maison (préfixe studio-) ne sont jamais touchés.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "skills.manifest.json"
LOCK = ROOT / "skills.lock.json"
NOTICES = ROOT / "THIRD_PARTY_NOTICES.md"
PROTECTED_PREFIX = "studio-"


def git(*args: str, cwd: Path) -> str:
    res = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} a échoué :\n{res.stderr.strip()}")
    return res.stdout.strip()


IGNORED_PARTS = {"__pycache__", ".DS_Store", "node_modules", ".git"}


def ignored(p: Path) -> bool:
    """Fichiers produits à l'exécution (caches Python…) : hors hash et hors copie."""
    return bool(IGNORED_PARTS.intersection(p.parts)) or p.suffix == ".pyc"


def tree_hash(path: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(p for p in path.rglob("*") if p.is_file() and not ignored(p)):
        h.update(f.relative_to(path).as_posix().encode())
        h.update(b"\0")
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def excluded(rel: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, p) for p in patterns)


def copy_tree(src: Path, dst: Path, exclude: list[str], base: Path) -> None:
    """Copie src -> dst ; `exclude` est évalué sur le chemin relatif à `base`. Ignore les liens symboliques."""
    if src.is_symlink():
        print(f"  ! lien symbolique ignoré : {src.relative_to(base)}")
        return
    if src.is_file():
        rel = src.relative_to(base).as_posix()
        if not excluded(rel, exclude):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return
    for child in sorted(src.iterdir()):
        if ignored(child):
            continue
        copy_tree(child, dst / child.name, exclude, base)


def fetch(repo: str, rev: str, paths: list[str], workdir: Path) -> str:
    """Checkout partiel (sparse, sans blobs inutiles) de `paths` à la révision `rev`. Renvoie le SHA."""
    git("init", "-q", cwd=workdir)
    git("remote", "add", "origin", repo, cwd=workdir)
    git("config", "core.sparseCheckout", "true", cwd=workdir)
    patterns = "\n".join("/" + p.strip("/") for p in paths)  # sans slash final : fichier OU dossier
    (workdir / ".git" / "info" / "sparse-checkout").write_text(patterns + "\n")
    git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", rev, cwd=workdir)
    git("checkout", "-q", "FETCH_HEAD", cwd=workdir)
    return git("rev-parse", "HEAD", cwd=workdir)


def skill_paths(skill: dict) -> list[str]:
    paths = list(skill.get("include", [])) + ([skill["from"]] if "from" in skill else [])
    if "license_file" in skill:
        paths.append(skill["license_file"])
    return paths


def sync_source(src: dict, rev: str, skills_dir: Path) -> dict:
    with tempfile.TemporaryDirectory(prefix="skillsync-") as tmp:
        work = Path(tmp)
        paths = sorted({p for s in src["skills"] for p in skill_paths(s)})
        sha = fetch(src["repo"], rev, paths, work)
        out = {"repo": src["repo"], "ref": src["ref"], "commit": sha, "license": src.get("license", ""), "skills": {}}
        for s in src["skills"]:
            dest = skills_dir / s["to"]
            if s["to"].startswith(PROTECTED_PREFIX):
                raise SystemExit(f"Refus : '{s['to']}' utilise le préfixe réservé {PROTECTED_PREFIX}")
            if dest.exists():
                shutil.rmtree(dest)
            exclude = s.get("exclude", [])
            if "from" in s:
                base = work / s["from"]
                if not (base / "SKILL.md").is_file():
                    raise RuntimeError(f"{src['id']}: {s['from']}/SKILL.md introuvable au commit {sha[:10]}")
                copy_tree(base, dest, exclude, base)
            for inc in s.get("include", []):
                p = work / inc
                if not p.exists():
                    raise RuntimeError(f"{src['id']}: {inc} introuvable au commit {sha[:10]}")
                copy_tree(p, dest / inc, exclude, work)
            lic = s.get("license_file")
            if lic and (work / lic).is_file() and not (dest / "LICENSE").exists():
                shutil.copy2(work / lic, dest / "LICENSE")
            out["skills"][s["to"]] = {"hash": tree_hash(dest)}
            print(f"  ✓ {s['to']:<28} {sha[:10]}")
        return out


def write_notices(lock: dict) -> None:
    lines = [
        "# Notices tierces",
        "",
        "Fichier généré par `scripts/sync_skills.py` — ne pas éditer à la main.",
        "Chaque skill vendorisé reste sous la licence de son dépôt d'origine.",
        "",
        "| Skill | Dépôt | Commit | Licence |",
        "| --- | --- | --- | --- |",
    ]
    for sid, s in lock["sources"].items():
        for name in s["skills"]:
            lines.append(f"| `{name}` | {s['repo']} | `{s['commit'][:10]}` | {s['license']} |")
    NOTICES.write_text("\n".join(lines) + "\n")


def check(manifest: dict, lock: dict) -> int:
    skills_dir = ROOT / manifest["skills_dir"]
    bad = 0
    for sid, s in lock.get("sources", {}).items():
        for name, meta in s["skills"].items():
            d = skills_dir / name
            if not (d / "SKILL.md").is_file():
                print(f"  ✗ {name}: absent")
                bad += 1
            elif tree_hash(d) != meta["hash"]:
                print(f"  ~ {name}: modifié localement (diffère du lock)")
                bad += 1
    declared = {s["to"] for src in manifest["sources"] for s in src["skills"]}
    locked = {n for s in lock.get("sources", {}).values() for n in s["skills"]}
    for n in sorted(declared - locked):
        print(f"  + {n}: déclaré dans le manifeste mais jamais synchronisé")
        bad += 1
    print("OK : skills conformes au lock." if bad == 0 else f"{bad} écart(s). Lancer : python3 scripts/sync_skills.py")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--update", action="store_true", help="suivre la dernière révision de chaque ref")
    ap.add_argument("--only", action="append", default=[], help="limiter à une source (id), répétable")
    ap.add_argument("--check", action="store_true", help="vérification hors ligne")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST.read_text())
    lock = json.loads(LOCK.read_text()) if LOCK.exists() else {"sources": {}}
    if args.check:
        return check(manifest, lock)

    skills_dir = ROOT / manifest["skills_dir"]
    skills_dir.mkdir(parents=True, exist_ok=True)
    ids = {s["id"] for s in manifest["sources"]}
    unknown = set(args.only) - ids
    if unknown:
        raise SystemExit(f"Source inconnue : {', '.join(sorted(unknown))}")

    failures = []
    for src in manifest["sources"]:
        if args.only and src["id"] not in args.only:
            continue
        prev = lock["sources"].get(src["id"])
        pinned = prev and prev.get("ref") == src["ref"] and not args.update
        rev = prev["commit"] if pinned else src["ref"]
        print(f"→ {src['id']} @ {rev[:10] if pinned else rev}")
        try:
            new = sync_source(src, rev, skills_dir)
        except Exception as exc:  # une source en panne ne bloque pas les autres
            print(f"  ✗ {exc}")
            failures.append(src["id"])
            continue
        if prev:  # retirer les skills sortis du manifeste pour cette source
            for gone in set(prev["skills"]) - set(new["skills"]):
                shutil.rmtree(skills_dir / gone, ignore_errors=True)
                print(f"  - {gone} retiré")
        lock["sources"][src["id"]] = new

    for gone in set(lock["sources"]) - ids:  # sources retirées du manifeste
        for name in lock["sources"][gone]["skills"]:
            shutil.rmtree(skills_dir / name, ignore_errors=True)
            print(f"  - {name} retiré (source {gone} supprimée)")
        del lock["sources"][gone]

    lock["synced_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n")
    write_notices(lock)
    if failures:
        print(f"Échec pour : {', '.join(failures)} (lock conservé pour ces sources)")
        return 1
    print(f"Terminé. {sum(len(s['skills']) for s in lock['sources'].values())} skills vendorisés.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
