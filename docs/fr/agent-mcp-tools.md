[Tous les skills](README.md) · [English](../en/agent-mcp-tools.md)

# agent-mcp-tools

**Donner les bons outils à une IA, même si votre produit a mille actions.**

## Pourquoi

Chaque outil exposé coûte des jetons, et trop d'outils font mal choisir l'IA. MCP et UTCP sont deux façons de donner des outils à une IA.

## Quand l'utiliser

- Votre projet a ou veut un serveur MCP ou un manuel UTCP.
- L'agent choisit le mauvais outil, ou l'appelle mal.
- La liste des outils remplit le contexte.

## Ce qu'il va faire

1. Mesure le catalogue : jetons, outils qui se ressemblent, descriptions absentes, règles non respectées.
2. Trouve où les actions sont définies, et combien de copies existent.
3. Retire les copies et les outils vagues, puis décide ce que l'IA voit tout de suite et ce qu'elle cherche.
4. Construit à partir d'un seul registre, avec un adaptateur léger par protocole.
5. Teste avec de vraies demandes : bon outil, droit refusé, écriture répétée.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Nos agents se trompent d'outil » | Noms et descriptions corrigés, puis choix mesuré à nouveau. |
| « Audite mon serveur MCP » | Jetons du catalogue, erreurs, et quoi corriger d'abord. |
| « Je dois utiliser MCP ou UTCP ? » | Un choix selon vos clients et vos besoins, pas selon la mode. |

## Ce que vous recevez

Avant et après : nombre d'outils, jetons, bons choix, tâches réussies.

## Limites

- N'appelle aucun vrai outil qui écrit, paie ou supprime.
- Ne casse aucun ancien nom sans accord : il peut sortir de la liste et répondre encore.

## Ce qu'il lui faut

Python 3.8.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/agent-mcp-tools/SKILL.md)
