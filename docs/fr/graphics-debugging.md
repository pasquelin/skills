[Tous les skills](README.md) · [English](../en/graphics-debugging.md)

# graphics-debugging

**Aller d'une image 3D fausse à sa vraie cause.**

## Pourquoi

Un flou ou une marge plus grande peut cacher un défaut 3D. Il revient plus tard, ailleurs.

## Quand l'utiliser

- Écran noir, traînées, scintillement, ombres absentes, mauvaises couleurs.
- L'image est juste sur une carte et fausse sur une autre.

## Ce qu'il va faire

1. Fait revenir le défaut dans la plus petite scène.
2. Trouve la première étape fausse de l'image.
3. Prouve la cause avant la correction.
4. Corrige à cet endroit, et garde la scène comme test.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Les ombres sautent quand la caméra bouge » | La première étape fausse, la cause et la correction. |
| « L'écran est noir » | D'abord les erreurs de la carte graphique, puis l'image coupée en deux. |

## Ce que vous recevez

La cause avec sa place dans le code, et la preuve avant et après.

## Limites

- N'accuse pas le pilote sans un cas minimal.
- Ne cache pas un défaut avec un filtre.

## Ce qu'il lui faut

Node 18, et le skill `graphics-testing` installé à côté.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/graphics-debugging/SKILL.md)
