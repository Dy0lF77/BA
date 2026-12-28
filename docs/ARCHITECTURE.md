# Architecture

## Principe

Les calculettes sont des pages HTML autonomes (HTML + CSS + JS dans un seul fichier, 3D avec three.js).
On garde ce format : il marche sur le site, dans l'appli, et un étudiant peut lire le code.

```
            web/  (source unique)
             │
     ┌───────┴────────┐
     │                │
  cPanel          scripts/build-www.mjs
calculette.mhenni.tn    │
                     www/  (hors ligne)
                        │
                 npx cap sync android
                        │
                 android/ → Gradle → APK signé
                        │
                 GitHub Actions (à chaque push)
```

## Choix techniques

| Sujet | Choix | Pourquoi |
|---|---|---|
| Emballage mobile | Capacitor 8 | Reprend les pages telles quelles. Ouvre la voie à iOS et aux plugins natifs. |
| Hors ligne | Polices (Fontsource) et three.js copiés dans `www/vendor/` | Le site charge Google Fonts et jsdelivr. L'appli ne doit rien télécharger. |
| Liens | `https://calculette.mhenni.tn/` réécrit en `index.html` local | Le bouton « ← Toutes les calculettes » reste dans l'appli. |
| Liens externes | cours, mhenni.tn | Capacitor les ouvre dans le navigateur du téléphone. |
| Bouton retour | Plugin `@capacitor/app` | Retour arrière dans l'historique au lieu de fermer l'appli. |
| Signature | Clé de la v1 (apktool), en secrets GitHub | Mise à jour par-dessus l'ancienne appli. |
| versionCode | Numéro du run GitHub + 1 | Toujours croissant, sans y penser. |
| Android minimum | 7.0 (API 24) | Imposé par Capacitor 8. La v1 allait jusqu'à Android 5. |

## Interface et performances (16 novembre 2026)

Constat sur le prototype : chaque frappe relançait le calcul et reconstruisait toute la vue 3D (jusqu'à 40 Mo de géométrie pour la semelle). Sur téléphone, l'appli se bloquait.

| Sujet | Règle |
|---|---|
| Calcul | Uniquement au clic sur « Calculer ». La saisie ne déclenche rien. |
| États | `html[data-etat]` vaut `saisie`, `resultat` ou `perime` (données modifiées après un calcul, site seulement). |
| Interface allégée | Classe `lite` sur `<html>` : appli Capacitor ou écran de moins de 720 px. Deux écrans (données, puis résultats). |
| Résultats visibles | Verdict, aciers retenus, schémas 2D, avertissements. Le reste est dans des volets repliés : 3D, note de calcul, hypothèses. |
| Vue 3D | three.js chargé à l'ouverture du volet. En `lite`, barres en cylindres simples avec nervures en texture (voir plus bas). Scène libérée à la fermeture. |
| Splash | Poutre armée construite en 3D (canvas) en 3 s, repliée en section, puis posée 1,5 s, au lancement de l'appli (`#splash`, `web/index.html`). Une fois par lancement, un toucher l'abrège. Le lancement système Android est un fond bleu uni, pour un enchaînement sans flash. |
| Logo et jingle | Logo ISET centré en haut du splash (SVG en ligne). Jingle original `web/sound/jingle.m4a` (4,75 s, synthétisé par `scripts/jingles.py`) joué au lancement dans l'appli, coupé au toucher. |
| Pivots | `web/pivots/` : explorateur 3D en direct (curseur, glissement de la poignée). Rendu à la demande (pas de boucle continue), sans antialiasing en mode léger. Mêmes dépendances que poutre/poteau (three.js local). |
| Note de calcul sur mobile | Les trois colonnes tiennent dans la largeur : marges latérales réduites à 6 px, formule sur plusieurs lignes. Plus de défilement horizontal. |
| Nervures en mode léger | Barres HA : cylindre simple + texture de relief 128 × 64 px partagée (verrous inclinés, deux nervures longitudinales). Aucune géométrie supplémentaire. |
| Bouton retour | Depuis les résultats, il ramène à la saisie (entrée d'historique). |

## Feuille de route

1. **Prototype** (fait) : 3 outils hors ligne, APK compilé par GitHub.
1. **Interface mobile** (fait) : bouton Calculer, deux écrans, 3D à la demande.
2. **Confort mobile** : barre d'état aux couleurs de l'appli, partage de la note de calcul en PDF (plugin Share), mémorisation des dernières saisies.
3. **Nouveaux outils** : descente de charges. L'effort tranchant (cadres, répartition) est traité par l'outil Poutre, sans page à part. Les pivots sont intégrés (`web/pivots/`, hors ligne).
4. **Calculs partagés** : extraire les formules EC2 dans un module JS commun (`web/lib/ec2.js`) testé automatiquement contre les exercices du cours.
5. **Diffusion** : Release GitHub par version, puis éventuellement F-Droid ou Play Store.
6. **Site** : déploiement automatique de `web/` vers cPanel (FTP) depuis GitHub Actions.
