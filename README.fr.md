<div align="center">

# Skills

### Les skills d'agent que j'utilise chaque jour : comprendre un projet, construire, corriger, vérifier, publier. Peu de jetons, des résultats prouvés.

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-2b2d30)](#les-skills)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-ready-2b2d30?logo=claude&logoColor=d97757)](https://claude.com/claude-code)
[![Python 3](https://img.shields.io/badge/Python-3-2b2d30?logo=python&logoColor=6fa8dc)](docs/fr/install.md)
[![License](https://img.shields.io/badge/license-MIT-2b2d30)](#licence)

**[English](README.md)** · **Français**

**[Documentation](docs/fr/README.md)** · **[Installer](#installer)** · **[Règles d'écriture](docs/fr/writing-rules.md)** · **[Issues](https://github.com/pasquelin/skills/issues)**

</div>

---

Un skill est un dossier d'instructions pour un agent IA. Il lui donne une méthode testée, des limites et des outils, seulement quand une demande en a besoin.
Vous demandez avec vos mots. **Ouvrez un skill pour lire pourquoi il existe, quand l'utiliser, ce qu'il va faire, et des exemples.**

## Les skills

### Comprendre un projet

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`project-audit`](docs/fr/project-audit.md) | Comprendre un projet vite, puis savoir ce qui ne va vraiment pas. | « Explique-moi vite ce projet » |
| [`compliance-audit`](docs/fr/compliance-audit.md) | Trouver quelles lois sur les données et l'IA s'appliquent, et où le code ne les respecte pas. | « Mon application respecte-t-elle le RGPD ? » |
| [`graphify`](docs/fr/graphify.md) | Transformer un projet en carte que l'on peut interroger. | « /graphify . » |

### Préparer le travail de l'IA

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`project-setup`](docs/fr/project-setup.md) | Donner de bonnes bases à vos agents IA, sans gaspiller de jetons. | « Optimise mon AGENTS.md » |
| [`skill-updater`](docs/fr/skill-updater.md) | Améliorer vos skills avec les meilleurs skills publics, preuve à l'appui. | « Mets à jour mes skills » |

### Construire

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`issue-writer`](docs/fr/issue-writer.md) | Transformer une idée en tâches prêtes à construire. | « Je veux que les gens reçoivent leurs rappels au bon moment » |
| [`feature-builder`](docs/fr/feature-builder.md) | D'une demande à une fonction qui marche, et rien de plus. | « Fais l'issue 42 » |
| [`bug-fixer`](docs/fr/bug-fixer.md) | Trouver la vraie cause d'un défaut, la corriger, et l'empêcher de revenir. | « L'application plante quand j'ouvre ce fichier » |
| [`mcp-utcp-tools`](docs/fr/mcp-utcp-tools.md) | Donner les bons outils à une IA, même si votre produit a mille actions. | « Nos agents se trompent d'outil » |

### Vérifier et ranger

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`full-review`](docs/fr/full-review.md) | Finir un travail : aucun doublon, aucun vrai défaut, documentation à jour. | « /full-review » |
| [`memory-leak-review`](docs/fr/memory-leak-review.md) | Trouver ce que votre programme prend et ne rend jamais. | « La mémoire de mon serveur grandit chaque jour » |
| [`cleanup`](docs/fr/cleanup.md) | Supprimer ce qui ne sert plus, sans perdre de travail. | « Fais le ménage » |

### Publier

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`project-docs`](docs/fr/project-docs.md) | Une documentation courte, vraie et facile à lire. | « Mets la documentation à jour » |
| [`seo`](docs/fr/seo.md) | Faire trouver la bonne page par les moteurs de recherche et les IA. | « Google ne trouve pas ma page » |
| [`marketing`](docs/fr/marketing.md) | Des textes que les gens comprennent, croient et suivent. | « Cette page ne vend pas » |
| [`product-screenshots`](docs/fr/product-screenshots.md) | Des images propres du vrai produit, à la bonne taille. | « Fais les images pour l'App Store » |

### 3D et graphismes

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`graphics-testing`](docs/fr/graphics-testing.md) | Prouver qu'une image 3D est juste, aussi quand elle bouge. | « Le rendu est-il toujours correct ? » |
| [`graphics-performance`](docs/fr/graphics-performance.md) | Rendre un moteur 3D plus rapide, avec une mesure qui le prouve. | « Ma scène rame » |
| [`graphics-debugging`](docs/fr/graphics-debugging.md) | Aller d'une image 3D fausse à sa vraie cause. | « Les ombres sautent quand la caméra bouge » |

