[Tous les skills](README.md) · [English](../en/quality-design-system.md)

# quality-design-system

**Les pages assemblent des composants. Elles ne les dessinent pas.**

## Pourquoi

Une IA aime dessiner un nouveau bouton dans chaque page. C'est rapide, l'image est bonne, et après un mois aucune page ne ressemble à une autre.

## Quand l'utiliser

- Vous créez ou changez un écran.
- Les pages ne se ressemblent pas.
- Le code a trop de style sur mesure.

## Ce qu'il va faire

1. Liste les composants partagés, les jetons de design, et ce qui est écrit à la main.
2. Choisit pour chaque élément : utiliser, étendre, assembler, ou créer un composant partagé.
3. Construit d'abord le composant, puis la page.
4. Remplace le sur mesure, un motif à la fois, à tous ses endroits.
5. Propose un linter (contrôle automatique) qui refuse le sur mesure et nomme le composant à utiliser.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Ajoute une page de réglages » | Une page faite avec les composants partagés. |
| « Nos pages ne se ressemblent pas » | Les différences, la plus répétée d'abord, puis la correction. |
| « Empêche l'IA de faire des boutons sur mesure » | Un linter qui donne une erreur avec le bon composant. |

## Ce que vous recevez

Les composants utilisés, étendus et créés, et le sur mesure retiré.

## Limites

- Ne change pas l'apparence de votre produit, sauf si vous le demandez.
- Un linter ne voit pas tout : deux noms peuvent cacher le même besoin. Le skill les compare.

## Ce qu'il lui faut

git et Python 3.8. React, Vue, Svelte, HTML, SwiftUI, Compose et Flutter. Le linter n'est installé qu'avec votre accord.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/quality-design-system/SKILL.md)
