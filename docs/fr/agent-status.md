[Tous les skills](README.md) · [English](../en/agent-status.md)

# agent-status

**Savoir en 20 secondes ce que votre agent a fait, ce qu'il fait et ce qui lui reste à faire.**

## Pourquoi

Vous posez souvent les mêmes questions à chaque agent. Il répond de mémoire, oublie une demande, ou dit « fait » sans preuve.

## Quand l'utiliser

- Vous revenez dans une session et vous ne savez plus où elle en est.
- Plusieurs agents travaillent en même temps.
- Vous voulez savoir si les tests et `/quality-review` ont vraiment réussi.

## Ce qu'il va faire

1. Lit l'état réel : fichiers, commits, pull request, tâches en cours.
2. Le compare avec chaque demande que vous avez faite dans la session.
3. Donne un rapport de 20 lignes au plus, puis continue son travail.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « /agent-status » | Le rapport complet. |
| « Il te reste quoi à faire ? » | Les étapes restantes en premier. |
| « Tu as bien fait la /quality-review ? » | Une réponse claire : faite, à refaire, pas lancée ou inconnue. |

## Ce que vous recevez

La mission, ce qui est fait, en cours et restant, les contrôles, l'état du code, les problèmes, et ce qui vous attend.

## Limites

- Ne change rien, et ne lance ni test ni revue.
- Il parle pour la session où vous l'appelez. Appelez-le dans chaque session pour suivre plusieurs agents.
- Une revue faite avant le dernier changement de code compte comme « à refaire ».

## Ce qu'il lui faut

Rien. Avec git, le rapport est plus exact.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/agent-status/SKILL.md)
