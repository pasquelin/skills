[Tous les skills](README.md) · [English](../en/quality-flaky-tests.md)

# quality-flaky-tests

**Un test rouge veut dire un défaut. Un test vert veut dire aucun.**

## Pourquoi

Quand un nouvel essai suffit pour passer, personne ne croit plus les tests. Les vrais défauts passent alors aussi.

## Quand l'utiliser

- Un test passe, puis échoue, sans changement.
- La CI (contrôles automatiques) n'est verte qu'au deuxième essai.
- Des tests sont désactivés, et personne ne sait pourquoi.

## Ce qu'il va faire

1. Trouve les lignes suspectes et les passages de CI réussis seulement au deuxième essai.
2. Répète le test et compte les échecs.
3. Change une chose à la fois pour trouver la cause : ordre, temps, hasard, réseau, charge.
4. Corrige le test, ou le produit si le défaut est là.
5. Répète encore, et donne le taux avant et après.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Ce test échoue parfois » | Son taux, sa cause et la correction. |
| « La CI passe quand je la relance » | Les tests qui changent, et pourquoi. |
| « Mes nouveaux tests sont stables ? » | Chaque nouveau test, répété de nombreuses fois. |

## Ce que vous recevez

Pour chaque test : les échecs avant et après, et la cause.

## Limites

- Ne cache pas le problème avec une attente plus longue ou un nouvel essai.
- Un échec rare peut rester caché : il donne le nombre d'essais.

## Ce qu'il lui faut

git et Python 3.8. Tous les outils de test. [`gh`](https://cli.github.com) pour lire l'historique de GitHub Actions.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/quality-flaky-tests/SKILL.md)
