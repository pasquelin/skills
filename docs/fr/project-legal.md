[Tous les skills](README.md) · [English](../en/project-legal.md)

# project-legal

**Trouver quelles lois sur les données et l'IA s'appliquent, et où le code ne les respecte pas.**

## Pourquoi

Une politique de confidentialité dit « supprimé après 12 mois ». Souvent, aucune tâche du code ne supprime. Personne ne compare les deux.

## Quand l'utiliser

- Avant la sortie d'une fonction qui collecte des données, ou qui emploie une IA.
- Vous ouvrez votre produit à un nouveau pays.
- Vous devez écrire ou vérifier une politique, un registre des traitements ou un bandeau de cookies.
- Une personne demande ses données, ou leur effacement.
- Des données ont fui, et vous devez savoir quoi faire maintenant.

## Ce qu'il va faire

1. Il trouve les lois qui s'appliquent, selon vos utilisateurs, leurs pays et vos fonctions.
2. Il liste avec un script les champs personnels, les traceurs, les fournisseurs, les journaux, les purges et les documents.
3. Il suit chaque groupe de données, du formulaire à la dernière copie.
4. Il compare le code, la politique, le registre, la fiche du magasin et le texte du produit.
5. Il lit seulement les règles de ces lois : l'article, sa source officielle, sa date.
6. Il dit ce qui est prouvé, ce qui est un risque, et ce que seule une personne peut dire.
7. Il corrige après votre accord, avec un test.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Mon application respecte-t-elle le RGPD ? » | Un audit avec des preuves, dans l'ordre des effets sur les personnes. |
| « Vérifie mon bandeau cookies » | Ce qui part avant le choix, après un refus et après un retrait. |
| « On ouvre en Californie » | Ce que le code doit faire en plus du RGPD. |
| « Le règlement sur l'IA concerne-t-il notre tri de CV ? » | La classe, les obligations et leurs vraies dates. |
| « Écris le registre des traitements » | Une ligne par finalité, avec la preuve et les questions ouvertes. |
| « La suppression de compte efface-t-elle vraiment tout ? » | La liste des tables, fichiers et fournisseurs qui gardent une copie. |

## Lois couvertes

| Région | Lois |
|---|---|
| Union européenne | RGPD, ePrivacy (cookies, e-mails), règlement sur l'IA |
| États-Unis | CCPA et autres lois d'États, HIPAA, COPPA, CAN-SPAM, TCPA |
| Europe hors Union | Royaume-Uni, Suisse |
| Amériques | Canada, Québec, Brésil |
| Asie et Pacifique | Points principaux seulement |

## Ce que vous obtenez

Des constats avec `fichier:ligne`, l'article, son statut (loi, recommandation ou pratique) et la correction. Puis la liste de ce qui n'est pas vérifié.

## Limites

- Il ne dit jamais « conforme » et ne donne aucun score. Il ne remplace ni un avocat ni un DPO (délégué à la protection des données).
- Il n'invente jamais une base légale ou une durée.
- Il ne couvre pas les lois d'accessibilité : voir [design-accessibility](design-accessibility.md).
- Il n'ouvre jamais de vraies fiches, de copies de base ou de clés.
- Les règles datent du 27 décembre 2026, chacune avec sa source. Pour l'Union, les détails nationaux sont ceux de la France (CNIL).

## Ce qu'il lui faut

Python 3.8.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/project-legal/SKILL.md)
