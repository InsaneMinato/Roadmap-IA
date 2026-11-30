# Version PWA — AI Engineer Roadmap

## Hébergement requis

Le service worker et l’installation nécessitent **HTTPS** (ou `localhost` en développement). Le site est statique : publiez ensemble les fichiers HTML et les fichiers PWA à la racine du même dossier. GitHub Pages fonctionne avec ce chemin relatif ; Netlify peut publier directement le dossier. Ne déplacez pas les pages hors du périmètre du service worker.

## Installer sur iPhone / iPad

1. Ouvrez `ai-engineer-roadmap.html` dans **Safari** via l’URL HTTPS du site.
2. Touchez **Partager**, puis **Sur l’écran d’accueil**.
3. Confirmez avec **Ajouter**. L’application s’ouvrira ensuite sans barre Safari.

## Tester le mode hors ligne

Servez les fichiers en local avec `python3 -m http.server 8000`, puis ouvrez `http://localhost:8000/ai-engineer-roadmap.html`. Visitez les pages pour laisser l’installation initiale du cache se terminer, puis activez le mode avion et rechargez une page ; les pages précachées et les pages déjà consultées doivent rester disponibles. En ligne, testez l’hébergement HTTPS sur iOS Safari et dans Chrome/Android.

La feuille de style de la page principale charge les polices IBM Plex depuis Google Fonts. Le service worker les conserve dans un cache d’exécution après une première consultation réussie ; sans cache de police, une police système de remplacement s’affiche hors ligne. Aucun script tiers externe n’a été détecté.

## Mettre à jour le cache

Après modification des ressources précachées, changez la valeur `CACHE_VERSION` dans `sw.js` (par exemple `ai-engineer-roadmap-v2`) et redéployez tout le dossier. À l’activation, les anciens caches `ai-engineer-roadmap-*` sont supprimés.
