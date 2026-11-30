---
description: Contrôle qualité et livraison d'un rendu
argument-hint: <projet ou fichier> [plateformes]
---
Livraison : $ARGUMENTS

1. Lance le sous-agent `controle-qualite` (chemin du livrable, plateforme, BRIEF.md — rien d'autre).
2. Verdict `corriger`/`refaire` → corrige ou propose, puis relance le contrôle (une seule boucle de plus sans demander).
3. Verdict `livrer` → exports par plateforme dans `renders/`, `check.py --platform` pour chacun, `project.json` → `status: livré`.
4. Résumé à la personne : fichiers, durée, résolution, LUFS, réserves éventuelles (charte provisoire, éléments non vérifiés).
