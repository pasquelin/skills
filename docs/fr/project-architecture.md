[Tous les skills](README.md) · [English](../en/project-architecture.md)

# project-architecture

**Un dossier `src` clair, et un contrôle qui le garde clair.**

## Pourquoi

Sans règle, chaque fichier peut importer chaque autre fichier. Après quelques mois, un changement touche dix dossiers, et personne ne sait où va un fichier.
Une personne ou une IA ajoute alors une copie, car c'est plus facile.

## Quand l'utiliser

- Le dossier `src` est difficile à comprendre, ou `utils` contient tout.
- Un changement casse une autre fonction, ou il y a des imports circulaires.
- Vous commencez un projet et vous voulez une bonne structure dès le premier jour.

## Ce qu'il va faire

1. Mesure les vrais liens entre les dossiers. Il ne juge pas selon ses goûts.
2. Propose une seule forme, avec des exemples de vos fichiers. Vous décidez.
3. Installe un contrôle qui refuse les nouveaux imports interdits. Les défauts présents attendent dans une liste.
4. Déplace les fichiers par petites étapes, avec des tests verts après chacune.
5. Écrit cinq lignes dans `AGENTS.md` : où va un nouveau fichier.

## Les mots

| Mot | Sens |
|---|---|
| Cycle | Le fichier A a besoin de B, et B a besoin de A. On ne peut pas en changer un seul. |
| Fonction (`feature`) | Tout le code d'un sujet, par exemple les commandes : écrans, requêtes, types. |
| Partagé (`shared`) | Le code que deux fonctions au moins utilisent. |
| État de départ (`baseline`) | La liste des défauts présents. Elle ne fait que raccourcir. |

## La loi de toutes les formes

```mermaid
flowchart TD
  app[app : démarrage et routes] --> features[features : un dossier pour chaque sujet]
  app --> shared[shared : composants et outils communs]
  features --> shared
```

Les flèches vont dans un seul sens. `shared` ne connaît jamais une fonction.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Réorganise mon dossier src » | La mesure, une proposition, puis les déplacements après votre accord. |
| « Pourquoi ai-je des imports circulaires ? » | Les fichiers du cycle, et le lien à couper d'abord. |
| « Où est-ce que je mets ce fichier ? » | Un seul endroit, avec la raison. |

## Ce que vous recevez

L'état avant et après : cycles, fichiers mal placés, dossiers touchés par un changement typique. Et ce qui reste à faire.

## Ce que montre l'essai

La même question sur un vrai projet de 1 000 fichiers, une fois avec et une fois sans le skill. Les deux réponses étaient bonnes. Avec le skill, la réponse a pris 75 secondes au lieu de 106, et a coûté 30 % de moins. Le plus grand cycle, 124 fichiers, venait de quatre imports de type.

## Limites

- Il ne change aucun comportement et n'ajoute aucune couche inutile.
- Il lit les liens en JavaScript, TypeScript, Vue, Svelte et Python. Pour les autres langages, il donne seulement les tailles et l'historique.
- Les déplacements causent des conflits avec les branches ouvertes : il vous prévient avant.

## Ce qu'il lui faut

Python 3.8 et git. Pour le contrôle en JavaScript ou TypeScript : `dependency-cruiser`, installé avec votre accord.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/project-architecture/SKILL.md)
