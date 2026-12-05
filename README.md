# Bibliothèque de fonds d'écran — 931 Wallpapers 2560×1600

<!-- bloc-github:debut -->
> 📦 **Dépôt GitHub de la collection « 931_Wallpapers_2560x1600 »** — fichiers texte uniquement ; les médias restent sur le site.

- 🌐 **Site en ligne** : <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/931_Wallpapers_2560x1600/index.html>
- 💾 **En local** : copiez le dossier complet (avec les médias) et double-cliquez sur `index.html`.

## 📁 Contenu du dossier

| Dossier | Contenu (premier niveau) |
|---|---|
| racine | HTML : 2 · code : 1 · sous-dossiers (non versionnés) : 3 |
| `assets/` | code : 2 |
| `images/` | HTML : 1 · sous-dossiers (non versionnés) : 10 |
| `musique/` | HTML : 1 · audio : 7 |

## 🚫 Ce que ce dépôt GitHub contient (et ne contient pas)

- Seuls les **fichiers texte** (HTML, CSS, JS, JSON, Markdown, TXT, scripts) de la racine et des sous-dossiers directs sont versionnés, 10 Mo maximum par fichier.
- **Ne sont pas versionnés** : images, audio, vidéos, polices, curseurs, PDF et ebooks, archives, exécutables, ainsi que tous les sous-dossiers de 2e niveau et plus.
- Un clone du dépôt ne contient donc pas les médias : la consultation complète se fait en ligne ou avec une copie locale du dossier.
<!-- bloc-github:fin -->


Site statique hors-ligne généré automatiquement. Aucun framework, HTML/CSS/JS pur.

## Structure

```
/index.html              Accueil racine
/lecteur.html            Lecteur musique (fenêtre indépendante)
/assets/site.css         Charte visuelle locale
/assets/site.js          Thème, polices, lightbox, lecteur
/images/index.html       Index des sous-dossiers d'images
/images/01/index.html    Galerie page 1
/images/01/page-2.html   Galerie page 2 (pagination > 50 médias)
/images/...
/musique/index.html      Liste audio + lecteur
/README.md
```

## Ouvrir localement

Double-cliquer sur `index.html` à la racine. Aucune installation requise.
Compatible Chrome, Firefox, Edge récents. Fonctionne via `file://`.

## Fonctionnalités

- **Barre d'outils centrée** (toutes pages) : Musique · Police · Accueil · Mode clair/sombre
- **Mode clair/sombre** persisté via `localStorage`
- **5 polices** cyclables (calligraphique par défaut + 4 autres), persisté
- **Lightbox** plein écran avec navigation flèches + touche `Échap`
- **Lecteur musique** indépendant via `window.open` → persistance audio entre navigations
- **Pagination** automatique au-delà de ~50 médias par dossier
- **Grille adaptative** (CSS Grid auto-fill) avec mises en page variées
- **Méta-données** : nom, taille, dimensions (images/vidéos), durée (audio/vidéo)

## Ressources externes

Le site charge en supplément quelques feuilles de style et scripts depuis `filedn.eu`.
Toutes échouent silencieusement (`onerror="this.remove()"`) si Internet est inaccessible.
Le site reste pleinement opérationnel sans connexion.

## Curseurs

Si présents, les fichiers `.cur` / `.ani` ont leur propre page avec instructions
d'installation Windows complètes (Paramètres → Périphériques → Souris → Pointeurs).

## Régénération

```powershell
py generate.py
```

Le script `generate.py` scanne tous les sous-dossiers et reconstruit les pages.

## Charte visuelle

Brun bois, vert foncé, or, crème. Motifs subtils de fibre de bois et lueur dorée.
Chaque page possède une mise en page distincte (grille, mosaïque, bande, cartes).
