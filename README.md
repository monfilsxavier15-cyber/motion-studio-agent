# Motion Studio Agent

Un agent IA **monteur · motion designer · designer**, prêt à l'emploi dans Claude Code (et compatible Codex / Gemini CLI via `AGENTS.md` / `GEMINI.md`).

Tout part du fichier maître **[`AGENT.md`](AGENT.md)** : identité, pipeline de production, routage des 40 skills (37 tiers + 3 maison), règles de qualité.

## Démarrer

```bash
git clone <ce-dépôt> && cd motion-studio-agent
bash scripts/doctor.sh      # vérifie Node ≥ 22, Python ≥ 3.10, FFmpeg ≥ 6.1, Chrome, skills, charte
claude                      # le hook SessionStart relance le diagnostic à chaque session
```

Rien d'autre à installer : les skills sont **vendorisés** (copiés et épinglés) dans `.claude/skills/`, donc disponibles dès le clone, même hors ligne.

## Commandes

| Commande | Rôle |
|---|---|
| `/brief <idée>` | Ouvre une production : crée `projects/<slug>/`, conduit le brief |
| `/video <sujet>` | Motion design de bout en bout (Remotion ou HyperFrames) |
| `/short <sujet ou rushes>` | Short vertical 9:16 |
| `/montage <rushes>` | Dérush, coupe, son, sous-titres, exports (FFmpeg) |
| `/design <besoin>` | Page web, UI, affiche, visuel social |
| `/charte <source>` | Importe une charte (GitHub, site, Figma, PDF) dans le design system |
| `/livrer <projet>` | Contrôle qualité indépendant + exports plateformes |
| `/maj-skills [source]` | Met à jour les skills tiers depuis GitHub |

## Architecture

```
AGENT.md                fichier maître (CLAUDE.md l'importe ; AGENTS.md, GEMINI.md = liens)
studio.config.json      chartes (moteur, Remotion autorisé ?), langue, validations humaines, zéro coût
skills.manifest.json    sources des skills tiers  →  scripts/sync_skills.py  →  skills.lock.json
design-system/brands/   perso/ et entreprise/ : tokens.json + BRAND.md → build_tokens.py → DESIGN.md, build/{tokens.css, theme.ts, brand.json, shorts-theme.json}
.claude/skills/         37 skills tiers + 3 skills maison (studio-anti-slop, studio-design-system, studio-delivery-qa)
.claude/agents/         monteur, motion-designer, designer, controle-qualite
.claude/commands/       les commandes ci-dessus
projects/<slug>/        une production : BRIEF.md, SPEC.md, project.json, assets/, video/, renders/, review/
inbox/                  rushes et références bruts (lecture seule pour l'agent)
```

### Skills intégrés

| Source | Skills | Rôle |
|---|---|---|
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | 13 `remotion-*` | Moteur vidéo React officiel |
| [haidrrrry/claude-remotion-skill](https://github.com/haidrrrry/claude-remotion-skill) | `remotion-motion-graphics` | Règles de craft motion pour Remotion |
| [social-media-skills/remotion-shorts-skill](https://github.com/social-media-skills/remotion-shorts-skill) | `remotion-shorts-skill` | Shorts verticaux texte cinétique |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`, `remotion-to-hyperframes`, `slideshow`, `figma` + doctrine : `motion-doctrine`, `cut-the-curve`, `seam-craft`, `captions-overlay`, `oversized-cursor` | Moteur vidéo HTML/GSAP, 450 blocs, médias, doctrine de raccords |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | `ffmpeg-skill` | Montage, son, sous-titres, exports, QA |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | `hallmark` | Design web qui n'a pas l'air généré |
| [blader/humanizer](https://github.com/blader/humanizer) *(ajout)* | `humanizer` | Anti-AI-slop pour le texte |
| [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) | `karpathy-guidelines` | Discipline de code |
| [anthropics/skills](https://github.com/anthropics/skills) *(ajout)* | `frontend-design`, `canvas-design`, `theme-factory`, `algorithmic-art` | Direction artistique UI, affiches, thèmes, génératif |

Licences : voir [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). Usage personnel : Remotion est gratuit. Politique **zéro coût** : tout se fait en local, aucun service payant (voir `AGENT.md` § 9).

### Deux chartes, quatre formats chacune

Deux chartes séparées : `design-system/brands/perso/` (projets personnels) et `design-system/brands/entreprise/` (projets d'entreprise). Chaque projet est rattaché à une seule (`--brand`). La charte entreprise utilise HyperFrames par défaut : Remotion y est bloqué tant que l'équipe n'est pas confirmée à 3 personnes ou moins, seuil au-delà duquel il devient payant.

Dans chaque charte, `tokens.json` est la seule source. `build_tokens.py` génère ce que chaque outil lit nativement : `DESIGN.md` (Hallmark lit le corps, HyperFrames le frontmatter), `tokens.css` (web et HyperFrames), `theme.ts` (Remotion, avec easings et springs), `brand.json` (validé contre le schéma de ffmpeg-skill), `shorts-theme.json`. `new_project.py --apply-brand` les pose au bon endroit dans chaque projet.

## Anti-AI-slop

`studio-anti-slop` est obligatoire en phase Spec et en contrôle qualité. Il couvre le texte (via `humanizer`, plus les tics de l'IA en français), la vidéo (motion, son, sous-titres), le web (`hallmark` + `sloplint`) et les visuels.

## Maintenance

```bash
python3 scripts/sync_skills.py --check     # intégrité (hors ligne)
python3 scripts/sync_skills.py --update    # dernière version des skills, lock réécrit
python3 scripts/build_tokens.py            # régénère les chartes après édition d'un tokens.json
```
