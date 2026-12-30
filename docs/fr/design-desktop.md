[Tous les skills](README.md) · [English](../en/design-desktop.md)

# design-desktop

**Une seule commande, du besoin à une fenêtre utilisable pendant des heures.**

## Pourquoi

Une IA met une page web dans une fenêtre : pas de menu, pas de raccourci, des contrôles géants, et un panneau qui oublie sa taille.

## Quand l'utiliser

- Vous voulez une fenêtre, une fonction ou une application pour macOS ou Windows.
- Un outil métier est dense et difficile à lire.
- Vous voulez l'audit d'une application Electron, Tauri ou native.

## Ce qu'il va faire

1. Lit le projet, et pose trois questions au plus.
2. Trouve l'identité visuelle. S'il n'y en a pas, il lance seul `design-direction`.
3. Donne une place à chaque commande : menu, barre d'outils, panneau, raccourci.
4. Montre une maquette, et attend votre accord avant le code.
5. Contrôle la fenêtre réelle : clavier, tailles, tableaux pleins, thèmes, états.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « /design-desktop ajoute l'historique des alarmes » | Les zones, une maquette, puis le code après votre accord. |
| « Ce tableau de bord est trop chargé » | Ce qui reste visible, ce qui bouge, et pourquoi. |
| « Mon app fait-elle native sur Windows ? » | Les écarts avec les habitudes du système, par gravité. |

## Ce que vous recevez

Une maquette, puis des fenêtres contrôlées avec des captures. Pour un audit, une liste avec des priorités.

## Limites

- Vous décidez. Il peut dire non à une idée, avec une raison et une autre solution.
- Une capture sur un système ne prouve rien pour l'autre : il dit lequel il n'a pas vu.

## Ce qu'il lui faut

Un projet pour macOS ou Windows, dans tout framework. L'application doit démarrer, pour que le skill voie les vraies fenêtres.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/design-desktop/SKILL.md)
