[Tous les skills](README.md) · [English](../en/writing-rules.md)

# Règles d'écriture

Chaque skill écrit ici suit les principes d'**[ASD-STE100](https://www.asd-ste100.org)**, l'anglais technique simplifié. C'est la norme
d'écriture de l'industrie aéronautique. Un texte court et exact coûte moins de jetons, et un agent ne peut pas le lire de deux façons.
`graphify` vient d'un autre projet et garde les mots de ses auteurs.

## Le texte

- Une phrase donne une idée : 20 mots au plus pour une consigne, 25 pour une explication.
- Une consigne commence par son verbe. Utilisez la voix active.
- Un mot a un seul sens. Utilisez le même mot pour la même chose.
- Pas plus de 3 noms à la suite. Expliquez chaque sigle.
- Un paragraphe a 6 phrases au plus. Mettez les étapes dans une liste ou un tableau.
- Donnez le résultat d'abord. Retirez ce dont le lecteur n'a pas besoin.

## Le skill

- **Pour tous les projets.** Aucun réglage, chemin ou exemple tiré d'un seul projet.
- **Pour toutes les machines.** macOS, Linux et Windows.
- **Sans mémoire.** Un skill ne garde aucune note entre deux utilisations.
- **Pour tous les agents.** Utilisez la fonction native si l'agent l'a, et fournissez un remplacement court s'il ne l'a pas. Jamais `claude`
  dans un nom : le format le refuse. Les noms sont en anglais.
- **Aucun plafond pour le modèle.** Les modèles progressent. Un skill fixe le résultat, les limites et la preuve. Sa méthode est un choix par défaut qu'un meilleur modèle peut remplacer.
- **Un nom clair.** `<métier>-<sujet>` : `project-`, `dev-`, `design-`, `quality-`, `publish-`, `graphics-` ou `agent-`. Seuls `cleanup` et `graphify` n'ont pas de préfixe. Dans `dev-`, un verbe dit l'action.
- **Des faits datés.** Un fichier avec des règles qui changent (stores, lois, tailles) contient `Last check: AAAA-MM-JJ` et ses pages officielles. `agent-skills-update --rules` les relit.
- **Peu coûteux.** Un script fait ce qui n'a pas besoin d'un modèle. La description coûte des jetons à chaque session, `SKILL.md` à chaque usage, une référence quand elle est lue. La sortie d'un script coûte aussi : un résumé d'abord, le détail sur demande.
- **Utile.** Testez avec et sans le skill, sur un projet qui contient des défauts connus. S'il n'apporte rien, ne le gardez pas.

## Ajouter un skill

1. Créez `skills/<name>/SKILL.md`, avec `name` et `description` dans son en-tête.
2. Écrivez sa page dans chaque langue : `docs/<langue>/<name>.md`. Ajoutez sa ligne dans l'index de chaque langue, et dans chaque `README`.
3. Si vous copiez un fichier, ajoutez un `NOTICE` : son adresse, `(commit <numéro>, <date>)` et sa licence.
4. Créez l'étiquette `skill: <name>` sur GitHub.
5. Lancez les tests. Ils contrôlent aussi les tailles, la longueur des phrases, les liens et les pages :

```sh
python3 -m unittest discover tests
node --test tests/graphics.test.mjs
```

## Ajouter une langue

Copiez `docs/en` vers `docs/<code>` et traduisez. Ajoutez un lien dans le `README`. Les tests demandent ensuite chaque page dans cette langue.
