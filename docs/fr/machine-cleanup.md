[Tous les skills](README.md) · [English](../en/machine-cleanup.md)

# machine-cleanup

**Supprimer ce qui ne sert plus, sans perdre de travail.**

## Pourquoi

Les branches fusionnées, les copies oubliées et les fichiers de compilation remplissent le disque et cachent l'important.

## Quand l'utiliser

- Après une fusion.
- Le disque est plein.
- Les vieilles branches rendent le projet difficile à lire.

## Ce qu'il va faire

1. Examine et classe chaque élément : sûr, à demander ou gardé.
2. Supprime la classe sûre, après une seconde vérification de chaque élément.
3. Vous demande pour le reste, dans une liste courte, avec les tailles et un conseil.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Fais le ménage » | Nettoie le projet courant. |
| « /machine-cleanup --all » | Tous vos projets et la machine. |
| « Montre-moi ce qu'on peut supprimer » | Une liste seulement. Rien n'est supprimé. |

## Ce que vous recevez

La place récupérée, et ce qui attend votre réponse.

## Limites

- Ne supprime jamais un travail non enregistré.
- Ne supprime jamais une branche protégée ou qui a une pull request ouverte.

## Ce qu'il lui faut

Python 3.8 et git. Il supprime aussi sur le serveur les branches dont la fusion est prouvée.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/machine-cleanup/SKILL.md)
