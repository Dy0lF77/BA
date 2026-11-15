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
| Liens externes | pivots, cours, mhenni.tn | Capacitor les ouvre dans le navigateur du téléphone. |
| Bouton retour | Plugin `@capacitor/app` | Retour arrière dans l'historique au lieu de fermer l'appli. |
| Signature | Clé de la v1 (apktool), en secrets GitHub | Mise à jour par-dessus l'ancienne appli. |
| versionCode | Numéro du run GitHub + 1 | Toujours croissant, sans y penser. |
| Android minimum | 7.0 (API 24) | Imposé par Capacitor 8. La v1 allait jusqu'à Android 5. |

## Feuille de route

1. **Prototype** (fait) : 3 outils hors ligne, APK compilé par GitHub.
2. **Confort mobile** : barre d'état aux couleurs de l'appli, partage de la note de calcul en PDF (plugin Share), mémorisation des dernières saisies.
3. **Nouveaux outils** : armatures transversales, poutre continue, descente de charges, intégration des pivots.
4. **Calculs partagés** : extraire les formules EC2 dans un module JS commun (`web/lib/ec2.js`) testé automatiquement contre les exercices du cours.
5. **Diffusion** : Release GitHub par version, puis éventuellement F-Droid ou Play Store.
6. **Site** : déploiement automatique de `web/` vers cPanel (FTP) depuis GitHub Actions.
