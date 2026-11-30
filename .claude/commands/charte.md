---
description: Créer ou mettre à jour le design system (charte) depuis un dépôt GitHub, un site, Figma, un PDF ou des fichiers
argument-hint: perso|entreprise <URL GitHub / site / Figma / chemin de fichiers>
---
Charte : $ARGUMENTS

Premier mot = la charte ciblée (`perso` ou `entreprise`) ; s'il manque, demande-le avant tout.

Charge le skill `studio-design-system` et suis sa procédure « Importer une charte ». Montre le diff de `design-system/brands/<charte>/tokens.json` et les contrastes avant d'écrire, puis `python3 scripts/build_tokens.py`, puis propose de ré-appliquer la charte aux projets en cours de cette charte.
