[Tous les skills](README.md) · [English](../en/quality-review.md)

# quality-review

**Finir un travail : aucun doublon, aucun vrai défaut, moins de code sans rien perdre, documentation à jour.**

## Pourquoi

Une IA écrit souvent une fonction qui existe déjà, et les tests passent quand même. Une relecture rapide ne le voit pas.

## Quand l'utiliser

- Vous terminez une fonction ou une session de travail.
- Vous voulez être sûr avant une fusion.

## Ce qu'il va faire

1. Écrit la différence exacte de votre travail.
2. Contrôle le code mort, le design, les tests et la CI, et ouvre seulement les skills utiles. Cherche les doublons : chaque nouvelle fonction doit prouver qu'elle est nécessaire. Trouve aussi les contrôles affaiblis : un test ignoré, une erreur masquée, une limite baissée.
3. Vérifie que le code suit les habitudes et le design du projet, et fait ce que vous avez demandé.
4. Simplifie, puis tente de retirer 40 % du code ajouté par le travail. Moins de code coûte moins de maintenance et moins de tokens.
5. Cherche les bugs et les fuites, aussi dans le code réduit.
6. Corrige ce qui est réel, puis relit seulement les corrections.
7. Met la documentation à jour.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « /quality-review » | Relit le travail de la session, en boucle. |
| « Relis tout avant la fusion » | La même chose pour la branche. |
| « /quality-review --rounds 1 » | Un seul tour, pour dépenser moins. |

## Ce que vous recevez

Un rapport : bugs, fuites, doublons retirés, taille du code avant et après, et ce qui n'a pas été vérifié.

## Limites

- Ne pousse jamais et ne touche jamais à une pull request.
- N'ajoute pas de protection contre un cas impossible.
- 40 % est un but, jamais une condition. Une coupe qui peut faire perdre un comportement, de la vitesse, de la mémoire ou de la sécurité est refusée ou annulée.
- Ne tente pas les 40 % sous 50 lignes de code ajoutées. Sur un code déjà court, il fait les coupes évidentes et ne lance aucun agent.

## Ce qu'il lui faut

git et Python 3.8. Il marche avec tout agent. Claude Code utilise ses skills natifs `simplify` et `code-review`. Codex et les
autres agents utilisent deux passes courtes, fournies avec le skill. Il utilise `quality-memory-leaks` et `project-docs` s'ils sont installés.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/quality-review/SKILL.md)
