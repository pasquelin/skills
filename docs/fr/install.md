[Tous les skills](README.md) · [English](../en/install.md)

# Installation

Installez seulement les skills que vous utilisez : chaque description est chargée à toutes les sessions.

Sur macOS ou Linux :

```sh
git clone https://github.com/pasquelin/skills.git
cd skills
mkdir -p ~/.claude/skills
ln -s "$PWD/skills/project-audit" ~/.claude/skills/project-audit
```

Sur Windows, dans PowerShell en administrateur :

```powershell
New-Item -ItemType SymbolicLink -Path "$HOME\.claude\skills\project-audit" -Target "$PWD\skills\project-audit"
```

1. Si `~/.claude/skills` contient déjà un dossier du même nom, déplacez-le d'abord.
2. Faites la même chose pour chaque skill voulu.
3. Ouvrez une nouvelle session, puis demandez avec vos mots. Vous pouvez aussi taper `/project-audit`.

`git pull` met à jour tous les skills liés. Pour un autre agent, mettez le lien dans le dossier de skills qu'il lit.

## Ce qu'il faut aux skills

- Python 3.8 ou plus pour les scripts, sur macOS, Linux ou Windows. Ils n'installent rien.
- git pour `claude-full-review`, `cleanup` et `memory-leak-review`. `issue-writer` publie avec [`gh`](https://cli.github.com) ou l'outil du projet.
- Node 18 ou plus pour les outils de `graphics-testing`. Installez les trois skills `graphics-` ensemble : ils partagent les mêmes outils.
- Un nom qui commence par `claude-` marque un skill qui a besoin de Claude Code. Il ne marche pas avec d'autres agents.
- En option, jamais téléchargés sans votre accord : [`jscpd`](https://github.com/kucherenko/jscpd) pour `claude-full-review`, et [Playwright](https://playwright.dev) pour `product-screenshots`.
