[Tous les skills](README.md) · [English](../en/install.md)

# Installation

Les commandes pour macOS, Linux et Windows sont dans le [README](../../README.fr.md#installer). Cette page donne les détails.

- **Tous ou quelques-uns ?** Chaque description est chargée à toutes les sessions, environ 150 jetons par skill. Liez seulement ceux que vous utilisez.
- **Un dossier du même nom existe déjà ?** Regardez-le et déplacez-le d'abord. Le lien prend ensuite sa place.
- **Ne déplacez pas et ne supprimez pas le projet copié.** Les liens pointent vers lui.
- **Codex ?** Remplacez `~/.claude/skills` par `~/.agents/skills` dans les commandes. Appelez un skill avec `$quality-review` :
  depuis sa version 0.176, Codex choisit un skill par son nom seulement.
- **Un autre agent ?** Mettez les liens dans le dossier de skills qu'il lit.

## Ce qu'il faut aux skills

- Python 3.8 ou plus pour les scripts, sur macOS, Linux ou Windows. Ils n'installent rien.
- git pour les skills qui relisent, entretiennent ou rangent. Installez-les ensemble : `quality-review` et `quality-maintenance` appellent les autres.
- `dev-write-issue` publie avec [`gh`](https://cli.github.com) ou l'outil du projet.
- Node 18 ou plus pour les outils de `graphics-testing`. Installez les trois skills `graphics-` ensemble : ils partagent les mêmes outils.
- `quality-reuse-first` peut installer une garde dans un projet, comme hook de Claude Code ou de Codex. `project-architecture` peut installer `dependency-cruiser`. Les deux demandent avant.
- `project-security` utilise aussi `gitleaks`, `osv-scanner` et `semgrep`, si vous les avez.
- bash pour les deux inspecteurs de `publish-store-review`. Sur Windows, utilisez Git Bash. Il marche mieux avec `publish-screenshots`, `publish-marketing` et `project-legal`.
- Tous les skills marchent avec tout agent. `quality-review` utilise les skills natifs de Claude Code s'ils existent, sinon ses propres passes.
- En option, jamais téléchargés sans votre accord : [`jscpd`](https://github.com/kucherenko/jscpd) pour `quality-review` et `quality-dead-code`, et [Playwright](https://playwright.dev) pour `publish-screenshots` et `design-accessibility`.
- Chrome, Chromium ou Edge pour `design-illustration`, qui regarde ses propres images.
