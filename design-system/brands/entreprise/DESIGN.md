---
version: alpha
name: "Adoma — charte entreprise"
description: "Design system du studio (draft). Généré par scripts/build_tokens.py depuis design-system/brands/<marque>/tokens.json — ne pas éditer."
unit: the frame — 1920×1080 primary; 1080×1920, 1080×1080 and 1080×1350 documented

colors:
  paper: "#FFFFFF"
  paper-2: "#F2F2F2"
  paper-3: "#D9D9D9"
  ink: "#272727"
  ink-2: "#4B4B4B"
  muted: "#4B4B4B"
  rule: "#D9D9D9"
  accent: "#E30613"
  accent-ink: "#FFFFFF"
  focus: "#B91818"

typography:
  hero-title: { fontFamily: "Anek Latin", cqw: 7.0, weight: 700, lineHeight: 0.95 }
  section-headline: { fontFamily: "Anek Latin", cqw: 4.2, weight: 700, lineHeight: 1.0 }
  body: { fontFamily: "Inter", cqw: 1.6, weight: 400, lineHeight: 1.4 }
  caption: { fontFamily: "Inter", px: 72, weight: 700 }
  code: { fontFamily: "JetBrains Mono", cqw: 1.6, weight: 500 }

spacing:
  pad-x: "5cqw"
  unit: "8px"

components:
  card:
    rounded: "3px"
    background: "{colors.paper-2}"
  pill:
    rounded: "3px"
    background: "{colors.accent}"
    color: "{colors.accent-ink}"
---
# Design: Adoma — charte entreprise

The locked system. Every Hallmark run reads this first and pages share it. Change it on purpose; the file is the rule.
Charte : **entreprise**. Ce fichier est **généré** : on modifie `design-system/brands/entreprise/tokens.json` et `BRAND.md`, puis `python3 scripts/build_tokens.py`.

## System
- Genre: modern-minimal
- Shape of the first page: (choisie par projet)
- Theme: custom (vibe: "institutionnel, blanc et gris, un rouge signal")
- Status: draft · version 0.2.0

## Tokens
`tokens.css` (copié à côté de ce fichier dans chaque projet) is the source of truth for the web. The roles:
```css
:root {
  --color-paper: #FFFFFF;
  --color-paper-2: #F2F2F2;
  --color-paper-3: #D9D9D9;
  --color-ink: #272727;
  --color-ink-2: #4B4B4B;
  --color-muted: #4B4B4B;
  --color-rule: #D9D9D9;
  --color-accent: #E30613;
  --color-accent-ink: #FFFFFF;
  --color-focus: #B91818;
  --font-display: "Anek Latin", Arial, sans-serif;  --font-body: "Inter", Arial, sans-serif;  --font-mono: "JetBrains Mono", ui-monospace, monospace;
  --radius-card: 3px;  --radius-pill: 3px;
}
```

## Controls
- Primary: fill `accent`, text `accent-ink` · radius 3px
- Secondary: outline `ink` · same radius and height

## Motion
- Character: calm; dominant direction (the current): **left**; one reveal at most per screen; under reduced motion everything ends at once.
- Easings: standard = `cubic-bezier(0.2, 0.0, 0.0, 1.0)` / GSAP `power2.inOut`, enter = `cubic-bezier(0.16, 1.0, 0.3, 1.0)` / GSAP `power4.out`, exit = `cubic-bezier(0.7, 0.0, 0.84, 0.0)` / GSAP `power4.in`, emphasis = `cubic-bezier(0.34, 1.56, 0.64, 1.0)` / GSAP `back.out(1.6)`.
- Durations (s): fast 0.2, base 0.45, slow 0.8, exit 0.3 · stagger 0.08 s · exits faster than entrances.
- Remotion springs: snappy {"damping": 20, "stiffness": 220, "mass": 1}, smooth {"damping": 200, "stiffness": 100, "mass": 1}, bouncy {"damping": 10, "stiffness": 120, "mass": 0.8}.

## Video
- 30 fps · formats: landscape 1920×1080, vertical 1080×1920, square 1080×1080, portrait 1080×1350.
- Safe zones: action 90 %, title 80 %.
- Loudness: -14 LUFS intégré, true peak -1 dBTP.
- Captions: `Inter` 700, 72 px @1080, bottom, animation `pop`, ≤ 4 mots par groupe.
- Logo: assets/logos/cdc-habitat-adoma.png · top-right · opacité 1.0.
- Texture: grain 0.0, vignette 0.0.

## Marque
**Statut : brouillon (draft), à valider.** Charte des projets d'entreprise **Adoma** (groupe CDC Habitat), relevée sur le site officiel www.adoma.cdc-habitat.fr le 30/11/2026. Ce n'est pas la charte remise par la direction de la communication : dès qu'elle est disponible, elle remplace ces relevés.

### Ce qui vient du site officiel
- Rouge principal `#E30613` (variable `--color-main`), rouge foncé `#B91818` (`--color-main-dark`), rouge clair `#FED2D5` (`--color-main-light`).
- Gris `#F2F2F2`, `#D9D9D9`, `#848484`, `#4B4B4B` (`--grey-100` à `--grey-400`), texte `#272727`.
- Titres en **Anek Latin**, gras (700). Angles droits ou arrondis de 3 px.
- Logo en co-marquage « cdc habitat · Adoma · Caisse des Dépôts Groupe ».

### Ce qui est une substitution
- Le texte courant du site est en **Helvetica Now** (police commerciale Monotype, non libre). Il est remplacé par **Inter** (OFL, gratuite). Si l'entreprise dispose d'une licence Helvetica Now couvrant la vidéo, déposer les fichiers dans `assets/fonts/` et mettre à jour `font.body`.
- `#848484` sert uniquement aux éléments décoratifs : son contraste sur blanc (3,7:1) est insuffisant pour du texte.

### Logo
- Fichier provisoire `assets/logos/cdc-habitat-adoma.png` : 460×128 px, issu du site, **trop petit pour un plein écran**. Demander à la communication la version vectorielle (SVG ou PDF) et ses règles d'usage (zone de protection, taille minimale, versions monochromes).
- Ne jamais déformer, recolorer, détourer ou recomposer le logo.

### Couleurs d'interface du site, hors charte
`#00B5F7` (bleu) et `#2BC94D` (vert) apparaissent sur le site pour des éléments d'interface. Ce ne sont pas des couleurs de marque : ne pas les utiliser dans les créations.

### Voix et ton
- À remplir avec la communication. Adoma loge et accompagne des personnes en insertion : ton sobre et respectueux, sans misérabilisme ni promesse marketing ; les personnes accompagnées n'apparaissent qu'avec leur accord écrit.

### À éviter
- Fonds entièrement rouges sur de longues durées, plusieurs rouges dans un même plan.
- Couleurs, polices ou logos de la charte perso.

## Exports
`tokens.css` (web, HyperFrames), `theme.ts` (Remotion), `brand.json` (ffmpeg-skill `--brand`), `shorts-theme.json` (remotion-shorts-skill `theme`). Générés dans `design-system/brands/entreprise/build/`, copiés dans chaque projet par `scripts/new_project.py`.
