[Tous les skills](README.md) · [English](../en/dev-fix-bug.md)

# dev-fix-bug

**Trouver la vraie cause d'un défaut, la corriger, et l'empêcher de revenir.**

## Pourquoi

Une correction faite au hasard cache le défaut. Il revient plus tard, et il coûte plus cher.

## Quand l'utiliser

- Quelque chose plante ou donne un mauvais résultat.
- Un test échoue. S'il échoue seulement de temps en temps, utilisez [quality-flaky-tests](quality-flaky-tests.md).
- Une première correction n'a pas tenu.

## Ce qu'il va faire

1. Fait apparaître le défaut avec une commande courte.
2. Coupe le problème en deux jusqu'à isoler la cause.
3. Prouve la cause avec un essai à la fois.
4. Corrige à la cause, et cherche la même erreur ailleurs.
5. Laisse un test qui échouait avant.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « L'application plante quand j'ouvre ce fichier » | La cause en une phrase, la correction et son test. |
| « Ce test échoue depuis hier » | Trouve le changement qui l'a cassé, puis corrige la cause. |
| « Ça marche chez moi, pas sur le serveur » | Compare la version, les réglages, le fuseau horaire et les données. |

## Ce que vous recevez

La cause, la correction, la preuve avant et après, et ce qui n'a pas été vérifié.

## Limites

- Ne dit pas « corrigé » si le défaut n'a pas pu être reproduit.
- Ne désactive pas un test pour obtenir un résultat vert.

## Ce qu'il lui faut

Rien. Les outils de votre projet suffisent.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/dev-fix-bug/SKILL.md)
