---
version: alpha
name: "Entreprise — charte provisoire"
description: "Design system du studio (placeholder). Généré par scripts/build_tokens.py depuis design-system/brands/<marque>/tokens.json — ne pas éditer."
unit: the frame — 1920×1080 primary; 1080×1920, 1080×1080 and 1080×1350 documented

colors:
  paper: "#F7F6F3"
  paper-2: "#EEECE7"
  paper-3: "#E2DFD8"
  ink: "#16181D"
  ink-2: "#3A3D45"
  muted: "#5E616B"
  rule: "#D3D0C8"
  accent: "#1F4FD8"
  accent-ink: "#FFFFFF"
  focus: "#1F4FD8"

typography:
  hero-title: { fontFamily: "Inter", cqw: 7.0, weight: 800, lineHeight: 0.95 }
  section-headline: { fontFamily: "Inter", cqw: 4.2, weight: 800, lineHeight: 1.0 }
  body: { fontFamily: "Inter", cqw: 1.6, weight: 400, lineHeight: 1.4 }
  caption: { fontFamily: "Inter", px: 72, weight: 700 }
  code: { fontFamily: "JetBrains Mono", cqw: 1.6, weight: 500 }

spacing:
  pad-x: "5cqw"
  unit: "8px"

components:
  card:
    rounded: "6px"
    background: "{colors.paper-2}"
  pill:
    rounded: "6px"
    background: "{colors.accent}"
    color: "{colors.accent-ink}"
---
# Design: Entreprise — charte provisoire

The locked system. Every Hallmark run reads this first and pages share it. Change it on purpose; the file is the rule.
Charte : **entreprise**. Ce fichier est **généré** : on modifie `design-system/brands/entreprise/tokens.json` et `BRAND.md`, puis `python3 scripts/build_tokens.py`.

## System
- Genre: modern-minimal
- Shape of the first page: (choisie par projet)
- Theme: custom (vibe: "clair, sobre, institutionnel, un bleu signal")
- Status: placeholder · version 0.1.0

## Tokens
`tokens.css` (copié à côté de ce fichier dans chaque projet) is the source of truth for the web. The roles:
```css
:root {
  --color-paper: #F7F6F3;
  --color-paper-2: #EEECE7;
  --color-paper-3: #E2DFD8;
  --color-ink: #16181D;
  --color-ink-2: #3A3D45;
  --color-muted: #5E616B;
  --color-rule: #D3D0C8;
  --color-accent: #1F4FD8;
  --color-accent-ink: #FFFFFF;
  --color-focus: #1F4FD8;
  --font-display: "Inter", system-ui, sans-serif;  --font-body: "Inter", system-ui, sans-serif;  --font-mono: "JetBrains Mono", ui-monospace, monospace;
  --radius-card: 6px;  --radius-pill: 6px;
}
```

## Controls
- Primary: fill `accent`, text `accent-ink` · radius 6px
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
- Logo: aucun (à fournir) · top-right · opacité 0.9.
- Texture: grain 0.04, vignette 0.25.

## Marque
**Statut : provisoire.** Charte des projets d'entreprise. Ce design system est un placeholder neutre. Tant que `tokens.json` → `meta.status` vaut `placeholder`, l'agent le signale et demande la vraie charte avant toute livraison client.

### Positionnement
- À remplir : qui parle, à qui, pour quoi faire (une phrase chacun).

### Voix et ton
- À remplir : 3 adjectifs, et 3 adjectifs que la marque n'est **pas**.

### À faire
- Une seule couleur signal (`accent`) par plan ; le reste en `paper` / `ink`.
- Un mouvement dominant par film (`motion.current`), les autres directions ont un sens.
- Texte dans la zone title-safe (80 %), éléments dans l'action-safe (90 %).

### À éviter
- Dégradé violet→bleu, emoji comme icône, fondu seul en entrée, interpolation linéaire.
- Chiffres, logos clients ou témoignages inventés.

## Exports
`tokens.css` (web, HyperFrames), `theme.ts` (Remotion), `brand.json` (ffmpeg-skill `--brand`), `shorts-theme.json` (remotion-shorts-skill `theme`). Générés dans `design-system/brands/entreprise/build/`, copiés dans chaque projet par `scripts/new_project.py`.
