[Tous les skills](README.md) · [English](../en/project-setup.md)

# project-setup

**Donner de bonnes bases à vos agents IA, sans gaspiller de jetons.**

## Pourquoi

À chaque session, l'agent charge vos fichiers de règles. Des règles longues, copiées ou fausses coûtent des jetons à chaque fois, et l'agent refait les mêmes erreurs.

## Quand l'utiliser

- Vous commencez un projet, ou vous ouvrez un ancien projet aux agents IA.
- Les agents oublient les règles, ou lancent des commandes qui n'existent pas.
- Les fichiers de règles sont devenus longs.

## Ce qu'il va faire

1. Mesure ce que chaque session charge avant le premier mot.
2. Lance les commandes et note les vraies, avec leur durée.
3. Met chaque règle à sa place : un contrôle automatique, une règle courte ou la documentation.
4. Écrit une seule source, `AGENTS.md`, que les autres fichiers importent.
5. Compare une petite tâche avant et après, quand c'est possible.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Optimise mon AGENTS.md » | Un fichier plus court, et un tableau qui dit où est passée chaque ancienne règle. |
| « Prépare ce projet pour l'IA » | De vraies commandes, des limites, un contrôle rapide, et ce qui attend votre décision. |
| « Mes agents font toujours la même erreur » | Cherche un contrôle automatique au lieu d'ajouter une règle. |

## Ce que vous recevez

Des règles plus courtes, et le nombre de jetons avant et après.

## Limites

- Ne retire aucune règle sans vous le dire.
- N'installe aucun contrôle et ne change aucune permission sans votre accord.

## Ce qu'il lui faut

Python 3.8.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/project-setup/SKILL.md)
