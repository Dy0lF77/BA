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
