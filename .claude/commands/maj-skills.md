---
description: Mettre à jour les skills tiers depuis leurs dépôts GitHub
argument-hint: [id de source, ex. hyperframes]
---
1. `python3 scripts/sync_skills.py --update $ARGUMENTS`
2. `git diff --stat .claude/skills` puis lis le diff des `SKILL.md` modifiés : nouveaux skills, renommages, changements de règles.
3. Signale ce qui contredit `AGENT.md` § 5-7 et propose la mise à jour du fichier maître. Ne commite pas sans accord.
