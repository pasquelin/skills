[Tous les skills](README.md) · [English](../en/quality-ci-speed.md)

# quality-ci-speed

**Savoir vite si un changement est bon, sans perdre un contrôle.**

## Pourquoi

Une CI (contrôles automatiques) de 15 minutes arrête la personne qui attend. Souvent, une seule étape prend presque tout le temps, et personne ne l'a mesurée.

## Quand l'utiliser

- La CI est lente ou chère.
- Les contrôles avant un envoi prennent trop de temps.
- Vous faites l'entretien du projet.

## Ce qu'il va faire

1. Mesure les derniers passages réels : l'attente, la file, chaque tâche et chaque étape.
2. Trouve le chemin le plus long, le seul qui décide de l'attente.
3. Propose des changements avec leur gain en secondes.
4. Fait un changement à la fois et mesure encore.
5. Prouve que chaque contrôle existe toujours et peut toujours échouer.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Notre CI prend 12 minutes » | Où va le temps, et le plus grand gain d'abord. |
| « Réduis notre facture GitHub Actions » | Le travail inutile ou fait deux fois. |
| « Mon changement a ralenti la CI ? » | La médiane avant et après. |

## Ce que vous recevez

Le temps et le coût avant et après, et le gain de chaque changement.

## Limites

- Ne retire jamais un contrôle pour gagner du temps.
- N'envoie rien et ne lance rien sans votre accord.

## Ce qu'il lui faut

Python 3.8 et [`gh`](https://cli.github.com) pour GitHub Actions. Pour une autre CI, l'agent prend les chiffres lui-même.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/quality-ci-speed/SKILL.md)
