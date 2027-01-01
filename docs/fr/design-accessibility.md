[Tous les skills](README.md) · [English](../en/design-accessibility.md)

# design-accessibility

**Un expert de l'accessibilité, pour que les personnes handicapées utilisent seules votre site ou votre app, comme tout le monde.**

## Pourquoi

Une IA ajoute des étiquettes d'accessibilité partout et croit que le travail est fini. Les outils automatiques manquent le clavier, le focus caché et le zoom. Une correction peut aussi casser une fonction.

## Quand l'utiliser

- Vous créez un écran ou un composant, et tout le monde doit pouvoir l'utiliser.
- Vous voulez savoir qui est bloqué aujourd'hui sur votre site, votre app mobile ou votre logiciel.
- Un client, une loi ou un store vous demande WCAG, RGAA, ADA ou la loi européenne.

## Ce qu'il va faire

1. Choisit les tâches qui comptent : trouver, se connecter, remplir, corriger une erreur, payer.
2. Les fait comme une personne aveugle, malvoyante, sans souris, sans le son ou avec moins d'animations.
3. Classe les obstacles : bloquant, grave, modéré.
4. Corrige à la source après votre accord, avec les éléments natifs d'abord.
5. Refait le même parcours, lance vos tests fonctionnels, et ajoute un contrôle qui reste.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Mon site est-il utilisable par un aveugle ? » | Le vrai parcours au clavier et l'arbre de lecture, puis les obstacles par gravité. |
| « Rends ce formulaire accessible » | Étiquettes, erreurs, focus et contrastes corrigés, puis testés de nouveau. |
| « La loi européenne me concerne-t-elle ? » | Les questions qui décident, la règle datée, la page officielle. |

## Ce que vous recevez

Un rapport court : où, qui est bloqué, la règle, la correction, et qui l'a vérifiée : un outil, l'IA, ou personne encore.

## Limites

- Il ne déclare jamais un produit « conforme ». Une personne doit signer un audit complet.
- Il n'entend pas un lecteur d'écran. Il vous donne les cinq minutes de contrôle à faire avec un vrai.
- Il ne remplace ni un essai par des personnes handicapées, ni l'avis d'un avocat.

## Ce qu'il lui faut

Une page, une app ou son code. Pour l'essai web : Node.js, Playwright et axe, installés dans un dossier temporaire avec votre accord s'ils sont absents.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/design-accessibility/SKILL.md)
