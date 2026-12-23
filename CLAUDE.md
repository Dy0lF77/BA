# Consignes pour Claude

Projet : calculettes de béton armé (Eurocode 2) pour les étudiants de Habib Mhenni. Site web + appli Android (Capacitor).

- Langue : français, tutoiement. Pas de tiret cadratin.
- Ne modifier que `web/` pour le contenu. `www/` est généré par `npm run build`, ne jamais l'éditer ni le committer.
- Chaque page de `web/` reste autonome (un seul fichier HTML) et doit continuer à marcher en ligne sur calculette.mhenni.tn.
- Toute nouvelle dépendance en ligne (CDN, police) doit être ajoutée dans `scripts/build-www.mjs` pour être embarquée hors ligne. Le script échoue s'il reste un lien jsdelivr ou Google Fonts.
- Un nouvel outil `web/<outil>/index.html` : ajouter son nom à la regex des liens de dossier dans `build-www.mjs`.
- Ne jamais committer de clé (`*.p12`, `*.jks`) ni de mot de passe. La signature passe par les secrets GitHub.
- Formules et valeurs EC2 : ne jamais inventer un coefficient. En cas de doute, demander ou citer l'article de la norme.
- Vérifier une modification de calcul sur les exercices du cours avant de la pousser.
- Avant de pousser : `npm run build` doit passer.
- Aucun calcul ni dessin pendant la saisie : tout part du bouton « Calculer » (`calculer()` → `render()`). Ne jamais rebrancher `render` sur les événements `input` ou `change`.
- Interface allégée : la classe `lite` est posée sur `<html>` dans l'appli et sous 720 px de large (deux écrans saisie / résultats, volets `.fold` repliés). Toute nouvelle section de détail prend les classes `after fold`.
- Note de calcul en mode `lite` : les trois colonnes doivent tenir dans la largeur de l'écran (pas de défilement horizontal). Marges latérales de 6 px, formule sur plusieurs lignes (`html.lite #note …`).
- Vue 3D : three.js est chargé à la demande (`start3d()`), la scène est libérée quand la vue est masquée, et en mode `lite` les barres HA sont des cylindres simples dont les nervures viennent d'une texture de relief partagée (`ribTexture()`, `ribMat()`), pas de géométrie. Ne pas remettre d'`import` statique de three.js. En vue détaillée, les barres HA ont des verrous en relief (`haParts()` partagé par diamètre, verrous instanciés dans `ribbed()`, `haPathRibs()` le long des cadres HA) ; les cadres RL restent lisses.
- Splash : `#splash` dans `web/index.html`, affiché seulement sous Capacitor, une fois par lancement (`sessionStorage`). 3 s d'animation, 1,5 s figé, fondu de 0,3 s (délais CSS `.sp-*`, fondu `sp-out` à 4,5 s, retrait JS à 5,2 s). Un toucher l'abrège. Fond natif bleu `#1F4FA0` (`styles.xml`, `splash.png`, `capacitor.config.json`). Logo ISET (SVG en ligne, texte vectorisé) centré en haut. Jingle `web/sound/jingle.m4a` (3,9 s, calé sur les `.sp-*`) joué au début du splash, coupé par `end()`.
- Pivots : `web/pivots/index.html` est une page d'exploration en direct (curseur, glissement), pas une calculette : le rendu 3D reste réactif mais se fait à la demande (`poke()`), jamais en boucle continue. Les liens absolus `https://calculette.mhenni.tn/<outil>/` sont réécrits en liens internes par le build.
- Poteau (`web/poteau/`) : le cours fait foi. Tout poteau, court ou élancé, par la méthode simplifiée ; le pivot C n'est affiché que comme borne théorique. HA 16 au plus, RL ϕ6 par défaut, notations du cours (α_e = 15, s pour l'espacement).
- Liens préremplis du poteau : `?ch=4&ex=1&b=25&h=25&dp=4.2&l=3.2&appui=contrevente&ned=800&beton=C25/30&phi=16` (voir `prefill()`). Le lien remplit les champs, il ne lance jamais le calcul.