## Comment ça marche

Vous demandez avec vos mots, dans votre langue. L'agent charge le skill qui correspond, fait le travail, prouve le résultat et rend un rapport.
Un skill se charge par niveaux, pour que le contexte de l'agent reste petit :

| Niveau | Chargé | Taille |
|---|---|---|
| Description | toujours, pour chaque skill installé | environ 150 jetons chacune |
| `SKILL.md` | quand une demande correspond | 1 200 à 3 300 jetons |
| `references/` | un fichier, quand le cas le demande | 400 à 1 300 jetons chacun |
| `scripts/` | jamais lus : l'agent les lance | seulement le résultat court |

`graphify` est l'exception : construire une carte charge environ 9 500 jetons de plus.
Des documents ou des images dans le projet en ajoutent 7 600.
Une question sur une carte existante, non. Tailles mesurées avec Claude Haiku : un autre modèle compte un peu autrement.

Les skills écrits ici suivent trois règles :

- Ils ne publient, ne poussent et ne dépensent rien sans votre accord. Une exception : `cleanup` supprime seul une branche du serveur dont la fusion est prouvée.
- Ils prouvent ce qu'ils disent, et nomment ce qu'ils n'ont pas vérifié.
- Ils ne gardent aucune note entre deux utilisations.

## Installer

Un skill ne s'installe pas seul. Copiez le projet dans un dossier que vous gardez, puis liez les skills à Claude Code.
Pour Codex, remplacez `.claude` par `.agents` dans les commandes.

**macOS et Linux**, tous les skills :

```sh
git clone https://github.com/pasquelin/skills.git
cd skills
mkdir -p ~/.claude/skills
for skill in "$PWD"/skills/*/; do ln -s "${skill%/}" ~/.claude/skills/; done
```

**Windows**, dans PowerShell en administrateur :

```powershell
git clone https://github.com/pasquelin/skills.git
cd skills
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Get-ChildItem skills -Directory | ForEach-Object {
  New-Item -ItemType SymbolicLink -Path "$HOME\.claude\skills\$($_.Name)" -Target $_.FullName
}
```

**Un seul skill**, par exemple `bug-fixer` :

```sh
ln -s "$PWD/skills/bug-fixer" ~/.claude/skills/
```

Ouvrez ensuite une nouvelle session, tapez `/` et cherchez les noms. Demandez avec vos mots, ou tapez `/project-audit`.

| Vous voulez | Faites |
|---|---|
| Mettre à jour | `git pull` dans le dossier `skills` |
| Retirer un skill | `rm ~/.claude/skills/<name>` : seul le lien disparaît |
| Utiliser un autre agent, ou voir ce qu'il faut aux skills | [Page d'installation](docs/fr/install.md) |

## Licence

[MIT](LICENSE), sauf `graphify`. Il vient de [Graphify-Labs](https://github.com/Graphify-Labs/graphify) et garde sa propre licence dans son
dossier : Apache 2.0, et MIT pour ses parties plus anciennes.

Merci à [mattpocock/skills](https://github.com/mattpocock/skills) (idées de `issue-writer` et `full-review`), à
[Codex](https://github.com/openai/codex) et [agent-skills](https://github.com/addyosmani/agent-skills) (idées de `full-review`), et à
[marketingskills](https://github.com/coreyhaines31/marketingskills) (idées de `marketing`). La comparaison d'images de `graphics-testing` est une
réalisation propre de [FLIP](https://research.nvidia.com/publication/2020-07_FLIP) (Andersson et al., 2020). Ses outils viennent de Trillion3D.
