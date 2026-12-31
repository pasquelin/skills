[Tous les skills](README.md) · [English](../en/resources.md)

# Ressources externes

**Des projets d'autres auteurs, qui aident un agent à créer vidéos, images, sons et 3D.**

Cette page donne seulement des liens. Rien n'est copié ni installé avec ces skills, et aucun essai n'a été fait ici.
Les commandes viennent de la page de chaque projet. Avant d'installer un projet, lisez son code et sa licence. Dernière vérification : 2026-12-31.

## Sommaire

| Projet | Catégorie | Ce que ça fait | Type |
|---|---|---|---|
| [lemo-opuscar](#lemo-opuscar) | Vidéo et animation | Courts films dans 99 styles | Skill |
| [video-shotcraft](#video-shotcraft) | Vidéo et animation | Vidéos de promotion d'un produit | Skill |
| [manim](#manim) | Vidéo et animation | Animations qui expliquent les mathématiques | Bibliothèque Python |
| [pixelfx](#pixelfx) | Effets visuels | 244 effets en pixel art | Bibliothèque JavaScript et skill |
| [librosa](#librosa) | Son et musique | Analyse du son et de la musique | Bibliothèque Python |
| [mcp-for-blender](#mcp-for-blender) | 3D | Pilotage de Blender avec une IA | Serveur MCP |
| [react-three-rapier](#react-three-rapier) | 3D | Physique des scènes 3D sur le web | Bibliothèque React |

## Vidéo et animation

### [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)

Crée un court film complet à partir d'une phrase. Vous choisissez un style parmi 99, par exemple aquarelle ou néon, et vous donnez votre histoire. L'agent dessine chaque image avec du code, puis ajoute la musique et, si vous voulez, une voix. Il n'utilise aucun modèle vidéo.

- **Type** : Skill.
- **Utile pour** : une histoire, une explication, un lancement ou un clip avec un style fort.
- **Il faut** : Claude Code, Node 20, ffmpeg 7 et Python 3.11, ou des versions plus récentes. Les auteurs conseillent seulement les modèles Claude.
- **Licence** : plusieurs. Ses guides et ses textes de style interdisent un usage commercial : lisez le fichier `LICENSE`.

**Comment s'en servir.** Installez le skill, puis demandez un film. Un film prend 30 à 60 minutes et beaucoup de tokens.

```sh
claude plugin marketplace add lemomo-ai/lemo-opuscar
claude plugin install lemo-opuscar@lemolab
```

Demandez ensuite, par exemple :

> Fais un film de 45 secondes dans le style aquarelle sur la ferme de café de ma famille.

### [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft)

Crée une vidéo de promotion pour votre produit. L'agent capture vos vraies pages, choisit des plans dans une bibliothèque, et les anime avec Remotion. Il cale le film sur la musique et ajoute les effets sonores. Vous recevez un MP4 que vous pouvez encore modifier. [Voir les plans](https://vincentwei1021.github.io/video-shotcraft/).

- **Type** : Skill.
- **Utile pour** : la présentation d'une application ou d'un site.
- **Il faut** : Claude Code ou Codex, Node et ffmpeg.
- **Licence** : Apache-2.0 pour le code. Remotion a sa propre licence, qu'une entreprise doit parfois payer. Certains sons exigent un crédit.

**Comment s'en servir.** Installez le skill, ouvrez votre projet, puis demandez la vidéo.

```sh
npx skills add Vincentwei1021/video-shotcraft
```

Demandez ensuite, par exemple :

> Utilise video-shotcraft pour faire une vidéo de promotion de mon produit.

### [manim](https://github.com/3b1b/manim)

Crée des animations précises à partir de code Python : formules, courbes, formes qui changent. C'est l'outil de la chaîne vidéo 3Blue1Brown. Une autre version, [Manim Community](https://github.com/ManimCommunity/manim), vise plus de stabilité. Les deux ne s'installent pas de la même façon.

- **Type** : Bibliothèque Python.
- **Utile pour** : une vidéo qui explique des mathématiques, un algorithme ou un schéma.
- **Il faut** : Python, FFmpeg et OpenGL. LaTeX pour certaines formules.
- **Licence** : MIT.

**Comment s'en servir.** Installez le paquet et regardez un exemple. Demandez ensuite une scène à votre agent.

```sh
pip install manimgl
manimgl
```

Demandez ensuite, par exemple :

> Écris une scène ManimGL qui montre pourquoi l'aire d'un cercle vaut πr². Génère la vidéo et vérifie les images.

## Effets visuels

### [pixelfx](https://github.com/patch-gg/pixelfx)

Donne 244 effets animés en pixel art : feu, explosions, magie, météo, interface. Vous pouvez changer les couleurs, les utiliser dans un jeu web, ou les exporter en images pour un autre moteur. Le skill aide l'agent à en dessiner de nouveaux.

- **Type** : Bibliothèque JavaScript et skill.
- **Utile pour** : un jeu en 2D ou une page au style rétro.
- **Il faut** : un navigateur, et Node pour l'installer. Claude Code pour le skill.
- **Licence** : MIT.

**Comment s'en servir.** Pour votre code, installez la bibliothèque. Pour le skill, tapez les deux lignes `/plugin` dans Claude Code.

```sh
npm i github:patch-gg/pixelfx
```

```text
/plugin marketplace add patch-gg/pixelfx
/plugin install pixelfx@pixelfx
```

Demandez ensuite, par exemple :

> Exporte les catégories feu et explosions en planches d'images pour Godot.

## Son et musique

### [librosa](https://github.com/librosa/librosa)

Lit un fichier son et mesure ce qu'il contient : tempo, battements, notes, fréquences. Elle analyse la musique. Elle n'en compose pas.

- **Type** : Bibliothèque Python.
- **Utile pour** : des images qui suivent le rythme, le tri de sons, ou le dessin d'un spectre.
- **Il faut** : Python.
- **Licence** : ISC.

**Comment s'en servir.** Installez la bibliothèque, puis donnez un fichier son à votre agent.

```sh
pip install librosa
```

Demandez ensuite, par exemple :

> Avec librosa, trouve le tempo et le moment de chaque battement de musique.mp3. Écris-les dans un fichier JSON.

## 3D

### [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)

Relie une IA à Blender, le logiciel de 3D. Vous décrivez un objet ou une scène, et l'agent les construit et les modifie dans Blender. Son ancien nom est `blender-mcp`. Ce n'est pas un produit officiel de Blender.

- **Type** : Serveur MCP.
- **Utile pour** : un modèle 3D ou une scène, sans bien connaître Blender.
- **Il faut** : Blender, `uv`, et un agent qui accepte les serveurs MCP, par exemple Claude Code, Codex ou Cursor.
- **Licence** : GPL-3.0.

**Comment s'en servir.** Installez `uv`, puis lancez la commande. Elle relie votre agent et ajoute l'extension Blender. Fermez et rouvrez votre agent, ouvrez Blender, puis demandez.

```sh
uvx mcp-for-blender setup
```

Demandez ensuite, par exemple :

> Dans Blender, fais une table basse en bois avec une lampe dessus, et une lumière douce de soirée.

### [react-three-rapier](https://github.com/pmndrs/react-three-rapier)

Ajoute la physique à une scène 3D dans une page web : gravité, chutes, chocs, forces. Elle relie le moteur physique Rapier à React Three Fiber.

- **Type** : Bibliothèque React.
- **Utile pour** : un jeu 3D ou une page web où des objets tombent et se heurtent.
- **Il faut** : React et React Three Fiber.
- **Licence** : MIT.

**Comment s'en servir.** Installez la bibliothèque dans votre projet React. Mettez la scène dans `<Physics>`, et chaque objet qui bouge dans `<RigidBody>`.

```sh
npm install @react-three/rapier
```

Demandez ensuite, par exemple :

> Avec react-three-rapier, fais tomber dix boîtes sur un sol. Un clic pousse la boîte.

## Les types

- **Skill** : des instructions que l'agent lit pour bien faire un travail.
- **Serveur MCP** : un programme qui donne de nouvelles actions à l'agent.
- **Bibliothèque** : du code que votre projet utilise. L'agent peut écrire avec, mais elle ne lui apprend rien.

## Ajouter un projet

Ajoutez-le dans sa catégorie et dans le sommaire, dans chaque langue. Dites ce qu'il fait, comment s'en servir, ce qu'il lui faut et sa licence.
