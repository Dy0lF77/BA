// Construit www/ (ce que l'application embarque) à partir de web/ (la source du site).
//
// web/ reste identique à calculette.mhenni.tn : on peut le publier tel quel sur cPanel.
// www/ est la version hors ligne pour l'application :
//   - polices Google remplacées par des fichiers locaux (vendor/fonts/)
//   - three.js chargé localement au lieu du CDN jsdelivr (vendor/three/)
//   - liens vers calculette.mhenni.tn remplacés par des liens internes
//   - blocs « site-seul » retirés (téléchargement de l'APK, inutile dans l'application)
//   - liens de dossier ("poutre/") complétés en "poutre/index.html"

import { cpSync, mkdirSync, readFileSync, writeFileSync, rmSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join, dirname, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const src = join(root, 'web');
const out = join(root, 'www');
const nm = join(root, 'node_modules');

rmSync(out, { recursive: true, force: true });
cpSync(src, out, { recursive: true });
rmSync(join(out, 'appli'), { recursive: true, force: true }); // l'APK ne s'embarque pas lui-même

// ---------- Polices locales ----------
const fontDir = join(out, 'vendor', 'fonts');
mkdirSync(fontDir, { recursive: true });

// Graisses utilisées par les pages (voir l'URL Google Fonts dans web/*.html)
const fontCss = [
  ['barlow-condensed', ['500.css', '600.css', '700.css']],
  ['lato', ['400.css', '400-italic.css', '700.css']],
  ['jetbrains-mono', ['400.css', '500.css']],
];
const keepSubsets = /-(latin|latin-ext|greek)-\d/; // pas de cyrillique ni vietnamien

let css = '/* Polices embarquées (Fontsource, licence SIL OFL) */\n';
for (const [pkg, files] of fontCss) {
  for (const f of files) {
    const text = readFileSync(join(nm, '@fontsource', pkg, f), 'utf8');
    for (const block of text.split(/(?=\/\* )/)) {
      const m = block.match(/url\(\.\/files\/([^)]+\.woff2)\)/);
      if (!m || !keepSubsets.test(m[1])) continue;
      cpSync(join(nm, '@fontsource', pkg, 'files', m[1]), join(fontDir, m[1]));
      css += block
        .replace(/, url\([^)]+\.woff\) format\('woff'\)/, '')
        .replace(/url\(\.\/files\//, 'url(./');
    }
  }
}
writeFileSync(join(fontDir, 'fonts.css'), css);

// ---------- three.js local ----------
const threeDir = join(out, 'vendor', 'three');
const threeSrc = join(nm, 'three');
mkdirSync(join(threeDir, 'build'), { recursive: true });
cpSync(join(threeSrc, 'build', 'three.module.js'), join(threeDir, 'build', 'three.module.js'));
for (const addon of ['controls/OrbitControls.js', 'renderers/CSS2DRenderer.js']) {
  const dest = join(threeDir, 'examples', 'jsm', addon);
  mkdirSync(dirname(dest), { recursive: true });
  cpSync(join(threeSrc, 'examples', 'jsm', addon), dest);
}

// ---------- Réécriture des pages HTML ----------
function htmlFiles(dir) {
  return readdirSync(dir).flatMap((n) => {
    const p = join(dir, n);
    if (statSync(p).isDirectory()) return n === 'vendor' ? [] : htmlFiles(p);
    return n.endsWith('.html') ? [p] : [];
  });
}

const GOOGLE_FONTS = /<link[^>]+href="https:\/\/fonts\.(googleapis|gstatic)\.com[^"]*"[^>]*>\s*/g;

for (const file of htmlFiles(out)) {
  const depth = relative(out, dirname(file)).split(sep).filter(Boolean).length;
  const up = depth ? '../'.repeat(depth) : './';
  let html = readFileSync(file, 'utf8');
  const before = html;

  // Blocs réservés au site
  html = html.replace(/[ \t]*<!-- site-seul[\s\S]*?<!-- \/site-seul -->\s*?\n/g, '');

  // Polices
  html = html.replace(GOOGLE_FONTS, '');
  html = html.replace('</head>', `<link rel="stylesheet" href="${up}vendor/fonts/fonts.css">\n</head>`);

  // three.js
  html = html.replaceAll('https://cdn.jsdelivr.net/npm/three@0.170.0/build/', `${up}vendor/three/build/`);
  html = html.replaceAll('https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/', `${up}vendor/three/examples/jsm/`);

  // Liens vers l'accueil du site → accueil de l'application
  html = html.replaceAll('href="https://calculette.mhenni.tn/"', `href="${up}index.html"`);

  // Liens absolus vers les autres outils → liens internes
  html = html.replace(/href="https:\/\/calculette\.mhenni\.tn\/(poutre-continue|poutre|poteau|semelle|pivots)\/"/g, `href="${up}$1/index.html"`);

  // Liens de dossier → fichier index.html explicite
  html = html.replace(/href="(poutre-continue|poutre|poteau|semelle|pivots|descente-charges)\/"/g, 'href="$1/index.html"');

  if (/cdn\.jsdelivr\.net|fonts\.googleapis\.com/.test(html)) {
    throw new Error(`Dépendance en ligne restante dans ${relative(root, file)}`);
  }
  if (/\.apk\b/.test(html)) throw new Error(`Lien vers l'APK restant dans ${relative(root, file)}`);
  if (html !== before) writeFileSync(file, html);
  console.log('  ✓', relative(root, file));
}

if (!existsSync(join(out, 'index.html'))) throw new Error('www/index.html manquant');
console.log('www/ prêt (hors ligne).');
