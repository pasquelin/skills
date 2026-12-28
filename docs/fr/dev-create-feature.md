[Tous les skills](README.md) · [English](../en/dev-create-feature.md)

# dev-create-feature

**D'une demande à une fonction qui marche, et rien de plus.**

## Pourquoi

Une IA aime en ajouter trop, réécrire ce qui existe et dire « fini » sans essai. Ce skill demande une preuve.

## Quand l'utiliser

- Un ticket est prêt à construire.
- Vous demandez une fonction en une phrase.
- Un travail est commencé et doit être fini.

## Ce qu'il va faire

1. Lit la demande, les règles et la fonction la plus proche.
2. Cherche ce qui existe déjà, pour le réutiliser.
3. Fait un plan court si le travail a plusieurs étapes.
4. Construit le chemin le plus mince qui marche, puis les autres cas.
5. L'essaie en vrai, et vérifie chaque condition de réussite.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Fais l'issue 42 » | La fonction, ses tests, et l'état de chaque condition. |
| « Ajoute un export CSV pour le comptable » | Réutilise le code CSV existant, essaie un vrai téléchargement, et vous dit ses choix. |
| « Continue le travail de cette branche » | Lit ce qui est fait, puis termine ce qui manque. |

## Ce que vous recevez

Du code prêt à relire, les preuves, et les choix faits pour vous.

## Limites

- N'ajoute rien que vous n'avez pas demandé.
- N'ajoute aucune dépendance et ne pousse rien sans accord.

## Ce qu'il lui faut

Rien. Les outils de votre projet suffisent.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/dev-create-feature/SKILL.md)
