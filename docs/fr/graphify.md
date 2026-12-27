[Tous les skills](README.md) · [English](../en/graphify.md)

# graphify

**Transformer un projet en carte que l'on peut interroger.**

## Pourquoi

Dans un grand projet, une IA ouvre beaucoup de fichiers pour trouver le lien entre deux parties. Une carte donne la réponse avec moins de lecture.

## Quand l'utiliser

- Vous demandez comment les parties d'un projet sont reliées.
- Le projet mélange code, documents, images et vidéos.
- Vous aurez beaucoup de questions sur le même projet.

## Ce qu'il va faire

1. Lit les fichiers et trouve les éléments et leurs relations.
2. Les regroupe en communautés, et marque ce qui est certain ou supposé.
3. Écrit une page interactive, un fichier de données et un rapport dans `graphify-out/`.
4. Répond aux questions suivantes avec la carte, sans la refaire.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « /graphify . » | Construit la carte du dossier courant. |
| « Comment le paiement arrive-t-il à la facture ? » | Suit le chemin dans la carte existante et cite les fichiers. |
| « /graphify . --update » | Relit seulement ce qui a changé. |

## Ce que vous recevez

Le dossier `graphify-out/`, avec une page à ouvrir dans le navigateur.

## Limites

- N'invente pas de relation : un doute est marqué comme tel.

## Ce qu'il lui faut

Le paquet Python `graphifyy`. Il s'installe à la première utilisation. Ce skill vient de [Graphify-Labs](https://github.com/Graphify-Labs/graphify).

[Installation](install.md) · [Instructions lues par l'agent](../../skills/graphify/SKILL.md)
