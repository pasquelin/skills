[Tous les skills](README.md) · [English](../en/project-audit.md)

# project-audit

**Comprendre un projet vite, puis savoir ce qui ne va vraiment pas.**

## Pourquoi

Vous reprenez un projet, ou vous y revenez après des mois. Tout lire prend des jours. Une IA qui audite sans méthode donne cinquante remarques faibles, dont certaines sont fausses.

## Quand l'utiliser

- Vous découvrez un projet et vous voulez une image claire.
- Vous devez décider : acheter, continuer, réécrire, publier.
- Vous savez que quelque chose ne va pas, mais pas par où commencer.

## Ce qu'il va faire

1. Dresse la carte du projet avec un script : langages, points d'entrée, tests, fichiers qui changent le plus.
2. Lit les décisions déjà prises. Un choix expliqué n'est pas un défaut.
3. Taille rapide : s'arrête là, avec une page et 5 risques à vérifier.
4. Taille complète : cherche les défauts en plusieurs lectures indépendantes.
5. Essaie de réfuter chaque constat, et reproduit les plus graves dans une copie.
6. Écrit un seul rapport : conclusion, points forts, constats, plan, et ce qui n'a pas été examiné.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Explique-moi vite ce projet » | Une page : but, schéma, points forts, 5 risques à vérifier. |
| « Fais un audit complet avec un rapport » | Un fichier de rapport. Chaque constat a sa place dans le code, sa preuve et sa correction. |
| « Audite seulement la sécurité » | La carte, puis ce seul domaine. |

## Ce que vous recevez

Une page, ou un fichier de rapport dans votre langue.

## Limites

- Ne change rien dans le code.
- Ne donne ni note globale ni coût inventé.
- Ne recopie jamais un secret dans le rapport.

## Ce qu'il lui faut

Python 3.8. git est utile pour l'historique.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/project-audit/SKILL.md)
