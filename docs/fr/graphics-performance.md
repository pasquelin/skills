[Tous les skills](README.md) · [English](../en/graphics-performance.md)

# graphics-performance

**Rendre un moteur 3D plus rapide, avec une mesure qui le prouve.**

## Pourquoi

Les images par seconde cachent les arrêts courts. Et un gain de 3 % n'est souvent que du bruit.

## Quand l'utiliser

- L'animation est lente ou irrégulière.
- Vous voulez savoir si une optimisation est réelle.

## Ce qu'il va faire

1. Définit la scène, l'objectif et la machine.
2. Mesure seul sur la carte graphique, plusieurs fois, avant et après en alternance.
3. Trouve la limite : processeur, géométrie, pixels ou une passe.
4. Accepte un gain seulement au-dessus du bruit, avec la même image.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Ma scène rame » | Ce qui la limite, puis une correction à la fois, mesurée. |
| « Cette branche est-elle plus rapide ? » | La différence, le bruit et un verdict. |

## Ce que vous recevez

Avant, après, bruit, et l'état de l'image.

## Limites

- Ne baisse pas la qualité sans accord.
- N'appelle pas « temps GPU » un temps du processeur.

## Ce qu'il lui faut

Node 18, et le skill `graphics-testing` installé à côté.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/graphics-performance/SKILL.md)
