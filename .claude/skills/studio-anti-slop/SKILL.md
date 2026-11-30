---
name: studio-anti-slop
description: Garde-fou anti-AI-slop du studio pour tout ce qui sort — texte (scripts, voix off, accroches, textes à l'écran, pages, posts), vidéo (motion, montage, son), design web et visuels. Inclut les tics de l'IA en français. À charger pour écrire ou relire un texte destiné au public, avant de valider une SPEC, et à chaque contrôle qualité ; aussi quand on dit « ça fait IA », « trop générique », « slop », « humanise ».
---

# Anti-AI-slop

Le slop, c'est le choix par défaut : ce qui conviendrait à n'importe quel sujet et à n'importe quel public. On le chasse partout, pas seulement dans le texte.

| Ce qui sort | Outil | Puis |
|---|---|---|
| Texte (script, voix off, accroche, texte à l'écran, page, post, description) | `humanizer`, mode intégré | § 1 (français) |
| Vidéo motion | `remotion-motion-graphics` (Remotion) ou `motion-doctrine` (HyperFrames) | § 2 |
| Montage, son | `ffmpeg-skill` | § 2 |
| Page web, UI | `hallmark` : plancher + `sloplint --render` à zéro FAIL | § 3 |
| Affiche, visuel, miniature | `canvas-design` | § 3 |

**Ne jamais réécrire** : les paroles transcrites (un sous-titre reproduit ce qui est dit), les citations, les mentions légales, ni le texte de la personne sans sa demande. Si elle fournit un échantillon de sa plume, on imite cet échantillon, même s'il contient des tirets ou des triades.

## Méthode

1. **Prévenir.** Avant d'écrire, noter les faits disponibles : noms, chiffres sourcés, lieux, gestes concrets. Une phrase qui n'apporte aucun fait n'est pas écrite. Le détail précis vaut mieux que l'importance proclamée.
2. **Passer** `humanizer` sur le texte, puis la liste du § 1.
3. **Vérifier** que rien n'a été perdu ni changé : faits, noms, chiffres, dates, citations.
4. **Rendre compte** en une ligne dans `SPEC.md` ou `REVIEW.md` : « Anti-slop : N tics corrigés (types) ».

## 1. Tics de l'IA en français

Les catalogues publics sont écrits pour l'anglais. Voici leurs équivalents français. Une occurrence de la colonne « structure » suffit à agir.

**Structure**
- Opposition mise en scène : « Ce n'est pas X, c'est Y », « Bien plus qu'un X », « Loin d'être un simple X ».
- Ouverture en décor : « Dans un monde où… », « À l'heure où… », « À l'ère du numérique… ».
- Accroche-question par défaut : « Vous êtes-vous déjà demandé… ? », « Et si… ? », « Le secret ? ».
- Triades systématiques : « simple, rapide et efficace ».
- Chute d'une ligne qui répète l'idée : « Et ça change tout. », « Le résultat ? Bluffant. »
- Conclusion annoncée : « En somme », « En définitive », « Vous l'aurez compris », « Pour conclure ».
- Tiret cadratin à l'anglaise en milieu de phrase. En français, on utilise la virgule, les parenthèses ou les deux-points.
- Majuscule à chaque mot d'un titre (« Notre Nouvelle Offre »). C'est fautif en français.
- Puces qui commencent toutes par une étiquette en gras suivie de deux-points ; emoji en tête de puce.

**Lexique**
- Inflation : incontournable, révolutionnaire, véritable (« un véritable atout »), booster, sublimer, au cœur de, enjeu clé, de pointe, fluide, sans couture, innovant, optimal, l'art de…, le meilleur des deux mondes.
- Traductions de chatbot : « plongeons dans », « décortiquons », « embarquez pour », « le voyage de… », « naviguer dans ».
- Remplissage : « Il est important de noter que », « Il convient de souligner », « Force est de constater ».
- Autorité empruntée : « les experts s'accordent », « de nombreuses études montrent », sans source.
- Appels à l'action creux : « N'attendez plus », « en un clic », « à portée de main ».

**À l'oral (voix off, script)** : phrases de plus de 20 mots, énumérations qu'on ne peut pas suivre à l'oreille, chiffres ronds sans source, conclusion morale.

## 2. Slop vidéo

**Motion**
- Fondu seul en entrée, interpolation linéaire, tout qui entre en même temps.
- Tout centré, plan après plan.
- Micro-mouvement décoratif appliqué à tout (texte qui « respire » sans raison). Un mouvement doit servir le récit.
- Zoom lent (Ken Burns) appliqué uniformément à chaque image : on le choisit image par image.

**Imagerie**
- Particules lumineuses, glow néon, dégradé violet→bleu, globe numérique, points reliés en réseau.
- Faux code qui défile, fausse interface dessinée, mains robotiques, cerveau lumineux.

**Son**
- Un « whoosh » à chaque transition, une montée sonore (riser) avant chaque titre.
- Musique d'entreprise « inspirante » par défaut, voix de synthèse au débit monotone.

**Sous-titres** : un emoji par mot, des couleurs aléatoires, plus de 4 mots par groupe.

**Contenu** : plans d'illustration (stock) sans lien avec le propos, chiffres ou logos clients inventés, image générée avec du texte illisible ou des mains déformées.

## 3. Slop design et visuel

- Tout le plancher Hallmark : tokens partout, pas d'emoji-icône, pas de carte dans une carte, pas de dégradé violet→bleu, pas d'étiquettes en capitales espacées.
- Effets appliqués par réflexe : ombres molles partout, coins très arrondis sur tout, glassmorphism, blobs, illustrations « corporate memphis ».
- Maquette 3D de téléphone qui flotte, bandeau de logos ou statistiques inventés, témoignages fictifs.
- Composition symétrique centrée par défaut, trois cartes identiques côte à côte.

## Arbitrage

Ce skill passe **avant** les règles de style d'un skill tiers qui produiraient l'un de ces tics. Exemple : la règle « chaque image fixe reçoit un Ken Burns » de `remotion-motion-graphics` cède devant le § 2. La charte (`DESIGN.md`) et la personne passent avant ce skill.
