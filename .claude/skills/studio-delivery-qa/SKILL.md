---
name: studio-delivery-qa
description: Checklist de contrôle qualité et de livraison du studio pour une vidéo, un short, une page ou un visuel — technique (format, durée, fps, loudness, codecs, plateforme) puis visuel (planche contact, zones de sécurité, charte, raccords, texte). À charger avant toute livraison ou quand on demande « vérifie », « c'est bon ? », « prêt à publier ? ».
---

# Contrôle qualité et livraison

Outils (`ffmpeg-skill`, chemins depuis la racine du dépôt) : `S=.claude/skills/ffmpeg-skill/scripts`.

## 1. Technique (vidéo)

```bash
python3 $S/probe.py <rendu> --compact
python3 $S/check.py <rendu> --platform <youtube|reels|tiktok|shorts|linkedin|x> --lufs <cible> --tp <true-peak> --json-brief
python3 $S/loudness.py <rendu> --measure-only --json-brief   # mesure seule ; cibles : design-system/brands/<charte>/tokens.json → video.loudness
```

Bloquant : résolution ou ratio ≠ `project.json`, fps ≠ charte, durée hors brief, loudness hors ±1 LU de la cible, true peak > cible, images noires ou figées non voulues, silence non voulu, piste audio absente quand attendue, échec d'un rang `check.py`.

## 2. Visuel

```bash
python3 $S/look.py <rendu> --tiles 4x3 -o projects/<slug>/review/contact.png
python3 $S/look.py <rendu> --safe <plateforme> -o projects/<slug>/review/safe.png   # zones d'interface
```

Regarder les images (sans vision : écrire « pixels non inspectés »). Vérifier :
- **Charte** : seules les couleurs/polices du `DESIGN.md` du projet, celui de **sa** charte (`project.json` → `brand`) ; logo conforme ; rien de l'autre charte.
- **Lisibilité** : texte dans le title-safe, contraste suffisant, rien de tronqué, pas de coquille, durée de lecture suffisante (~3 mots/s minimum à l'écran).
- **Motion** : raccords en mouvement et dans le même sens, pas de flash blanc à une coupe, pas d'élément qui « flotte » sans raison, sorties propres.
- **Son** : musique sous la voix (ducking), pas de clic aux coupes, fin non abrupte.
- **Honnêteté** : chiffres sourcés, sous-titres = paroles réelles.
- **Anti-slop** : skill `studio-anti-slop`, §§ 1-3, sur les textes à l'écran, la voix off, les images et le son. Un tic de structure ou un cliché visuel = « à corriger ».

## 3. Web / visuel statique

Web : `node .claude/skills/hallmark/scripts/sloplint.mjs <fichier> --render` à zéro FAIL ; capture 1280×800 et 390×844. Visuel : dimensions du format demandé, export PNG + PDF si impression, marges de sécurité.

## 4. Rapport

`projects/<slug>/review/REVIEW.md` : premier mot `livrer` | `corriger` | `refaire` ; puis chiffres mesurés ; puis problèmes (timecode, gravité, correction). Rappeler si la charte est provisoire.
