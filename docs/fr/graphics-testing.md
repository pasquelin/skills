[Tous les skills](README.md) · [English](../en/graphics-testing.md)

# graphics-testing

**Prouver qu'une image 3D est juste, aussi quand elle bouge.**

## Pourquoi

Beaucoup de défauts 3D sont invisibles sur une image fixe : traînées, ombres qui tremblent, reflets en retard. Une belle capture ne prouve rien.

## Quand l'utiliser

- Après chaque changement du code de rendu.
- Avant une fusion ou une version d'un moteur 3D.

## Ce qu'il va faire

1. Choisit les tests selon votre changement.
2. Capture le même trajet de caméra : référence, seconde référence, test.
3. Compare comme un œil, et montre les trois pires images.
4. Partage la carte graphique entre les agents avec une file d'attente.
5. Donne PASS, FAIL, INCONCLUSIVE ou NOT RUN pour chaque mécanisme.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Le rendu est-il toujours correct ? » | Une ligne par mécanisme, avec sa preuve. |
| « Vérifie les ombres en mouvement » | La première image fausse, l'endroit et une image de la différence. |

## Ce que vous recevez

Un verdict par mécanisme, et une planche : référence, test, différence.

## Limites

- Ne remplace jamais une référence pour obtenir PASS.
- N'arrête jamais le travail d'un autre agent.

## Ce qu'il lui faut

Node 18. Moteurs web et de bureau : les outils lisent des images PNG.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/graphics-testing/SKILL.md)
