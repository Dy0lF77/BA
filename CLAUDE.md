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
- Poutre (`web/poutre/`) : le cours fait foi (ch. 5, 6 et 8). μ_lim = 0,372 (S 500 B) ou 0,392 (S 400 B), jamais μ_lu ; en classe XD, dimensionnement à l'ELS en plus (0,6 f_ck, α_e = 15). HA 16 au plus, paquets de 2 barres, même nombre de files en haut et en bas, un seul lit et nombre pair de files pour les poutres plates (b ≥ 2 h). Bielles avec V_Ed au nu, cours avec V_Ed(d).
- Liens préremplis de la poutre (voir `prefill()`) : `?ch=8&ex=1&b=30&h=60&c=3.8&ped=80&l=6&a=30&epingle=0` (charge ELU, `fed` et `xf` pour une charge concentrée), `?g=25&q=15&l=5&pp=1` (`pp=1` : g comprend le poids propre) ou `?med=250&ved=100`. Le lien ne lance jamais le calcul.
- Poutre, éléments (`elem=rect|te|nervure|dalle`) : `nervure` et `dalle` sont sans cadres (V_Ed(d) ≤ V_Rd,c exigé). La dalle se calcule par bande de 1 m, ou sur `larg` en mètres ; charges et moments par mètre de largeur. T : `hf`, puis `beff` ou `bi1` et `bi2` (`l0` facultatif).
- Poutre, ELS (ch. 6) : section fissurée avec α_e = 15 ; fissuration acceptée si les tableaux 7.2N ou 7.3N ou le calcul direct passent, avec avertissement si w_k dépasse la limite ; élancement limite avec ρ calculé sur la section nécessaire (EC2 7.4.2). Champs : `mser`, `mqp`, `psi2`, `lfl`, `kfl`, `cloisons=1`.
- Poutre : les épingles ne comptent pas dans A_sw par défaut (ch. 8 ex. 1 et 6, ch. 9 ex. 5) ; `epingle=1` les compte (ch. 8 ex. 4).
- Poutre continue (`web/poutre-continue/`) : le cours fait foi (ch. 9). Forfaitaire, Caquot, Caquot minorée ; arrêts sur l'enveloppe décalée (Caquot) ou forfaitaires si q ≤ g. Une barre filante par file, une seconde ajoutée là où il en faut. V sur appui : les deux travées voisines chargées, les suivantes non. Lien prérempli : `?ch=9&ex=5&l=5,5,5&g=18&q=8&pp=1&b=25&h=40&phi=12&meth=caquot`. Le lien « Détail » préremplit l'outil Poutre à partir de `#lien-poutre`, réécrit par le build.
