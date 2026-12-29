[Tous les skills](README.md) · [English](../en/project-security.md)

# project-security

**Trouver ce qu'un attaquant peut vraiment faire dans votre projet, puis le fermer.**

## Pourquoi

Les défauts les plus graves n'ont pas l'air dangereux : une requête qui oublie de vérifier le propriétaire d'un objet. Un outil automatique les voit rarement. Une liste de 200 avertissements les cache.

## Quand l'utiliser

- Avant une mise en production, ou avant de recevoir les données de vrais utilisateurs.
- Après une fuite, ou quand une clé a été dans git.
- Quand personne n'a jamais regardé la sécurité du projet.

## Ce qu'il va faire

1. Demande ce qu'il faut protéger, et contre qui.
2. Liste les entrées depuis l'extérieur, les appels dangereux, les objets lus sans contrôle visible du propriétaire, et les secrets probables. Il ne montre jamais leur valeur.
3. Suit les chemins, d'abord les droits d'accès sur chaque objet.
4. Essaie de prouver que chaque défaut est faux. Seuls les vrais restent.
5. Corrige après votre accord, avec un test qui montre l'attaque refusée.

## Les niveaux

| Niveau | Sens |
|---|---|
| Critique | Un inconnu ou un simple utilisateur obtient aujourd'hui les données, les droits ou le code des autres. |
| Élevé | La même chose, avec une condition probable. |
| Moyen | Il aide une autre attaque, ou il demande un cas rare. |
| Faible | Une seconde protection manque. |

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Est-ce que mon API est sûre ? » | Les entrées lues, les défauts avec leur chemin, les plus graves d'abord. |
| « J'ai poussé une clé sur GitHub » | Remplacer la clé d'abord, puis nettoyer l'historique, puis un contrôle qui refuse la prochaine. |

## Ce que vous recevez

Chaque défaut avec son endroit, son chemin, sa correction et son test. Aussi ce qui est bien protégé, et ce qui n'a pas été lu.

## Ce que montre l'essai

Sur un petit serveur de dix fichiers, le skill n'apporte rien : avec et sans lui, deux modèles ont trouvé les neuf défauts plantés.

Sur un serveur de 3 400 fichiers avec quatre défauts plantés, une session chacun, grand modèle :

| | Sans | Avec |
|---|---|---|
| Défauts plantés trouvés | 1 sur 4 | 3 sur 4 |
| Coût | 2,07 $ | 1,48 $ |
| Durée | 163 secondes | 285 secondes |

Les deux sessions ont manqué une requête qui oublie le propriétaire d'un objet. Nous avons amélioré le script après un premier essai sur les mêmes défauts : ce résultat est donc optimiste.

## Limites

- Il n'attaque jamais un vrai service, et n'affiche jamais un secret.
- Il ne promet pas qu'un projet est sûr. Il dit ce qui a été vérifié.
- Pour les changements d'une branche, utilisez la revue de sécurité de votre agent : elle est plus courte.

## Ce qu'il lui faut

Python 3.8 et git. Si vous les avez, il utilise aussi `gitleaks`, `osv-scanner` et `semgrep`. Il n'installe rien sans votre accord.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/project-security/SKILL.md)
