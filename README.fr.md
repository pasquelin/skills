<div align="center">

# Skills

### Les skills d'agent que j'utilise chaque jour : comprendre un projet, construire, corriger, vérifier, publier. Peu de jetons, des résultats prouvés.

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-2b2d30)](#les-skills)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-ready-2b2d30?logo=claude&logoColor=d97757)](https://claude.com/claude-code)
[![Python 3](https://img.shields.io/badge/Python-3-2b2d30?logo=python&logoColor=6fa8dc)](docs/fr/install.md)
[![License](https://img.shields.io/badge/license-MIT-2b2d30)](#licence)

**[English](README.md)** · **Français**

**[Documentation](docs/fr/README.md)** · **[Installer](#installer)** · **[Règles d'écriture](docs/fr/writing-rules.md)** · **[Ressources externes](docs/fr/resources.md)** · **[Issues](https://github.com/pasquelin/skills/issues)**

</div>

---

Un skill est un dossier d'instructions pour un agent IA. Il lui donne une méthode testée, des limites et des outils, seulement quand une demande en a besoin.
Vous demandez avec vos mots. **Ouvrez un skill pour lire pourquoi il existe, quand l'utiliser, ce qu'il va faire, et des exemples.**

## Les skills

### `project-` Comprendre et préparer un projet

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`project-audit`](docs/fr/project-audit.md) | Comprendre un projet vite, puis savoir ce qui ne va vraiment pas. | « Explique-moi vite ce projet » |
| [`project-legal`](docs/fr/project-legal.md) | Trouver quelles lois sur les données et l'IA s'appliquent, et où le code ne les respecte pas. | « Mon application respecte-t-elle le RGPD ? » |
| [`project-setup`](docs/fr/project-setup.md) | Donner de bonnes bases à vos agents IA, sans gaspiller de jetons. | « Optimise mon AGENTS.md » |
| [`project-architecture`](docs/fr/project-architecture.md) | Un dossier `src` clair, et un contrôle qui le garde clair. | « Réorganise mon dossier src » |
| [`project-security`](docs/fr/project-security.md) | Trouver ce qu'un attaquant peut vraiment faire, puis le fermer. | « Est-ce que mon API est sûre ? » |
| [`project-docs`](docs/fr/project-docs.md) | Une documentation courte, vraie et facile à lire. | « Mets la documentation à jour » |
| [`graphify`](docs/fr/graphify.md) | Transformer un projet en carte que l'on peut interroger. | « /graphify . » |

### `dev-` Écrire le besoin, construire, corriger

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`dev-write-issue`](docs/fr/dev-write-issue.md) | Transformer une idée en tâches prêtes à construire. | « Je veux que les gens reçoivent leurs rappels au bon moment » |
| [`dev-create-feature`](docs/fr/dev-create-feature.md) | D'une demande à une fonction qui marche, et rien de plus. | « Fais l'issue 42 » |
| [`dev-fix-bug`](docs/fr/dev-fix-bug.md) | Trouver la vraie cause d'un défaut, la corriger, et l'empêcher de revenir. | « L'application plante quand j'ouvre ce fichier » |

### `design-` Concevoir les écrans

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`design-mobile`](docs/fr/design-mobile.md) | Une commande : ranger les fonctions, maquette, code et contrôle pour téléphone et tablette. | « /design-mobile ajoute les rappels » |
| [`design-desktop`](docs/fr/design-desktop.md) | Une commande : ranger les fonctions, maquette, code et contrôle pour macOS et Windows. | « /design-desktop ajoute l'historique des alarmes » |
| [`design-direction`](docs/fr/design-direction.md) | Donner à l'application son propre style, choisi sur de vrais écrans. | « Ça fait trop IA » |
| [`design-psychology`](docs/fr/design-psychology.md) | Trouver pourquoi les gens ne comprennent pas, n'ont pas confiance ou abandonnent, avec une science prouvée et sans piège. | « Pourquoi les gens quittent mon inscription ? » |
| [`design-accessibility`](docs/fr/design-accessibility.md) | Faire les vraies tâches comme les personnes handicapées, corriger les obstacles, tester de nouveau. WCAG, RGAA, ADA, loi européenne. | « Mon site est-il utilisable par un aveugle ? » |
| [`design-illustration`](docs/fr/design-illustration.md) | Dessiner une illustration, un personnage ou une série, dans le style et les couleurs de votre choix, puis regarder et corriger. | « Dessine un renard sous la lune, montre-moi trois styles » |

### `quality-` Relire un changement, entretenir un projet

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`quality-review`](docs/fr/quality-review.md) | Lot : finir un travail, aucun doublon, aucun vrai défaut, moins de code sans rien perdre, documentation à jour. | « /quality-review » |
| [`quality-reuse-first`](docs/fr/quality-reuse-first.md) | L'IA regarde ce qui existe avant d'écrire du nouveau. | « Arrête de créer des composants en double » |
| [`quality-maintenance`](docs/fr/quality-maintenance.md) | Lot : contrôler tout le projet, et ouvrir seulement les skills qui ont du travail. | « Fais la maintenance du projet » |
| [`quality-dead-code`](docs/fr/quality-dead-code.md) | Retirer le code mort et les doublons, avec une preuve pour chacun. | « Supprime le code mort » |
| [`quality-design-system`](docs/fr/quality-design-system.md) | Utiliser les composants partagés dans chaque page, et refuser le sur mesure. | « Les pages ne se ressemblent pas » |
| [`quality-flaky-tests`](docs/fr/quality-flaky-tests.md) | Trouver pourquoi un test passe puis échoue, et corriger la cause. | « Ce test échoue parfois » |
| [`quality-ci-speed`](docs/fr/quality-ci-speed.md) | Accélérer la CI, avec une mesure et sans perdre un contrôle. | « Notre CI prend 12 minutes » |
| [`quality-memory-leaks`](docs/fr/quality-memory-leaks.md) | Trouver ce que votre programme prend et ne rend jamais. | « La mémoire de mon serveur grandit chaque jour » |

### `publish-` Faire connaître le produit

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`publish-marketing`](docs/fr/publish-marketing.md) | Des textes que les gens comprennent, croient et suivent. | « Cette page ne vend pas » |
| [`publish-seo`](docs/fr/publish-seo.md) | Faire trouver la bonne page par les moteurs de recherche et les IA. | « Google ne trouve pas ma page » |
| [`publish-screenshots`](docs/fr/publish-screenshots.md) | Des images propres du vrai produit, à la bonne taille. | « Fais les images pour l'App Store » |
| [`publish-store-review`](docs/fr/publish-store-review.md) | Trouver ce qu'Apple ou Google peut refuser, avant l'envoi. | « Mon application est-elle prête pour les stores ? » |

### `graphics-` 3D et graphisme

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`graphics-testing`](docs/fr/graphics-testing.md) | Prouver qu'une image 3D est juste, aussi quand elle bouge. | « Le rendu est-il toujours correct ? » |
| [`graphics-performance`](docs/fr/graphics-performance.md) | Rendre un moteur 3D plus rapide, avec une mesure qui le prouve. | « Ma scène rame » |
| [`graphics-debugging`](docs/fr/graphics-debugging.md) | Aller d'une image 3D fausse à sa vraie cause. | « Les ombres sautent quand la caméra bouge » |

