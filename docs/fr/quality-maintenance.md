[Tous les skills](README.md) · [English](../en/quality-maintenance.md)

# quality-maintenance

**Tout l'entretien d'un projet en un passage.**

## Pourquoi

Le code mort, les tests instables, une CI lente et une vieille documentation grandissent lentement. Personne n'a le temps de tout regarder.

## Quand l'utiliser

- Vous voulez un contrôle régulier, par exemple chaque mois.
- Vous voulez corriger plusieurs sujets ensemble.
- Vous ne savez pas par où commencer.

## Ce qu'il va faire

1. Lance tous les contrôles ensemble, avec des scripts.
2. Lit le court résumé, et ouvre seulement les skills qui ont du travail.
3. Donne un tableau de priorités, et attend votre choix.
4. Corrige un sujet à la fois, avec les tests après chacun.
5. Relance les contrôles et compare.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Fais la maintenance du projet » | Le tableau de priorités, puis les corrections que vous acceptez. |
| « Un check-up, sans correction » | Le tableau seulement. |
| « Maintenance : code mort et doc seulement » | Les deux sujets. |

## Ce que vous recevez

Pour chaque sujet : avant, après, ce qui est corrigé et ce qui reste.

## Limites

- Ne corrige rien avant votre accord.
- Chaque sujet a aussi son propre skill, pour un seul cas.

## Ce qu'il lui faut

git et Python 3.8. Il utilise `quality-dead-code`, `quality-design-system`, `quality-flaky-tests`, `quality-ci-speed`, `quality-memory-leaks`, `project-architecture`, `project-security` et `project-docs`, s'ils sont installés.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/quality-maintenance/SKILL.md)
