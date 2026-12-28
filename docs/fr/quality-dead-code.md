[Tous les skills](README.md) · [English](../en/quality-dead-code.md)

# quality-dead-code

**Moins de code, le même comportement.**

## Pourquoi

Chaque projet garde des fonctions que personne n'appelle. Une IA ajoute des copies, car elle écrit avant de chercher. Chaque copie est un endroit de plus à corriger.

## Quand l'utiliser

- La même chose existe à plusieurs endroits.
- Vous ne savez pas si une fonction ou un fichier sert encore.
- Vous reprenez un projet qu'une IA a écrit vite.

## Ce qu'il va faire

1. Liste avec un script les noms sans usage, les copies et les jumeaux comme `save_v2`.
2. Cherche les fonctions qui font la même chose avec d'autres mots.
3. Prouve chaque cas : un outil ne voit pas un appel par nom à l'exécution.
4. Vous donne la liste, puis corrige par petits lots, avec les tests après chacun.
5. Recommence, car une suppression laisse souvent un autre code mort.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Supprime le code mort de ce projet » | La liste avec ses preuves, puis la suppression après votre accord. |
| « Est-ce qu'on a des doublons ? » | Les copies, et la version à garder. |
| « `exportCsv` sert encore ? » | Oui ou non, avec la preuve. |

## Ce que vous recevez

Les lignes et fichiers retirés, les fonctions fusionnées, et ce qui est gardé avec la raison.

## Limites

- N'utilise jamais la correction automatique d'un outil sur tout le projet : elle peut effacer un fichier chargé par son nom.
- Garde le code en cas de doute, et dit ce qui permettrait de décider.

## Ce qu'il lui faut

git et Python 3.8. Tous les langages. [`jscpd`](https://github.com/kucherenko/jscpd) trouve plus de copies : il n'est téléchargé qu'avec votre accord.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/quality-dead-code/SKILL.md)
