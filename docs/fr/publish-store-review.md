[Tous les skills](README.md) · [English](../en/publish-store-review.md)

# publish-store-review

**Trouver ce qu'Apple ou Google peut refuser, avant l'envoi.**

## Pourquoi

Un refus coûte des jours. La cause est souvent petite : une autorisation ajoutée par une bibliothèque, un lien mort, un compte de démonstration qui ne marche pas.

## Quand l'utiliser

- Avant chaque version sur l'App Store ou Google Play.
- Après un refus, pour trouver la cause et préparer la réponse.
- Pour contrôler un SDK que vos clients mettent dans leurs applications.

## Ce qu'il va faire

1. Lit le projet : autorisations, bibliothèque qui ajoute chacune, fonctions sensibles, textes des stores.
2. Relit les règles et les dates officielles.
3. Inspecte le fichier construit, si vous le donnez.
4. Essaie l'application comme un vérificateur.
5. Compare le code, la politique de confidentialité, les déclarations et la fiche du store.
6. Donne un verdict. Il corrige après votre accord, puis contrôle à nouveau.

## Exemples

| Vous dites | Ce qui se passe |
|---|---|
| « Mon application est-elle prête pour les stores ? » | Un verdict pour chaque store, avec les blocages d'abord. |
| « Apple a refusé l'application, voici le message » | La cause, la correction et une réponse à envoyer. |
| « Contrôle notre SDK mobile » | Ce qu'il ajoute aux applications de vos clients, et la page à leur donner. |

## Ce que vous recevez

Une liste de défauts. Chacun a sa règle, son endroit, sa preuve, sa correction et la façon de la vérifier. Puis les réponses pour les deux
consoles, les notes pour le vérificateur, et ce que personne n'a pu vérifier.

## Limites

- Il ne promet pas une acceptation.
- Il ne change rien et n'envoie rien sans votre accord.
- Sans le fichier construit, une partie des contrôles reste « non vérifiée ».

## Ce qu'il lui faut

Python 3.8 et bash. Pour un `.aab` : `bundletool` ou le SDK Android. Pour un fichier iOS : les outils en ligne de commande de Xcode.

[Installation](install.md) · [Instructions lues par l'agent](../../skills/publish-store-review/SKILL.md)
