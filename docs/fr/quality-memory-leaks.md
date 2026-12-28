[Tous les skills](README.md) · [English](../en/quality-memory-leaks.md)

# quality-memory-leaks

**Trouver ce que votre programme prend et ne rend jamais.**

## Pourquoi

Une fuite ne se voit pas dans un test de dix secondes. Elle arrête le service après trois jours.

## Quand l'utiliser

- La mémoire grandit, ou un programme ralentit au fil des jours.
- Il y a trop de fichiers, de connexions ou de tâches ouvertes.
- Le code crée des écouteurs, des minuteries, des caches ou des tampons graphiques.

## Ce qu'il va faire

1. Liste avec un script tout ce que le code prend.
2. Suit chaque ressource : à qui est-elle, combien de temps, et chaque chemin la rend-il ?
3. Mesure quand la lecture ne suffit pas : une fuite grandit avec le nombre de répétitions.
4. Corrige chez le propriétaire, et ajoute un test qui répète le cycle.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « La mémoire de mon serveur grandit chaque jour » | La fuite, son chemin, et une mesure avant et après. |
| « Cherche les fuites dans ce module » | Une liste : fuites, cas limités, et doutes à mesurer. |

## Ce que vous recevez

Chaque fuite avec sa place, sa cause et sa preuve.

## Limites

- Ne dit jamais qu'un programme n'a aucune fuite : il dit ce qui a été vérifié.

## Ce qu'il lui faut

Python 3.8. Connaît JavaScript, TypeScript, Rust, Go, Python, Java, Kotlin, C, C++, C#, Swift et Dart.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/quality-memory-leaks/SKILL.md)
