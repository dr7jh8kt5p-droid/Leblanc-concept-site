# Nouveau site Leblanc Concept

## Voir le site
Ouvre `index.html` dans ton navigateur (double-clic). Les photos viennent du dossier `images/` de l'ancien site, il faut donc être connecté à Internet.

## Ce qui a changé par rapport à l'ancien site
- Nouveau logo Leblanc Concept, nouvelles couleurs (bleu nuit, orange, turquoise, bleu)
- Design moderne et pensé pour le téléphone : numéro cliquable, barre « Appeler / Itinéraire » en bas d'écran
- Indicateur « Ouvert maintenant / Fermé » selon l'heure belge
- SEO : un H1 et une meta description par page, balises Open Graph, fiche entreprise locale (schema.org), sitemap.xml et robots.txt
- Mêmes adresses de pages qu'avant, pour garder le référencement Google
- Pages Mentions légales et Confidentialité (RGPD), case de consentement sur le formulaire
- Polices hébergées sur le site (pas de Google Fonts), aucun cookie de suivi
- Fautes corrigées, SPRL devenue SRL, AWIPH devenue AVIQ

## À faire avant la mise en ligne
1. Logo : redessiné en vectoriel (`assets/img/logo.svg`), net à toutes les tailles. À faire valider.
2. Compléter le nom de l'hébergeur dans `mentions-legales.html`.
3. Vérifier que l'hébergement accepte le PHP (pour `contact.php`) et tester le formulaire.
4. Dans `_build.py`, mettre `PH = "images/"` puis relancer `python3 _build.py .` si le site est publié sur le même serveur que l'ancien (le dossier `images/` y est déjà).
5. Promo : remplir `PROMO = {...}` dans `_build.py` pour afficher un bandeau, puis relancer le script.

## Modifier les textes
Tous les textes sont dans `_build.py`. Modifie-les puis lance `python3 _build.py .` dans ce dossier pour régénérer les pages.

## Sécurité
- Politique de sécurité du contenu (CSP) : seuls les fichiers du site peuvent être chargés, aucun script externe ni en ligne.
- Liens externes en `rel="noopener noreferrer"`.
- `contact.php` : vérification de l'origine, piège à robots et délai minimum, limite de 5 envois par heure et par IP, liste blanche des sujets, protection contre l'injection d'en-têtes e-mail, texte brut uniquement.
- En-têtes HTTP prêts à l'emploi : `.htaccess` (Apache) et `_headers` (Netlify / Cloudflare Pages). GitHub Pages ne permet pas d'en-têtes personnalisés : la CSP en balise meta prend le relais.
- `.well-known/security.txt` pour signaler une faille.
