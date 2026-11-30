---
description: Monter des rushes (dérush, coupe, son, sous-titres, export)
argument-hint: <chemin des rushes + intention>
---
Montage : $ARGUMENTS

Délègue au sous-agent `monteur` avec : chemins des sources, intention, plateforme(s), durée cible, projet (`projects/<slug>/`, à créer avec `new_project.py --brand <charte> --engine ffmpeg` s'il n'existe pas).
Avant de lancer : si la destination ou la durée manquent et changent le résultat, propose en une ligne (« Reels : 9:16, 60 s, −14 LUFS, sous-titres transcrits — OK ? »).
Au retour : relaie les chiffres mesurés et la planche contact, puis lance `controle-qualite`.
