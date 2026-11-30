---
name: studio-design-system
description: Chartes du studio (perso et entreprise) — importer une charte (dépôt GitHub de design system, site web, Figma, PDF, fichiers), la convertir en design-system/brands/<charte>/tokens.json, la générer et l'appliquer à chaque moteur (Remotion theme.ts, HyperFrames/Hallmark DESIGN.md + tokens.css, FFmpeg brand.json, Shorts theme). À charger pour toute question de couleurs, polices, logo, charte, tokens ou « notre style ».
---

# Design system du studio

Deux chartes : `design-system/brands/perso/` (projets personnels) et `design-system/brands/entreprise/` (projets d'entreprise). Chacune a sa source unique `tokens.json` + `BRAND.md` et ses fichiers `assets/fonts|logos/`. Générateur : `python3 scripts/build_tokens.py [--brand <charte>]`. Application : `python3 scripts/new_project.py --apply-brand <dossier> --engine <moteur>`.

**Toujours savoir de quelle charte on parle.** Une demande ambiguë (« mets à jour la charte ») → demander : perso ou entreprise ? Ne jamais copier une valeur d'une charte vers l'autre sans demande explicite.

## Correspondances (qui lit quoi)

| Rôle `color.*` | CSS (`tokens.css`) | Remotion (`theme.colors`) | FFmpeg (`brand.json`) | Shorts |
|---|---|---|---|---|
| `paper` fond | `--color-paper` | `paper` | `background`, `outline` | `bg` |
| `ink` texte | `--color-ink` | `ink` | `text` | `fg` |
| `accent` signal | `--color-accent` | `accent` | `primary`, `accent` | `accent` |
| `accent-ink` texte sur accent | `--color-accent-ink` | `accentInk` | — | `accentText` |
| `muted` | `--color-muted` | `muted` | `upcoming` (karaoké) | — |

Polices : `font.display|body|mono` (`family`, `weight`, `file` relatif à `design-system/`). `font.display.shorts` ∈ {Anton, Poppins, Inter} (seules polices du template Shorts). Motion : `motion.easing.*` donne à la fois la bézier (CSS/Remotion) et l'équivalent GSAP (HyperFrames).

## Importer une charte

0. **Cibler** la charte : `perso` ou `entreprise`. Tous les chemins ci-dessous sont dans `design-system/brands/<charte>/`.

1. **Collecter**, selon la source :
   - **Dépôt GitHub de design system** : cloner en lecture seule dans un dossier temporaire (`git clone --depth 1`), puis chercher dans l'ordre : `tokens.json` / `*.tokens.json` (DTCG, Style Dictionary), `tailwind.config.*` (`theme.extend.colors`, `fontFamily`), `:root { --… }` dans les CSS/SCSS, `theme.ts` / `theme.js` (MUI, Chakra, styled-components), `DESIGN.md`, dossiers `fonts/` et `logo*/`. Dépôt privé : demander à la personne de l'ajouter à la session.
   - **Site web** : `npx hyperframes capture <url> --json` → `extracted/tokens.json`, captures d'écran, logos. Regarder les captures avant de choisir.
   - **Figma** : skill `figma` (`npx hyperframes figma tokens <fileKey>`).
   - **PDF de charte / images** : lire les pages, relever hex, polices, règles d'usage du logo.
2. **Mapper** vers les rôles ci-dessus. Plusieurs couleurs de marque → une seule `accent` ; les autres vont dans `BRAND.md` (§ « Couleurs secondaires ») et ne sont utilisées que si la charte l'exige. Ne jamais arrondir un hex ni deviner une police.
3. **Polices et logos** : copier les fichiers dans `design-system/brands/<charte>/assets/fonts|logos/` (vérifier que la licence autorise l'usage), renseigner `font.*.file` et `video.logo.file`. Police introuvable : la plus proche disponible, et le dire.
4. **Montrer** à la personne : le diff de `tokens.json`, les contrastes (`ink/paper` ≥ 7:1, `accent-ink/accent` ≥ 4.5:1), les choix faits. Attendre l'accord.
5. **Écrire** : `tokens.json` (`meta.status` → `"validated"`, `meta.version` incrémentée), `BRAND.md` (voix, à faire / à éviter, extraits de la charte), puis `python3 scripts/build_tokens.py --brand <charte>` (doit afficher zéro avertissement de contraste ou l'expliquer).
6. **Propager** : pour chaque projet non livré **de cette charte** (`project.json` → `brand`), proposer `--apply-brand`.

## Règles

- `DESIGN.md` et `build/` sont générés : ne jamais les éditer.
- Pas de charte réelle reproduite de mémoire. Pas de charte d'une marque tierce sans que la personne en ait le droit.
