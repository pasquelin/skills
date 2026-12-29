[Tous les skills](README.md) · [English](../en/quality-reuse-first.md)

# quality-reuse-first

**L'IA regarde ce qui existe avant d'écrire du nouveau.**

## Pourquoi

Une IA écrit à partir des fichiers qu'elle a ouverts. Elle ne voit pas qu'un `Badge` existe dans un autre dossier, alors elle en fait un second. Il faut
ensuite corriger chaque copie deux fois.

## Quand l'utiliser

- Avant de demander un nouveau composant, hook, fonction ou service.
- Quand l'IA crée souvent des composants en double.
- Une fois dans chaque projet, pour installer la garde.

## Ce qu'il va faire

1. Cherche par rôle : « status label » trouve `BadgeStatus`, même avec un autre nom.
2. Décide : l'utiliser, l'étendre, le déplacer dans le dossier partagé, ou en écrire un nouveau avec une raison.
3. Installe une garde, si vous êtes d'accord.

## Comment marche la garde

```mermaid
flowchart LR
  A[L'IA veut écrire StatusTag] --> B{Existe-t-il un élément proche ?}
  B -- non --> C[Le fichier est écrit]
  B -- oui --> D[Refus une seule fois : voir BadgeStatus]
  D --> E[L'IA ouvre BadgeStatus]
  E --> F[Elle l'utilise ou l'étend]
  E --> G[Il ne convient pas : second appel, avec la raison]
```

La garde est un petit script. Elle ne consomme aucun jeton quand rien n'est proche. Si elle échoue, le travail continue.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Est-ce qu'un format de date existe déjà ? » | Les fonctions existantes, leur place et leur nombre d'utilisateurs. |
| « Installe la garde contre les doublons » | Le hook, un essai qui montre un refus, puis votre accord pour le commit. |

## Ce que vous recevez

Ce qui a été utilisé, ce qui a été étendu, et la raison de chaque élément nouveau.

## Ce que montre l'essai

Une vraie interface de 1 000 fichiers, sans ses règles écrites. Les mêmes demandes dans des sessions neuves, une fois chacune, avec et sans le skill (décembre 2026).

| Demande | Sans | Avec |
|---|---|---|
| Un bouton qui copie un numéro de téléphone, petit modèle | 84 lignes, toutes à la main | 45 lignes, avec le bouton et le hook du projet |
| Une carte avec des initiales, petit modèle | Nouveau rond fait à la main | L'`Avatar` du projet |
| Une carte avec des initiales, grand modèle | `Avatar`, mais un nouveau format de temps | `Avatar` et le format de temps du projet |
| Une fenêtre de confirmation, et un écran complet | Réutilisation déjà bonne | Pas de différence nette |

L'aide est grande pour un petit modèle et pour de petites demandes. Une session dure environ deux fois plus longtemps. Sur 300 fichiers existants, la garde en refuse 7 %, une fois chacun.

## Limites

- Il compare les noms et les rôles, pas le code. `quality-review` trouve les autres copies après le travail.
- Il ne nettoie pas les doublons présents : c'est le travail de `quality-dead-code`.

## Ce qu'il lui faut

Python 3.8 et git. La garde marche avec Claude Code. Le format de Codex est pris en charge, mais n'a pas été essayé dans une vraie session.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/quality-reuse-first/SKILL.md)
