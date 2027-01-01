[English](../en/README.md) · [Dépôt](../../README.fr.md)

# Documentation

Chaque page dit pourquoi le skill existe, quand l'utiliser, ce qu'il va faire, et donne des exemples.

[Installation](install.md) · [Règles d'écriture](writing-rules.md) · [Ressources externes](resources.md)

## Les skills

### `project-` Comprendre et préparer un projet

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`project-audit`](project-audit.md) | Comprendre un projet vite, puis savoir ce qui ne va vraiment pas. | « Explique-moi vite ce projet » |
| [`project-legal`](project-legal.md) | Trouver quelles lois sur les données et l'IA s'appliquent, et où le code ne les respecte pas. | « Mon application respecte-t-elle le RGPD ? » |
| [`project-setup`](project-setup.md) | Donner de bonnes bases à vos agents IA, sans gaspiller de jetons. | « Optimise mon AGENTS.md » |
| [`project-architecture`](project-architecture.md) | Un dossier `src` clair, et un contrôle qui le garde clair. | « Réorganise mon dossier src » |
| [`project-security`](project-security.md) | Trouver ce qu'un attaquant peut vraiment faire, puis le fermer. | « Est-ce que mon API est sûre ? » |
| [`project-docs`](project-docs.md) | Une documentation courte, vraie et facile à lire. | « Mets la documentation à jour » |
| [`graphify`](graphify.md) | Transformer un projet en carte que l'on peut interroger. | « /graphify . » |

### `dev-` Écrire le besoin, construire, corriger

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`dev-write-issue`](dev-write-issue.md) | Transformer une idée en tâches prêtes à construire. | « Je veux que les gens reçoivent leurs rappels au bon moment » |
| [`dev-create-feature`](dev-create-feature.md) | D'une demande à une fonction qui marche, et rien de plus. | « Fais l'issue 42 » |
| [`dev-fix-bug`](dev-fix-bug.md) | Trouver la vraie cause d'un défaut, la corriger, et l'empêcher de revenir. | « L'application plante quand j'ouvre ce fichier » |

### `design-` Concevoir les écrans

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`design-mobile`](design-mobile.md) | Une commande : ranger les fonctions, maquette, code et contrôle pour téléphone et tablette. | « /design-mobile ajoute les rappels » |
| [`design-desktop`](design-desktop.md) | Une commande : ranger les fonctions, maquette, code et contrôle pour macOS et Windows. | « /design-desktop ajoute l'historique des alarmes » |
| [`design-direction`](design-direction.md) | Donner à l'application son propre style, choisi sur de vrais écrans. | « Ça fait trop IA » |
| [`design-psychology`](design-psychology.md) | Trouver pourquoi les gens ne comprennent pas, n'ont pas confiance ou abandonnent, avec une science prouvée et sans piège. | « Pourquoi les gens quittent mon inscription ? » |
| [`design-accessibility`](design-accessibility.md) | Faire les vraies tâches comme les personnes handicapées, corriger les obstacles, tester de nouveau. WCAG, RGAA, ADA, loi européenne. | « Mon site est-il utilisable par un aveugle ? » |
| [`design-illustration`](design-illustration.md) | Dessiner une illustration, un personnage ou une série, dans le style et les couleurs de votre choix, puis regarder et corriger. | « Dessine un renard sous la lune, montre-moi trois styles » |

### `quality-` Relire un changement, entretenir un projet

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`quality-review`](quality-review.md) | Lot : finir un travail, aucun doublon, aucun vrai défaut, moins de code sans rien perdre, documentation à jour. | « /quality-review » |
| [`quality-reuse-first`](quality-reuse-first.md) | L'IA regarde ce qui existe avant d'écrire du nouveau. | « Arrête de créer des composants en double » |
| [`quality-maintenance`](quality-maintenance.md) | Lot : contrôler tout le projet, et ouvrir seulement les skills qui ont du travail. | « Fais la maintenance du projet » |
| [`quality-dead-code`](quality-dead-code.md) | Retirer le code mort et les doublons, avec une preuve pour chacun. | « Supprime le code mort » |
| [`quality-design-system`](quality-design-system.md) | Utiliser les composants partagés dans chaque page, et refuser le sur mesure. | « Les pages ne se ressemblent pas » |
| [`quality-flaky-tests`](quality-flaky-tests.md) | Trouver pourquoi un test passe puis échoue, et corriger la cause. | « Ce test échoue parfois » |
| [`quality-ci-speed`](quality-ci-speed.md) | Accélérer la CI, avec une mesure et sans perdre un contrôle. | « Notre CI prend 12 minutes » |
| [`quality-memory-leaks`](quality-memory-leaks.md) | Trouver ce que votre programme prend et ne rend jamais. | « La mémoire de mon serveur grandit chaque jour » |

### `publish-` Faire connaître le produit

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`publish-marketing`](publish-marketing.md) | Des textes que les gens comprennent, croient et suivent. | « Cette page ne vend pas » |
| [`publish-seo`](publish-seo.md) | Faire trouver la bonne page par les moteurs de recherche et les IA. | « Google ne trouve pas ma page » |
| [`publish-screenshots`](publish-screenshots.md) | Des images propres du vrai produit, à la bonne taille. | « Fais les images pour l'App Store » |
| [`publish-store-review`](publish-store-review.md) | Trouver ce qu'Apple ou Google peut refuser, avant l'envoi. | « Mon application est-elle prête pour les stores ? » |

### `graphics-` 3D et graphisme

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`graphics-testing`](graphics-testing.md) | Prouver qu'une image 3D est juste, aussi quand elle bouge. | « Le rendu est-il toujours correct ? » |
| [`graphics-performance`](graphics-performance.md) | Rendre un moteur 3D plus rapide, avec une mesure qui le prouve. | « Ma scène rame » |
| [`graphics-debugging`](graphics-debugging.md) | Aller d'une image 3D fausse à sa vraie cause. | « Les ombres sautent quand la caméra bouge » |

### `agent-` Outiller l'IA

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`agent-mcp-tools`](agent-mcp-tools.md) | Donner les bons outils à une IA, même si votre produit a mille actions. | « Nos agents se trompent d'outil » |
| [`agent-status`](agent-status.md) | Savoir en 20 secondes ce que votre agent a fait, ce qu'il fait et ce qui lui reste, avec preuve. | « Où en es-tu ? » |
| [`agent-skills-update`](agent-skills-update.md) | Améliorer vos skills avec les meilleurs skills publics, et corriger les règles officielles qui ont changé. | « Mets à jour mes skills » |

### Ranger votre ordinateur

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`cleanup`](cleanup.md) | Supprimer ce qui ne sert plus, sans perdre de travail. | « Fais le ménage » |

## Un parcours habituel

`project-audit` → `project-setup` → `dev-write-issue` → `design-mobile` / `design-desktop` → `dev-create-feature` → `quality-review` → `quality-maintenance` → `cleanup`.

Comprendre, préparer, définir, concevoir, construire, relire, entretenir, ranger. Chaque skill fonctionne aussi seul.

**Un cas ou un lot.** Chaque skill fait un seul métier. Deux skills regroupent les autres : `quality-review` pour un changement,
`quality-maintenance` pour tout un projet. Des scripts contrôlent tout, puis l'agent ouvre seulement les skills utiles. Un lot coûte donc peu de tokens.

[Comment ça marche](../../README.fr.md#comment-ça-marche) : ce que l'agent charge, et les trois règles de chaque skill.
