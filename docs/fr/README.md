[English](../en/README.md) · [Dépôt](../../README.fr.md)

# Documentation

Chaque page dit pourquoi le skill existe, quand l'utiliser, ce qu'il va faire, et donne des exemples.

[Installation](install.md) · [Règles d'écriture](writing-rules.md)

## Les skills

### Comprendre un projet

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`project-audit`](project-audit.md) | Comprendre un projet vite, puis savoir ce qui ne va vraiment pas. | « Explique-moi vite ce projet » |
| [`compliance-audit`](compliance-audit.md) | Trouver quelles lois sur les données et l'IA s'appliquent, et où le code ne les respecte pas. | « Mon application respecte-t-elle le RGPD ? » |
| [`graphify`](graphify.md) | Transformer un projet en carte que l'on peut interroger. | « /graphify . » |

### Préparer le travail de l'IA

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`project-setup`](project-setup.md) | Donner de bonnes bases à vos agents IA, sans gaspiller de jetons. | « Optimise mon AGENTS.md » |
| [`skill-updater`](skill-updater.md) | Améliorer vos skills avec les meilleurs skills publics, preuve à l'appui. | « Mets à jour mes skills » |

### Construire

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`issue-writer`](issue-writer.md) | Transformer une idée en tâches prêtes à construire. | « Je veux que les gens reçoivent leurs rappels au bon moment » |
| [`feature-builder`](feature-builder.md) | D'une demande à une fonction qui marche, et rien de plus. | « Fais l'issue 42 » |
| [`bug-fixer`](bug-fixer.md) | Trouver la vraie cause d'un défaut, la corriger, et l'empêcher de revenir. | « L'application plante quand j'ouvre ce fichier » |
| [`mcp-utcp-tools`](mcp-utcp-tools.md) | Donner les bons outils à une IA, même si votre produit a mille actions. | « Nos agents se trompent d'outil » |

### Vérifier et ranger

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`full-review`](full-review.md) | Finir un travail : aucun doublon, aucun vrai défaut, documentation à jour. | « /full-review » |
| [`memory-leak-review`](memory-leak-review.md) | Trouver ce que votre programme prend et ne rend jamais. | « La mémoire de mon serveur grandit chaque jour » |
| [`cleanup`](cleanup.md) | Supprimer ce qui ne sert plus, sans perdre de travail. | « Fais le ménage » |

### Publier

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`project-docs`](project-docs.md) | Une documentation courte, vraie et facile à lire. | « Mets la documentation à jour » |
| [`seo`](seo.md) | Faire trouver la bonne page par les moteurs de recherche et les IA. | « Google ne trouve pas ma page » |
| [`marketing`](marketing.md) | Des textes que les gens comprennent, croient et suivent. | « Cette page ne vend pas » |
| [`product-screenshots`](product-screenshots.md) | Des images propres du vrai produit, à la bonne taille. | « Fais les images pour l'App Store » |

### 3D et graphismes

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`graphics-testing`](graphics-testing.md) | Prouver qu'une image 3D est juste, aussi quand elle bouge. | « Le rendu est-il toujours correct ? » |
| [`graphics-performance`](graphics-performance.md) | Rendre un moteur 3D plus rapide, avec une mesure qui le prouve. | « Ma scène rame » |
| [`graphics-debugging`](graphics-debugging.md) | Aller d'une image 3D fausse à sa vraie cause. | « Les ombres sautent quand la caméra bouge » |

## Un parcours habituel

`project-audit` → `project-setup` → `issue-writer` → `feature-builder` → `full-review` → `cleanup`

Comprendre, préparer, définir, construire, vérifier, ranger. Chaque skill fonctionne aussi seul.

[Comment ça marche](../../README.fr.md#comment-ça-marche) : ce que l'agent charge, et les trois règles de chaque skill.
