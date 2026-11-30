---
description: Ouvrir une nouvelle production — crée le projet et conduit le brief
argument-hint: <idée ou demande en une phrase>
---
Nouvelle production : $ARGUMENTS

1. Charte : perso ou entreprise ? Si la demande ne le dit pas, c'est ta première question (seule, avant le reste).
   Puis déduis le moteur (`AGENT.md` § 5, en respectant `remotion_allowed` de la charte) et un slug court ; lance `python3 scripts/new_project.py <slug> --brand <charte> --engine <moteur> --format <format>`.
2. Remplis dans `projects/<slug>/BRIEF.md` tout ce que la demande dit déjà ; mesure ce qui se mesure (rushes dans `inbox/` : `probe.py`).
3. Pose en **un seul message** les questions restantes (objectif, plateforme, durée, matière, ton, critères d'acceptation), chacune avec ta proposition par défaut.
4. Une fois les réponses reçues : complète `BRIEF.md`, passe `project.json` → `status` à `direction`, et propose la phase Direction (AGENT.md § 4).