### `agent-` Outiller l'IA

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`agent-mcp-tools`](docs/fr/agent-mcp-tools.md) | Donner les bons outils à une IA, même si votre produit a mille actions. | « Nos agents se trompent d'outil » |
| [`agent-status`](docs/fr/agent-status.md) | Savoir en 20 secondes ce que votre agent a fait, ce qu'il fait et ce qui lui reste, avec preuve. | « Où en es-tu ? » |
| [`agent-skills-update`](docs/fr/agent-skills-update.md) | Améliorer vos skills avec les meilleurs skills publics, et corriger les règles officielles qui ont changé. | « Mets à jour mes skills » |

### Ranger votre ordinateur

| Skill | Ce qu'il vous apporte | Vous dites |
|---|---|---|
| [`cleanup`](docs/fr/cleanup.md) | Supprimer ce qui ne sert plus, sans perdre de travail. | « Fais le ménage » |

## Comment ça marche

Vous demandez avec vos mots, dans votre langue. L'agent charge le skill qui correspond, fait le travail, prouve le résultat et rend un rapport.
Un skill se charge par niveaux, pour que le contexte de l'agent reste petit :

| Niveau | Chargé | Taille |
|---|---|---|
| Description | toujours, pour chaque skill installé | environ 150 jetons chacune |
| `SKILL.md` | quand une demande correspond | 1 200 à 3 300 jetons |
| `references/` | un fichier, quand le cas le demande | 400 à 1 300 jetons chacun |
| `scripts/` | jamais lus : l'agent les lance | seulement le résultat court |

`graphify` est l'exception : construire une carte charge environ 6 200 jetons de plus pour du code, et 10 100 avec des documents.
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

**Un seul skill**, par exemple `dev-fix-bug` :

```sh
ln -s "$PWD/skills/dev-fix-bug" ~/.claude/skills/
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

Merci à [mattpocock/skills](https://github.com/mattpocock/skills) (idées de `dev-write-issue` et `quality-review`), à
[Codex](https://github.com/openai/codex) et [agent-skills](https://github.com/addyosmani/agent-skills) (idées de `quality-review`), et à
[marketingskills](https://github.com/coreyhaines31/marketingskills) (idées de `publish-marketing`). Les niveaux de preuve de `design-psychology` viennent d'une idée de
[ux-research-skills](https://github.com/Pixel-Ridge/ux-research-skills). Deux idées de `design-accessibility` viennent de
[accessibility-agents](https://github.com/Community-Access/accessibility-agents) et de
[iOS-Accessibility-Agent-Skill](https://github.com/dadederk/iOS-Accessibility-Agent-Skill). La comparaison d'images de `graphics-testing` est une
réalisation propre de [FLIP](https://research.nvidia.com/publication/2020-07_FLIP) (Andersson et al., 2020). Ses outils viennent de Trillion3D.
