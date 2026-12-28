# Calculette BA

Calculettes pédagogiques de calcul des sections en béton armé selon l'Eurocode 2 (EN 1992-1-1).
Une seule source pour deux usages : le site [calculette.mhenni.tn](https://calculette.mhenni.tn) et l'application Android hors ligne.

| Outil | Dossier | État |
|---|---|---|
| Accueil | `web/index.html` | Prêt |
| Poutre (flexion simple, effort tranchant, ELS) | `web/poutre/` | Prêt |
| Poutre continue | `web/poutre-continue/` | Disponible |
| Poteau en compression centrée | `web/poteau/` | Prêt |
| Semelle isolée ou filante | `web/semelle/` | Disponible |

## Récupérer l'APK

1. Onglet **Actions** du dépôt → dernier run **APK Android** au vert.
2. En bas de la page, section **Artifacts** → `calculette-ba-…` (fichier zip contenant l'APK).
3. Sur le téléphone : ouvrir l'APK, autoriser l'installation depuis cette source.

Pour une version « officielle » : créer un tag `v2.1.0` → l'APK est attaché à une **Release** (lien direct, pratique pour les étudiants).

### Mettre l'APK en téléchargement sur le site

Le bouton de l'accueil pointe vers `appli/calculette-ba.apk`. Ce fichier n'est pas dans le dépôt : le déposer sur cPanel dans un dossier `appli/`, à côté de `index.html`.
Le bloc du bouton (`<!-- site-seul -->`) est retiré de l'application par `build-www.mjs`.

## Organisation

```
web/                    Source des calculettes (= dossier cPanel calculette.mhenni.tn)
scripts/build-www.mjs   web/ → www/ : version hors ligne pour l'appli
android/                Projet Android natif (Capacitor)
resources/icon.png      Icône source de l'appli
.github/workflows/      Compilation automatique de l'APK
docs/ARCHITECTURE.md    Choix techniques et feuille de route
```

**Règle d'or : on ne modifie que `web/`.** `www/` est régénéré à chaque compilation.

## Travailler depuis le PC

```bash
git clone https://github.com/Dy0lF77/BA.git
cd BA
npm install
npm run serve          # aperçu de la version appli sur http://localhost:8080
```

Modifier une page dans `web/`, puis :

```bash
git add web/
git commit -m "poutre : correction de l'enrobage minimal"
git push               # GitHub recompile l'APK automatiquement
```

Compiler l'APK sur le PC (optionnel, demande Android Studio ou le SDK Android + Java 21) :
`npm run android:debug` → `android/app/build/outputs/apk/debug/`.

## Signature

L'APK est signé avec la clé de la première version de l'appli (`tn.mhenni.calculette`), pour que chaque nouvelle version s'installe par-dessus l'ancienne.
La clé n'est **jamais** dans le dépôt. Elle est stockée dans les secrets GitHub (Settings → Secrets and variables → Actions) :

| Secret | Contenu |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | Le fichier `.p12` encodé en base64 (`base64 -w0 cle.p12`) |
| `ANDROID_KEYSTORE_PASSWORD` | Mot de passe du fichier |
| `ANDROID_KEY_ALIAS` | Alias de la clé |
| `ANDROID_KEY_PASSWORD` | Mot de passe de la clé |

Empreinte SHA-256 attendue (vérifiée par le workflow) :
`39:A8:D6:6E:A2:DC:49:16:80:73:22:38:3C:6F:61:D0:32:55:BD:09:F3:1A:6B:0B:F2:99:22:C8:B7:8F:B3:FE`

## Licence

© 2026 Habib M'henni. Logiciel libre sous licence GNU GPL, version 3 ou ultérieure (texte complet : [LICENSE](LICENSE)). La licence couvre la calculette, pas le livre ni les vidéos du cours.

Polices embarquées : Barlow Condensed, Lato, JetBrains Mono (SIL OFL). Moteur 3D : three.js (MIT).
