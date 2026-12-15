#!/usr/bin/env python3
"""Génère les pages HTML du site Leblanc Concept."""
import json, os, sys
from html import escape

OUT = sys.argv[1]
SITE = "https://www.leblancsanitaire.be"
# Photos : dossier images/ de l'ancien site (déjà sur l'hébergement).
# Pour la mise en ligne sur le même serveur, remplacer par "images/".
PH = "assets/img/photos/"
TEL = "+3271727112"
TEL_TXT = "071 72 71 12"
MAIL = "info@leblancsanitaire.be"

# Bandeau promo : mettre None pour le masquer.
# Exemple : {"texte": "<strong>Portes ouvertes</strong> du 12 au 24 octobre : promotions exceptionnelles en magasin", "lien": "contact.html", "bouton": "Infos"}
PROMO = None

ICON = {
 "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>',
 "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
 "box": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 16V8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4a2 2 0 0 0 1-1.7z"/><path d="M3.3 7 12 12l8.7-5M12 22V12"/></svg>',
 "ruler": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21.3 15.3 8.7 2.7a1 1 0 0 0-1.4 0L2.7 7.3a1 1 0 0 0 0 1.4l12.6 12.6a1 1 0 0 0 1.4 0l4.6-4.6a1 1 0 0 0 0-1.4z"/><path d="m7.5 10.5 2-2M10.5 13.5l2-2M13.5 16.5l2-2"/></svg>',
 "tool": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/></svg>',
 "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/></svg>',
 "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
}

SERVICES = [
 # slug (anciennes URL conservées pour le référencement), nom, accroche, image de carte
 ("salle-de-bain-leblanc-sanitaire-mettet.html", "Salle de bain", "Showroom, meubles sur mesure, douches à l'italienne, robinetterie et équipements PMR.", "show-room-salle-de-bain-leblanc-sanitaire-mettet.jpg"),
 ("chauffage-leblanc-sanitaire-mettet.html", "Chauffage", "Étude de chauffage sur mesure : radiateurs, chauffage par le sol, chaudières, infrarouge.", "chaudiere-nuos.jpg"),
 ("ventilation-leblanc-sanitaire-mettet.html", "Ventilation", "VMC simple et double flux pour une maison saine qui respire, été comme hiver.", "ventilation-double-flux.jpg"),
 ("tuyauteries-leblanc-sanitaire-mettet.html", "Tuyauterie", "Un stock impressionnant : PVC, cuivre, acier, multicouche, égouttage jusqu'au Ø 400.", "tuyau-leblanc-sanitaire-castaigne-mettet.jpg"),
 ("traitement-de-l-eau-leblanc-sanitaire-mettet.html", "Traitement de l'eau", "Citernes, fosses septiques, gouttières et caniveaux pour valoriser l'eau de pluie.", "traitement-de-l-eau-leblanc-sanitaire-mettet.jpg"),
 ("jardinage-leblanc-sanitaire-mettet.html", "Jardinage", "Matériel Gardena, arrosage goutte-à-goutte, pompes, étangs et dalles TERRA-DALL.", "gardena-jardinage-leblanc-sanitaire.jpg"),
 ("leblanc-sanitaire-mettet.html", "Matériel professionnel", "Construction, agriculture, voirie, incendie, collectivités et location d'outillage.", "pour-les-professionnel-leblanc-mettet.jpg"),
]

HOURS = [(1,"Lundi","7h30 – 12h00 · 13h00 – 18h00"),(2,"Mardi","7h30 – 12h00 · 13h00 – 18h00"),(3,"Mercredi","7h30 – 12h00 · 13h00 – 18h00"),(4,"Jeudi","7h30 – 12h00 · 13h00 – 18h00"),(5,"Vendredi","7h30 – 12h00 · 13h00 – 18h00"),(6,"Samedi","7h30 – 12h00"),(0,"Dimanche","Fermé")]
TOWNS = ["Mettet","Nalinnes","Gerpinnes","Châtelet","Charleroi","Sambreville","Floreffe","Wépion","Profondeville","Anhée","Yvoir","Florennes","Fraire","Walcourt","Beaumont","Fosses-la-Ville","Namur"]
MAPS = "https://www.google.com/maps/search/?api=1&query=Rue+Albert+1er+112+5640+Mettet"

def hours_table():
    rows = "".join(f'<tr data-day="{d}"><th scope="row">{n}</th><td>{h}</td></tr>' for d,n,h in HOURS)
    return f'<table class="hours"><caption class="hp">Heures d\'ouverture</caption>{rows}</table>'

def jsonld():
    data = {
      "@context":"https://schema.org","@type":"HomeAndConstructionBusiness",
      "name":"Leblanc Concept – Sanitaire & Chauffage","alternateName":"Leblanc Sanitaire",
      "url":SITE+"/","logo":SITE+"/assets/img/logo-symbole.png","image":SITE+"/"+PH+"leblanc-sanitaire-chauffage-mettet-namur.jpg",
      "telephone":"+32 71 72 71 12","email":MAIL,"vatID":"BE0446181192",
      "address":{"@type":"PostalAddress","streetAddress":"Rue Albert 1er 112","postalCode":"5640","addressLocality":"Mettet","addressRegion":"Namur","addressCountry":"BE"},
      "areaServed":TOWNS,
      "openingHoursSpecification":[
        {"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"07:30","closes":"12:00"},
        {"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"13:00","closes":"18:00"},
        {"@type":"OpeningHoursSpecification","dayOfWeek":"Saturday","opens":"07:30","closes":"12:00"}],
    }
    return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False)+'</script>'

def head(title, desc, path, img):
    url = SITE + "/" + ("" if path=="index.html" else path)
    return f'''<!DOCTYPE html>
<html lang="fr-BE" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; form-action 'self'; base-uri 'self'; object-src 'none'; upgrade-insecure-requests">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{escape(title)}</title>
<meta name="claude:search" content="Maquette du site vitrine Leblanc Concept, magasin de sanitaire, chauffage et tuyauterie à Mettet. Pages produits, contact, horaires et pages légales, en noir, blanc et orange.">
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_BE">
<meta property="og:site_name" content="Leblanc Concept">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/{img}">
<meta name="theme-color" content="#151934">
<link rel="icon" type="image/png" href="assets/img/favicon.png">
<link rel="apple-touch-icon" href="assets/img/favicon.png">
<link rel="preload" href="assets/fonts/montserrat.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/style.css">
{jsonld()}
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
'''

def brand():
    return '<a class="brand" href="index.html" aria-label="Leblanc Concept, retour à l\'accueil"><img src="assets/img/logo.svg" alt="" width="48" height="41"><span><b>Leblanc</b><i>Concept</i></span></a>'

def header(active):
    def cur(p): return ' aria-current="page"' if p==active else ""
    sub = "".join(f'<a href="{s}"{cur(s)}>{n}</a>' for s,n,_,_ in SERVICES[:-1])
    svc_active = ' aria-current="page"' if active in [s for s,_,_,_ in SERVICES[:-1]] else ""
    return f'''<div class="topbar"><div class="container">
<span class="open-status" data-open-status><span class="dot"></span><span data-label>Lun – ven 7h30 – 18h · sam 7h30 – 12h</span></span>
<span><span class="hide-sm">Rue Albert 1er 112, Mettet · </span><a href="tel:{TEL}">{TEL_TXT}</a></span>
</div></div>
<header class="header"><div class="container">
{brand()}
<button class="menu-toggle" aria-controls="nav" aria-expanded="false"><span class="hp">Menu</span>{ICON["menu"]}</button>
<nav id="nav" class="nav" aria-label="Navigation principale">
<a href="index.html"{cur("index.html")}>Accueil</a>
<div class="has-sub"><a href="index.html#services"{svc_active}>Nos produits</a><div class="sub">{sub}</div></div>
<a href="leblanc-sanitaire-mettet.html"{cur("leblanc-sanitaire-mettet.html")}>Professionnels</a>
<a href="contact.html"{cur("contact.html")}>Contact</a>
</nav>
<a class="btn btn--primary btn--call-desktop" href="tel:{TEL}">{ICON["phone"]}{TEL_TXT}</a>
</div></header>
'''

def promo():
    if not PROMO: return ""
    return f'<div class="promo"><div class="container"><p>{PROMO["texte"]}</p><a class="btn" href="{PROMO["lien"]}">{PROMO["bouton"]}</a></div></div>'

def cta():
    return f'''<section class="section"><div class="container"><div class="cta reveal">
<div><h2>Un projet, une question, une pièce introuvable ?</h2><p>Passez au magasin ou appelez-nous : notre équipe vous conseille et vous prépare un devis.</p></div>
<div class="btn-row"><a class="btn btn--primary" href="tel:{TEL}">{ICON["phone"]}Appeler</a><a class="btn btn--ghost" href="contact.html">Écrire un message</a></div>
</div></div></section>'''

def footer():
    links = "".join(f'<li><a href="{s}">{n}</a></li>' for s,n,_,_ in SERVICES)
    return f'''</main>
<footer class="footer"><div class="container">
<div class="footer__grid">
<div>{brand()}<p>Sanitaire, chauffage, tuyauterie et traitement de l'eau à Mettet depuis plus de 50 ans, pour les particuliers comme pour les professionnels.</p></div>
<div><h4>Nos produits</h4><ul>{links}</ul></div>
<div><h4>Contact</h4><ul>
<li>Rue Albert 1er 112<br>5640 Mettet</li>
<li><a href="tel:{TEL}">{TEL_TXT}</a></li>
<li><a href="mailto:{MAIL}">{MAIL}</a></li>
<li><a href="{MAPS}" target="_blank" rel="noopener noreferrer">Itinéraire</a></li>
</ul></div>
<div><h4>Horaires</h4>{hours_table()}</div>
</div>
<div class="footer__bottom">
<span>© <span id="y">2026</span> Leblanc Sanitaire SRL · Rue Albert 1er 112, 5640 Mettet · BCE/TVA BE 0446.181.192 · RPM Liège, division Namur</span>
<span><a href="mentions-legales.html">Mentions légales</a> · <a href="conditions-utilisation.html">Conditions d'utilisation</a> · <a href="confidentialite.html">Confidentialité</a> · <a href="politique-cookies.html">Cookies</a></span>
</div>
</div></footer>
<div class="callbar"><a class="btn btn--primary" href="tel:{TEL}">{ICON["phone"]}Appeler</a><a class="btn btn--outline" href="{MAPS}" target="_blank" rel="noopener noreferrer">{ICON["pin"]}Itinéraire</a></div>
<div class="lightbox" role="dialog" aria-modal="true" aria-label="Agrandissement"><button type="button" aria-label="Fermer">×</button><img alt=""></div>
<script src="assets/js/main.js" defer></script>
</body>
</html>
'''

def page_hero(h1, lead, img, crumb):
    return f'''<main id="contenu">
<section class="page-hero"><img src="{PH}{img}" alt="" fetchpriority="high"><div class="container">
<nav class="crumbs" aria-label="Fil d'Ariane"><a href="index.html">Accueil</a> › {crumb}</nav>
<h1>{h1}</h1><p class="lead">{lead}</p>
<div class="btn-row"><a class="btn btn--primary" href="tel:{TEL}">{ICON["phone"]}{TEL_TXT}</a><a class="btn btn--ghost" href="contact.html">Demander un devis</a></div>
</div></section>'''

def cats(groups):
    out = []
    for title, items in groups:
        lis = "".join(f"<li>{i}</li>" for i in items)
        out.append(f'<div class="cat reveal"><h3>{title}</h3><ul class="checklist">{lis}</ul></div>')
    return '<div class="cats">' + "".join(out) + "</div>"

def gallery(imgs, alt):
    items = "".join(f'<a href="{PH}{i}"><img src="{PH}{i}" alt="{escape(alt)}" loading="lazy" decoding="async" width="600" height="600"></a>' for i in imgs)
    return f'<div class="gallery">{items}</div>'

def write(name, html):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(html)

def others(current):
    cards = []
    for s,n,d,img in SERVICES:
        if s == current: continue
        cards.append(f'<a class="card reveal" href="{s}"><div class="card__img"><img src="{PH}{img}" alt="" loading="lazy" decoding="async" width="500" height="375"></div><div class="card__body"><h3>{n}</h3><p>{d}</p><span class="card__more">Découvrir</span></div></a>')
    return f'<section class="section section--soft"><div class="container"><div class="section-head"><span class="eyebrow">Aussi chez Leblanc</span><h2>Nos autres rayons</h2></div><div class="grid grid--3">{"".join(cards[:4])}</div></div></section>'

# ---------- Pages de service ----------
PAGES = [
 dict(slug="salle-de-bain-leblanc-sanitaire-mettet.html", crumb="Salle de bain",
  title="Salle de bain et douche à Mettet | Showroom Leblanc Concept",
  desc="Showroom salle de bain à Mettet : meubles sur mesure, douches à l'italienne, robinetterie, WC, équipements PMR et saunas infrarouges. Conseils et devis chez Leblanc.",
  h1="La salle de bain de vos rêves, à Mettet",
  lead="Découvrez notre showroom et les meilleures marques, que vous rénoviez entièrement ou que vous remplaciez simplement une baignoire par une douche.",
  hero="leblanc-sanitaire-salle-de-bain.jpg",
  intro_h="Votre spécialiste incontournable pour la salle de bain",
  intro=["Vous voulez donner un confort douillet à votre espace bain ? Remplacer en un clin d'œil votre vieille baignoire par un espace douche actuel ? Ou avez-vous besoin d'une installation sanitaire PMR, mieux adaptée à une mobilité réduite ?",
         "Chez Leblanc, à Mettet, vous trouvez les meilleures marques et les conseils d'une équipe qui connaît son métier depuis plus de 50 ans. À découvrir aussi : nos saunas infrarouges Health Mate."],
  intro_img="leblanc-sanitaire-salle-de-bain-mettet.jpg",
  groups=[("Équipements",["Porcelaines : lavabos, tubs de douche, WC, bidets, lave-mains","Meubles de série et sur mesure","Miroirs et armoires de toilette, avec ou sans éclairage","Robinetterie","Accessoires : porte-serviettes, porte-savon…"]),
          ("Douche et WC",["Tubs de douche : acier émaillé, acryl, porcelaine, à l'italienne","Parois et cabines de douche","WC et abattants assortis, WC broyeurs","Urinoirs","Abattants de WC décoratifs","Extracteurs d'air"]),
          ("Mobilité réduite et bien-être",["Installations pour personnes à mobilité réduite","Matériel PMR et aide pour les dossiers AVIQ (ex-AWIPH)","Saunas infrarouges Health Mate"])],
  gallery=["salle-de-bain-leblanc-mettet-sanitaire.jpg","salle-de-bain-leblanc-mettet-sanitaire-robinetterie.jpg","salle-de-bain-leblanc-mettet-sanitaire-robinet.jpg","salle-de-bain-robinet-leblanc-sanitaire-specialiste.jpg","douche-salle-de-bain-robinet-leblanc-sanitaire.jpg","salle-de-bain-douche-robinet-le-blanc-sanitaire.jpg","salle-de-bain-robinet-leblanc-sanitaire-pas-cher.jpg","vente-salle-de-bain-robinet-leblanc-sanitaire.jpg","robineterie-vente-leblanc-sanitaire-pas-cher.jpg","salle-de-bain-leblanc-sanitaire.jpg","salle-de-bain-robinet-leblanc-sanitaire.jpg","salle-de-bain-robinet-le-blanc-sanitaire.jpg","saunas-infra-rouge-health-mate-leblanc-mettet.jpg","saunas-infra-rouge-health-mate-leblanc-sanitaire-mettet.jpg","sauna-infra-rouge-health-mate-mettet.jpg","sauna-infra-rouge-healthmate-mettet.jpg"],
  alt="Salle de bain et robinetterie, showroom Leblanc à Mettet"),
 dict(slug="chauffage-leblanc-sanitaire-mettet.html", crumb="Chauffage",
  title="Chauffage à Mettet : radiateurs, chaudières, chauffage par le sol | Leblanc",
  desc="Étude de chauffage sur mesure et devis complet à Mettet : chaudières, radiateurs, chauffage par le sol, panneaux infrarouges, tubage de cheminée. Pièces en stock.",
  h1="Votre expert en chauffage à Mettet",
  lead="Chauffage traditionnel, par le sol ou panneaux infrarouges : nous avons la solution, et un nombre impressionnant de pièces en stock.",
  hero="chauffage-par-le-sol-leblanc-mettet.jpg",
  intro_h="Une étude de chauffage sur mesure",
  intro=["Quel que soit le système choisi, nos conseils de professionnels et notre longue expérience vous aident à faire le bon choix.",
         "Nous réalisons votre étude de chauffage sur mesure, ainsi qu'un devis reprenant tout le matériel nécessaire à l'installation."],
  intro_img="radiateur-chauffage-leblanc-mettet.jpg",
  groups=[("Production et régulation",["Chaudières de tous types","Vases d'expansion, circulateurs","Groupes de sécurité, entonnoirs siphonnés","Thermostats d'ambiance"]),
          ("Émission",["Radiateurs et raccords radiateurs","Fixations, vannes et têtes thermostatiques","Chauffage par le sol","Panneaux infrarouges"]),
          ("Tuyauterie et conduits",["Multicouche, acier galvanisé ou bleu de Meuse, cuivre, tubes chromés","Accessoires adaptés à chaque système","Pour installation sous chape ou apparente","Cheminées inox pour le tubage"])],
  gallery=["installation-radiateur-chauffage-lebanc-mettet.jpg","radiateur-chauffage-leblanc-sanitaire-mettet.jpg","radiateur-chauffage-par-le-sol-mettet-leblanc.jpg","air-conditionne-chauffage-leblanc-sanitaire-mettet.jpg","radiateur-chauffage-leblanc-sanitaire-mettet-chauffagiste.jpg","radiateur-radson-mettet-leblanc-sanitaire.jpg","radiateur-chauffage-leblanc-sanitaire-ariston-chauffagiste.jpg","radiateur-chauffage-leblanc-sanitaire-vaillant-chauffagiste.jpg","chaudiere-chauffage-leblanc-sanitaire-mettet-chauffagiste.jpg"],
  alt="Radiateurs et chaudières chez Leblanc à Mettet"),
 dict(slug="ventilation-leblanc-sanitaire-mettet.html", crumb="Ventilation",
  title="Ventilation VMC simple et double flux à Mettet | Leblanc Concept",
  desc="Idées, conseils et matériel pour votre ventilation mécanique contrôlée (VMC) simple ou double flux à Mettet. Une maison saine qui respire, été comme hiver.",
  h1="Une maison saine qui respire",
  lead="Idées, conseils et tout le matériel pour installer votre ventilation mécanique contrôlée.",
  hero="ventilation-leblanc-sanitaire.jpg",
  intro_h="Les bienfaits d'une VMC",
  intro=["Une VMC vous apporte un bien-être inestimable : une aération douce et continue, qui ventile l'hiver sans refroidir et aère l'été sans faire entrer l'air chaud.",
         "Simple flux ou double flux ? Nous vous aidons à choisir le système adapté à votre habitation, et vous trouvez chez nous tout le matériel nécessaire."],
  intro_img="itho-climatisation-ventilation-leblanc-sanitaire.jpg",
  groups=[("Ventilation",["VMC simple flux","VMC double flux avec récupération de chaleur","Extracteurs pour WC et salles de bain","Grilles d'aération","Gaines et accessoires"])],
  gallery=["ventilation-double-flux.jpg","itho-climatisation-ventilation-leblanc-sanitaire.jpg"],
  alt="Ventilation double flux chez Leblanc à Mettet"),
 dict(slug="tuyauteries-leblanc-sanitaire-mettet.html", crumb="Tuyauterie",
  title="Tuyauterie PVC, cuivre, acier et multicouche à Mettet | Leblanc",
  desc="Un stock impressionnant de tuyaux à Mettet : PVC, cuivre, acier, multicouche, PE, égouttage jusqu'au Ø 400, drainage, piscines. Commandes spéciales rapides.",
  h1="Un stock impressionnant de tuyauterie",
  lead="PVC, cuivre, acier, multicouche : tout ce dont vous avez besoin, pour l'adduction, l'évacuation et bien d'autres usages.",
  hero="leblanc-sanitaire-tuyauterie-mettet.jpg",
  intro_h="Du plus petit au plus grand diamètre",
  intro=["Piscine, VMC, récupération d'eau de pluie, groupe hydrophore, drainage des fondations… Chaque application demande une tuyauterie spécifique. Faites confiance à notre expérience.",
         "Vous rénovez une maison ancienne dans le respect des matériaux ? Nous vous procurons toujours les tuyaux de cuivre ou d'acier et leurs accessoires. Et si une pièce n'est pas en stock, nous la commandons dans un minimum de temps."],
  intro_img="tuyauterie-leblanc-sanitaire-chauffage-mettet.jpg",
  groups=[("Sanitaire",["Multicouche, gainé ou non, raccords à compression ou à sertir","Cuivre en barre ou en rouleau, enrobé ou non","Acier galvanisé ou bleu de Meuse, jusqu'au diamètre 3″","Chromé (tube SCHELL)","PVC adduction et évacuation, Ø 20 à 400","PE (Socarex, Geberit…)","Égouttage en stock jusqu'au Ø 400"]),
          ("Chauffage",["Multicouche","Cuivre rigide ou recuit, enrobé ou nu","Acier galvanisé ou bleu de Meuse","Tubes chromés pour radiateurs","Inox pour le tubage des cheminées"]),
          ("Applications spéciales",["PVC pression pour piscines","Tuyaux souples pour hydrocarbures (cuves mazout, pompes à carburant)","Tuyaux enroulables à plat pour service incendie","Évacuation de hottes","Gaines annelées avec tire-fil","Drainage perforé ou non, enrobé ou non","Tuyaux d'arrosage, souples, annelés ou blindés"])],
  gallery=["tuyau-vente-mettet-sanitaire-leblanc.jpg","tuyau-vente-mettet-sanitaire-leblanc-tuyauterie.jpg","tuyau-vente-mettet-sanitaire-leblanc-cuivre.jpg","tuyauterie-tuyau-leblanc-mettet.jpg","tuyaux-leblanc-sanitaire-chauffage-mettet.jpg","tuyauterie-leblanc-sanitaire-chauffage-namur.jpg","tuyau-sanitaire-leblanc-evacuation.jpg","tuyauterie-specialisee-leblanc-sanitaire-namur-mettet.jpg","tuyau-protection-hiver-chauffage-sanitaire-leblanc.jpg","leblanc-sanitaire-chauffage-mettet-tuyaux.jpg"],
  alt="Stock de tuyauterie chez Leblanc à Mettet"),
 dict(slug="traitement-de-l-eau-leblanc-sanitaire-mettet.html", crumb="Traitement de l'eau",
  title="Citernes, fosses septiques et eau de pluie à Mettet | Leblanc",
  desc="Stockage et traitement de l'eau à Mettet : citernes, fosses septiques, chambres de visite, gouttières, caniveaux et produits bio. Matériel et conseils.",
  h1="Stockage et traitement de l'eau",
  lead="Récoltez et stockez l'eau de pluie pour la réutiliser de façon intelligente et économique.",
  hero="stockage-traitement-de-l-eau.jpg",
  intro_h="Préservez votre « capital eau »",
  intro=["Nous mettons à votre disposition tout le matériel et les conseils pour réaliser votre citerne ou votre fosse septique, optimiser son remplissage, l'entretenir et préserver la qualité de votre eau.",
         "Pour vos citernes et fosses, nous proposons aussi un grand choix de produits bio."],
  intro_img="citerne-eau-de-pluie-leblanc-sanitaire.jpg",
  groups=[("Stockage",["Citernes","Produits FULGURANT : désinfectants et nettoyants","Taques en fonte ou tampons PVC","Chambres de visite","Fosses septiques et stations d'épuration","Enzymes activateurs et produits de débouchage"]),
          ("Gouttières",["Gouttières en PVC","Déviateurs d'eaux pluviales","Tous les accessoires"]),
          ("Caniveaux",["En PVC","En béton"])],
  gallery=["chambre-de-visite-leblanc-sanitaire.jpg","fulgurant-deboucheur-egout.jpg","fosse-septique-leblanc-sanitaire-mettet.jpg","deviateur-eau-de-pluie-leblanc-sanitaire.jpg","boralit-station-epuration-leblanc.jpg","gouttiere-pvc.jpg"],
  alt="Matériel de stockage et traitement de l'eau chez Leblanc"),
 dict(slug="jardinage-leblanc-sanitaire-mettet.html", crumb="Jardinage",
  title="Matériel de jardin et arrosage Gardena à Mettet | Leblanc Concept",
  desc="Tout pour le jardin à Mettet : matériel Gardena, arrosage goutte-à-goutte, pompes, bâches d'étang, citernes à eau de pluie, dalles TERRA-DALL.",
  h1="Un jardin agréable, toute l'année",
  lead="Confort de jardinage, arrosage du potager, petit étang : nous vous aidons à aménager et entretenir votre jardin.",
  hero="jardinage-jardin-leblanc-sanitaire.jpg",
  intro_h="Le jardin, un lieu d'évasion pour toute la famille",
  intro=["Les étés sont de plus en plus beaux : profitez pleinement de votre jardin. Voici ce que nous proposons pour améliorer votre confort, faciliter l'arrosage ou installer un petit étang."],
  intro_img="gardena-tuyau-arrosage-leblanc-sanitaire.jpg",
  groups=[("Arrosage",["Matériel GARDENA","Raccords et lances d'arrosage","Arroseurs","Arrosage goutte-à-goutte","Prises d'eau"]),
          ("Eau et étang",["Pompes pour pièces d'eau","Bâches d'étang","Citernes à eau de pluie en PVC","Déviateurs d'eaux pluviales","Produit de colmatage pour citernes","Bondes"]),
          ("Aménagement et entretien",["Outils de jardin et de nettoyage","Plexi pour serres et couches","Drains et géotextile BIDIM","Dalles TERRA-DALL pour allées en gravier","Pelles de déneigement"])],
  gallery=["gardena-jardinage-leblanc-sanitaire.jpg","gardena-tuyau-arrosage-leblanc-sanitaire.jpg","pompe-a-eau-leblanc-sanitaire.jpg","terradall-leblanc-sanitaire-mettet.jpg"],
  alt="Matériel de jardin chez Leblanc à Mettet"),
 dict(slug="leblanc-sanitaire-mettet.html", crumb="Professionnels",
  title="Matériel professionnel à Mettet : construction, agriculture, voirie | Leblanc",
  desc="Fournisseur de matériel pro à Mettet : construction, agriculture, voirie et distribution d'eau, service incendie, collectivités, outillage RIDGID et ROTHENBERGER, location.",
  h1="Le matériel professionnel, avec les conseils en prime",
  lead="Agriculteur, entrepreneur, plombier, chauffagiste, pompier, école ou collectivité : vous ne soupçonnez pas tout ce que nous pouvons vous fournir.",
  hero="delta-ms-leblanc-sanitaire-chauffage.jpg",
  intro_h="Votre fournisseur de proximité",
  intro=["Chez Leblanc à Mettet, vous trouvez un large stock et une longue expérience, que vous soyez professionnel ou particulier entreprenant.",
         "Besoin d'une machine pour un chantier ? Nous louons aussi pinces à couder, sertisseuses et machines à souder par électromanchons pour conduites d'eau et de gaz sous pression."],
  intro_img="pour-les-professionnel-leblanc-mettet.jpg",
  groups=[("Construction",["DELTA-MS pour vos fondations","Films plastique bâtiment","Tuyaux d'égouttage et d'évacuation","Drains et coffrages drainants","Chambres de visite, fosses septiques, bacs dégraisseurs","Citernes, pompes et groupes hydrophores","Filtres, adoucisseurs et anticalcaires","Matériel de débouchage et détartrage","Colles, silicones, téflons","Gaines, cours anglaises, grilles d'aération","VMC simple et double flux, tubage de cheminée","Vérandas, polycarbonate, coupoles","Matériel de soudure du cuivre"]),
          ("Agriculture",["Drainage","Filets, films PVC et bâches pour silos","Abreuvoirs","Flotteurs de prairie"]),
          ("Chantiers, écoles et collectivités",["Éviers de cuisine avec ou sans meuble prémonté","Sanitaires : urinoirs, WC surélevés, WC pour enfants","Auges","Pelles à neige"]),
          ("Service incendie",["Bornes incendie","Raccords pompiers et DSP","Tuyaux enroulables à plat"]),
          ("Voirie et distribution d'eau",["Tubes d'égout BENOR","Tubes d'égout « norme usine »","Compteurs d'eau","Prises d'eau","Brides et plateaux"]),
          ("Outillage et location",["RIDGID","ROTHENBERGER","Location de pince à couder","Location de sertisseuse","Location de machine à souder par électromanchons"])],
  gallery=["watermatic-leblanc-sanitaire.jpg","delta-ms-fondation-leblanc-sanitaire.jpg","benor-tube-egout.jpg","rothenberger-leblanc-sanitaire-mettet.jpg"],
  alt="Matériel professionnel chez Leblanc à Mettet"),
]

for p in PAGES:
    html = head(p["title"], p["desc"], p["slug"], PH+p["hero"]) + header(p["slug"]) + promo()
    html += page_hero(p["h1"], p["lead"], p["hero"], p["crumb"])
    paras = "".join(f"<p>{x}</p>" for x in p["intro"])
    html += f'''<section class="section"><div class="container split">
<div class="reveal"><span class="eyebrow">{p["crumb"]}</span><h2>{p["intro_h"]}</h2>{paras}
<p><a class="btn btn--outline" href="contact.html">Demander conseil</a></p></div>
<div class="split__media reveal"><img src="{PH}{p["intro_img"]}" alt="{escape(p["alt"])}" loading="lazy" decoding="async" width="800" height="640"></div>
</div></section>
<section class="section section--soft"><div class="container">
<div class="section-head"><span class="eyebrow">Notre gamme</span><h2>Ce que vous trouvez chez nous</h2><p class="lead">Liste non exhaustive : si vous ne voyez pas ce que vous cherchez, demandez-nous, nous le commandons.</p></div>
{cats(p["groups"])}
</div></section>
<section class="section"><div class="container">
<div class="section-head"><span class="eyebrow">En images</span><h2>Quelques produits</h2></div>
{gallery(p["gallery"], p["alt"])}
</div></section>
{others(p["slug"])}
{cta()}'''
    html += footer()
    write(p["slug"], html)

# ---------- Accueil ----------
cards = "".join(f'<a class="card reveal{" card--accent" if s=="leblanc-sanitaire-mettet.html" else ""}" href="{s}"><div class="card__img"><img src="{PH}{img}" alt="" loading="lazy" decoding="async" width="500" height="375"></div><div class="card__body"><h3>{n}</h3><p>{d}</p><span class="card__more">Découvrir</span></div></a>' for s,n,d,img in SERVICES)
feats = [("users","Des conseils de pros","Plus de 50 ans de métier : on vous aide à choisir la bonne solution, pas seulement le bon produit."),
         ("box","Un stock impressionnant","Des milliers de références disponibles tout de suite, et les commandes spéciales livrées rapidement."),
         ("ruler","Étude et devis sur mesure","Étude de chauffage, projet de salle de bain : nous chiffrons tout le matériel nécessaire."),
         ("tool","Location d'outillage","Pinces à couder, sertisseuses, machines à souder par électromanchons pour vos chantiers.")]
feat_html = "".join(f'<div class="feature reveal"><div class="feature__icon">{ICON[i]}</div><h3>{t}</h3><p>{d}</p></div>' for i,t,d in feats)
brands = ["Vaillant","Ariston","Radson","Geberit","Gardena","Itho","Health Mate","Rothenberger","Ridgid","Schell","Delta-MS","Fulgurant"]
home = head("Leblanc Concept | Sanitaire, chauffage et salle de bain à Mettet",
            "Leblanc Concept (Leblanc Sanitaire) à Mettet depuis plus de 50 ans : showroom salle de bain, chauffage, ventilation, tuyauterie, traitement de l'eau et matériel professionnel. Conseils et devis.",
            "index.html", PH+"leblanc-sanitaire-chauffage-mettet-namur.jpg") + header("index.html") + promo()
home += f'''<main id="contenu">
<section class="hero">
<img class="hero__img" src="{PH}leblanc-sanitaire-chauffage-mettet-namur.jpg" alt="" fetchpriority="high">
<div class="container">
<span class="eyebrow">Sanitaire &amp; chauffage à Mettet</span>
<h1>Construire aujourd'hui <em>les espaces de demain</em></h1>
<p class="lead">Salle de bain, chauffage, ventilation, tuyauterie, traitement de l'eau : depuis plus de 50 ans, particuliers et professionnels trouvent chez Leblanc le bon matériel et les bons conseils.</p>
<div class="btn-row"><a class="btn btn--primary" href="#services">Voir nos produits</a><a class="btn btn--ghost" href="contact.html">Demander un devis</a></div>
<div class="hero__facts">
<div><b>50+ ans</b><span>d'expérience à Mettet</span></div>
<div><b>Showroom</b><span>salle de bain sur place</span></div>
<div><b>Pros &amp; particuliers</b><span>un seul interlocuteur</span></div>
</div>
</div>
</section>

<section class="section" id="services"><div class="container">
<div class="section-head"><span class="eyebrow">Nos produits</span><h2>Tout pour le sanitaire, le chauffage et l'eau</h2><p class="lead">Un magasin, un showroom et un stock important, sur la route principale qui traverse Mettet.</p></div>
<div class="grid grid--3">{cards}<a class="card card--cta reveal" href="contact.html"><div class="card__body"><h3>Vous ne trouvez pas votre bonheur ?</h3><p>Notre liste n'est pas exhaustive. Dites-nous ce que vous cherchez, nous le commandons pour vous.</p><span class="card__more">Nous contacter</span></div></a></div>
</div></section>

<section class="section section--soft"><div class="container">
<div class="section-head center"><span class="eyebrow">Pourquoi Leblanc</span><h2>Plus qu'un magasin, un partenaire de projet</h2></div>
<div class="features">{feat_html}</div>
</div></section>

<section class="section"><div class="container split">
<div class="split__media reveal"><img src="{PH}show-room-salle-de-bain-leblanc-sanitaire-mettet.jpg" alt="Showroom salle de bain Leblanc à Mettet" loading="lazy" decoding="async" width="800" height="640"></div>
<div class="reveal"><span class="eyebrow">Showroom</span><h2>Venez voir, toucher, comparer</h2>
<p>Notre showroom salle de bain vous permet de découvrir meubles, douches, robinetterie et accessoires en vrai, avant de vous décider.</p>
<p>Construction en préparation, rénovation à venir, simple remplacement ? Venez avec vos envies, vos questions ou vos plans : nous construisons la suite ensemble.</p>
<div class="btn-row"><a class="btn btn--primary" href="salle-de-bain-leblanc-sanitaire-mettet.html">Découvrir la salle de bain</a><a class="btn btn--outline" href="{MAPS}" target="_blank" rel="noopener noreferrer">Itinéraire</a></div></div>
</div></section>

<section class="section section--soft"><div class="container">
<div class="section-head"><span class="eyebrow">Nos marques</span><h2>Des marques de confiance</h2><p class="lead">Nous avons sélectionné des fabricants reconnus pour leur qualité et leur service après-vente.</p></div>
<div class="brands">{"".join(f"<span>{b}</span>" for b in brands)}</div>
</div></section>

<section class="section section--navy"><div class="container split">
<div class="reveal"><span class="eyebrow">Zone desservie</span><h2>Au service de toute la région</h2>
<p>Particuliers et professionnels nous font confiance à Mettet et dans toute l'Entre-Sambre-et-Meuse, de Charleroi à Namur.</p>
<div class="towns">{"".join(f"<span>{t}</span>" for t in TOWNS)}</div></div>
<div class="reveal"><div class="info-grid">
<div class="info"><h3>{ICON["pin"]}Adresse</h3><p>Rue Albert 1er 112<br>5640 Mettet</p><a href="{MAPS}" target="_blank" rel="noopener noreferrer">Ouvrir dans Google Maps</a></div>
<div class="info"><h3>{ICON["clock"]}Horaires</h3>{hours_table()}</div>
</div></div>
</div></section>
{cta()}'''
home += footer()
write("index.html", home)

# ---------- Contact ----------
contact = head("Contact et horaires | Leblanc Concept à Mettet",
               "Contactez Leblanc Concept à Mettet : 071 72 71 12, info@leblancsanitaire.be, rue Albert 1er 112. Ouvert du lundi au samedi. Formulaire de demande de devis.",
               "contact.html", PH+"tuyau-leblanc-sanitaire-mettet-egouttage.jpg") + header("contact.html")
contact += page_hero("Parlons de votre projet", "Une question, un devis, une pièce à commander ? Appelez-nous, passez au magasin ou envoyez-nous un message.", "tuyau-leblanc-sanitaire-mettet-egouttage.jpg", "Contact")
contact += f'''<section class="section"><div class="container split split--top">
<div>
<div id="form-status" role="status" hidden></div>
<form class="form" action="contact.php" method="post">
<h2 class="form-title">Envoyer un message</h2>
<div class="row">
<div class="field"><label for="nom">Nom <span class="req">*</span></label><input id="nom" name="nom" maxlength="100" autocomplete="name" required></div>
<div class="field"><label for="tel">Téléphone</label><input id="tel" name="telephone" maxlength="30" type="tel" autocomplete="tel"></div>
</div>
<div class="field"><label for="email">E-mail <span class="req">*</span></label><input id="email" name="email" maxlength="150" type="email" autocomplete="email" required></div>
<div class="field"><label for="sujet">Sujet <span class="req">*</span></label>
<select id="sujet" name="sujet" required><option value="">Choisir…</option><option>Salle de bain</option><option>Chauffage</option><option>Ventilation</option><option>Tuyauterie</option><option>Traitement de l'eau</option><option>Jardinage</option><option>Matériel professionnel</option><option>Location d'outillage</option><option>Autre</option></select></div>
<div class="field"><label for="message">Message <span class="req">*</span></label><textarea id="message" name="message" maxlength="5000" required></textarea></div>
<div class="hp" aria-hidden="true"><label for="site">Ne pas remplir</label><input id="site" name="site" tabindex="-1" autocomplete="off"></div>
<input type="hidden" id="ts" name="ts" value="">
<label class="consent"><input type="checkbox" name="consentement" required><span>J'accepte que mes données soient utilisées pour répondre à ma demande, conformément à la <a href="confidentialite.html">politique de confidentialité</a>. <span class="req">*</span></span></label>
<div><button class="btn btn--primary" type="submit">Envoyer le message</button></div>
<p class="form-note"><span class="req">*</span> Champs obligatoires. Nous répondons en général dans la journée ouvrable.</p>
</form>
</div>
<div class="info-grid info-grid--single">
<div class="info"><h3>{ICON["phone"]}Téléphone</h3><p><a href="tel:{TEL}">{TEL_TXT}</a></p><p class="note">Fax : 071 72 71 66</p></div>
<div class="info"><h3>{ICON["mail"]}E-mail</h3><p><a href="mailto:{MAIL}">{MAIL}</a></p></div>
<div class="info"><h3>{ICON["pin"]}Magasin et showroom</h3><p>Leblanc Sanitaire SRL<br>Rue Albert 1er 112<br>5640 Mettet</p><a href="{MAPS}" target="_blank" rel="noopener noreferrer">Itinéraire dans Google Maps</a></div>
<div class="info"><h3>{ICON["clock"]}Horaires</h3><p data-open-status class="open-line"><span class="dot"></span><span data-label></span></p>{hours_table()}</div>
</div>
</div></section>'''
contact += footer()
write("contact.html", contact)

# ---------- Pages légales ----------
def legal(slug, title, h1, body):
    html = head(title, h1 + " du site Leblanc Concept.", slug, PH+"leblanc-sanitaire-chauffage-mettet-namur.jpg").replace('<meta name="description"', '<meta name="robots" content="noindex,follow">\n<meta name="description"', 1) + header(slug)
    html += f'<main id="contenu"><section class="section"><div class="container prose"><nav class="crumbs crumbs--light" aria-label="Fil d\'Ariane"><a href="index.html">Accueil</a> › {h1}</nav><h1 class="legal-title">{h1}</h1>{body}</div></section>'
    html += footer()
    write(slug, html)

legal("mentions-legales.html", "Mentions légales | Leblanc Concept", "Mentions légales", f'''
<p>Conformément au Code de droit économique belge (livre XII, commerce électronique), voici les informations sur l'entreprise qui exploite ce site.</p>
<h2>Éditeur du site</h2>
<p><strong>Leblanc Sanitaire SRL</strong> (société à responsabilité limitée), exploitant la marque Leblanc Concept<br>
Siège social et magasin : Rue Albert 1er 112, 5640 Mettet, Belgique<br>
Numéro d'entreprise (BCE) : 0446.181.192<br>
Numéro de TVA : BE 0446.181.192<br>
Registre des personnes morales : RPM Liège, division Namur<br>
Téléphone : <a href="tel:{TEL}">{TEL_TXT}</a> · E-mail : <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2>Hébergement</h2>
<p>[À compléter lors de la mise en ligne : nom, adresse et site web de l'hébergeur.]</p>
<h2>Propriété intellectuelle</h2>
<p>Les textes, photos, logos et éléments graphiques de ce site appartiennent à Leblanc Sanitaire SRL ou sont utilisés avec l'accord de leurs auteurs. Les marques citées appartiennent à leurs propriétaires respectifs. Toute reproduction sans autorisation écrite est interdite.</p>
<h2>Prix et informations</h2>
<p>Ce site présente nos produits et services ; il ne permet pas d'acheter en ligne. Les prix, disponibilités et conditions des promotions sont confirmés en magasin ou sur devis.</p>
<h2>Règlement des litiges</h2>
<p>En cas de réclamation, contactez-nous d'abord : nous cherchons toujours une solution à l'amiable. Les consommateurs peuvent aussi s'adresser au Service de Médiation pour le Consommateur (<a href="https://mediationconsommateur.be" target="_blank" rel="noopener noreferrer">mediationconsommateur.be</a>).</p>
<h2>Droit applicable</h2>
<p>Ce site est soumis au droit belge. Voir aussi nos <a href="conditions-utilisation.html">conditions d'utilisation</a>, notre <a href="confidentialite.html">politique de confidentialité</a> et notre <a href="politique-cookies.html">politique cookies</a>.</p>''')

legal("confidentialite.html", "Politique de confidentialité | Leblanc Concept", "Politique de confidentialité", f'''
<p>Dernière mise à jour : décembre 2026.</p>
<p>Leblanc Sanitaire SRL respecte votre vie privée. Cette page explique quelles données nous traitons, pourquoi, combien de temps, et quels sont vos droits, conformément au Règlement général sur la protection des données (RGPD, règlement UE 2016/679) et à la loi belge du 30 juillet 2018.</p>

<h2>1. Responsable du traitement</h2>
<p>Leblanc Sanitaire SRL, Rue Albert 1er 112, 5640 Mettet, Belgique · BCE 0446.181.192<br>
E-mail : <a href="mailto:{MAIL}">{MAIL}</a> · Téléphone : <a href="tel:{TEL}">{TEL_TXT}</a><br>
Notre entreprise n'est pas tenue de désigner un délégué à la protection des données ; vous pouvez nous écrire directement pour toute question.</p>

<h2>2. Quelles données, pourquoi et sur quelle base légale ?</h2>
<ul>
<li><strong>Formulaire de contact</strong> : nom, e-mail, téléphone (facultatif), sujet et message. But : répondre à votre demande et, si vous le souhaitez, établir un devis. Base légale : mesures précontractuelles prises à votre demande (art. 6.1.b RGPD) et votre consentement (art. 6.1.a), que vous pouvez retirer à tout moment.</li>
<li><strong>E-mails et appels</strong> : les informations que vous nous communiquez par e-mail ou par téléphone, pour la même finalité et sur la même base. Les appels ne sont pas enregistrés.</li>
<li><strong>Journaux techniques du serveur</strong> : adresse IP, date, page demandée et navigateur, enregistrés automatiquement par l'hébergeur. But : sécurité du site et prévention des abus (limitation des envois massifs du formulaire). Base légale : notre intérêt légitime à protéger le site (art. 6.1.f).</li>
</ul>
<p>Les champs marqués d'un astérisque sont nécessaires pour vous répondre. Sans eux, nous ne pouvons pas traiter votre demande. Nous ne prenons aucune décision automatisée et ne faisons aucun profilage.</p>

<h2>3. Durée de conservation</h2>
<ul>
<li>Demandes de contact sans suite : 3 ans maximum après notre dernier échange.</li>
<li>Si vous devenez client : la durée imposée par nos obligations comptables et fiscales (7 ans pour les pièces comptables).</li>
<li>Journaux du serveur : 12 mois maximum, selon la configuration de l'hébergeur.</li>
<li>Compteur anti-spam du formulaire : adresse IP hachée (non lisible), effacée après 2 heures.</li>
</ul>

<h2>4. Destinataires</h2>
<p>Vos données ne sont jamais vendues, louées ni cédées. Elles sont accessibles uniquement :</p>
<ul>
<li>aux membres de notre équipe qui traitent votre demande ;</li>
<li>à nos sous-traitants techniques, liés par contrat et tenus à la confidentialité : l'hébergeur du site et notre fournisseur de messagerie e-mail ;</li>
<li>aux autorités, uniquement si la loi l'exige.</li>
</ul>

<h2>5. Transferts hors de l'Union européenne</h2>
<p>Nous privilégions des prestataires situés dans l'Union européenne. Si un prestataire devait traiter des données hors de l'UE, ce transfert serait encadré par une décision d'adéquation de la Commission européenne ou par des clauses contractuelles types, et cette page serait mise à jour.</p>

<h2>6. Cookies</h2>
<p>Ce site n'utilise aucun cookie ni outil de mesure d'audience, et ne charge aucun contenu de services tiers (polices, cartes, réseaux sociaux). Détails dans notre <a href="politique-cookies.html">politique cookies</a>.</p>

<h2>7. Sécurité</h2>
<p>Le site est servi en connexion chiffrée (HTTPS) et protégé par des en-têtes de sécurité qui empêchent l'exécution de scripts non autorisés. Le formulaire est protégé contre les robots et les envois massifs. L'accès aux messages reçus est limité aux personnes qui en ont besoin.</p>

<h2>8. Vos droits</h2>
<p>Vous pouvez à tout moment :</p>
<ul>
<li>accéder à vos données et en obtenir une copie ;</li>
<li>les faire rectifier ou effacer ;</li>
<li>demander la limitation de leur traitement ou vous y opposer ;</li>
<li>demander leur portabilité (les recevoir dans un format lisible par une machine) ;</li>
<li>retirer votre consentement, sans effet sur les traitements déjà effectués.</li>
</ul>
<p>Écrivez-nous à <a href="mailto:{MAIL}">{MAIL}</a>. Nous répondons dans un délai d'un mois. Nous pourrons vous demander de prouver votre identité si nous avons un doute raisonnable.</p>

<h2>9. Réclamation</h2>
<p>Si vous estimez que vos droits ne sont pas respectés, vous pouvez introduire une plainte auprès de l'Autorité de protection des données : Rue de la Presse 35, 1000 Bruxelles · <a href="https://www.autoriteprotectiondonnees.be" target="_blank" rel="noopener noreferrer">autoriteprotectiondonnees.be</a>.</p>

<h2>10. Mineurs</h2>
<p>Ce site s'adresse aux adultes. Nous ne collectons pas sciemment de données concernant des enfants de moins de 13 ans.</p>

<h2>11. Modifications</h2>
<p>Nous pouvons mettre à jour cette politique, par exemple si nous changeons d'hébergeur ou de système de formulaire. La date en haut de page indique la dernière version.</p>''')

legal("conditions-utilisation.html", "Conditions d'utilisation | Leblanc Concept", "Conditions d'utilisation", f'''
<p>Dernière mise à jour : décembre 2026. En utilisant ce site, vous acceptez les conditions ci-dessous.</p>
<h2>1. Objet du site</h2>
<p>Ce site présente l'entreprise Leblanc Sanitaire SRL (Leblanc Concept), ses produits, ses services et ses coordonnées. Il ne permet pas de commander ou de payer en ligne.</p>
<h2>2. Exactitude des informations</h2>
<p>Nous veillons à publier des informations exactes et à jour. Les photos ne sont pas contractuelles et les gammes présentées peuvent évoluer. Seuls un devis ou une confirmation en magasin engagent l'entreprise.</p>
<h2>3. Utilisation du site</h2>
<p>Vous vous engagez à utiliser le site de manière normale et loyale : ne pas tenter d'en perturber le fonctionnement, ne pas envoyer de messages abusifs ou publicitaires par le formulaire de contact, ne pas copier son contenu à des fins commerciales.</p>
<h2>4. Formulaire de contact</h2>
<p>Les informations que vous envoyez doivent être exactes. Elles sont traitées comme décrit dans notre <a href="confidentialite.html">politique de confidentialité</a>. L'envoi d'un message ne constitue pas une commande.</p>
<h2>5. Propriété intellectuelle</h2>
<p>Tous les éléments du site (textes, photos, logo, mise en page) sont protégés. Toute reproduction, même partielle, nécessite notre accord écrit.</p>
<h2>6. Liens externes</h2>
<p>Le site contient des liens vers d'autres sites (par exemple Google Maps). Nous ne contrôlons pas leur contenu et déclinons toute responsabilité à leur sujet.</p>
<h2>7. Responsabilité</h2>
<p>Nous mettons tout en œuvre pour que le site soit accessible, sans pouvoir garantir l'absence d'interruptions ou d'erreurs. Notre responsabilité ne peut être engagée pour un dommage indirect lié à l'utilisation du site, dans les limites permises par la loi.</p>
<h2>8. Modification des conditions</h2>
<p>Nous pouvons adapter ces conditions à tout moment. La version publiée sur le site est celle qui s'applique.</p>
<h2>9. Droit applicable</h2>
<p>Ces conditions sont soumises au droit belge. En cas de litige, et à défaut d'accord amiable, les tribunaux de l'arrondissement judiciaire de Namur sont compétents, sans préjudice des règles protectrices du consommateur.</p>''')

legal("politique-cookies.html", "Politique cookies | Leblanc Concept", "Politique cookies", f'''
<p>Dernière mise à jour : décembre 2026.</p>
<h2>En bref</h2>
<p><strong>Ce site n'utilise aucun cookie</strong> : ni cookie publicitaire, ni cookie de mesure d'audience (pas de Google Analytics), ni cookie de réseau social. C'est pour cela qu'aucun bandeau ne vous demande votre consentement : la loi belge (article 10/2 de la loi du 30 juillet 2018 et la directive ePrivacy) ne l'impose que lorsqu'un site dépose des cookies non indispensables.</p>
<h2>Qu'est-ce qu'un cookie ?</h2>
<p>Un cookie est un petit fichier qu'un site enregistre dans votre navigateur pour mémoriser des informations sur votre visite.</p>
<h2>Polices et contenus externes</h2>
<p>Les polices de caractères et les images sont hébergées sur notre propre serveur. Aucune donnée n'est donc transmise à Google Fonts ou à un autre service lors de votre visite. Nous n'intégrons pas de carte Google Maps dans nos pages : le lien « Itinéraire » ouvre Google Maps dans un nouvel onglet, où s'appliquent les règles de Google.</p>
<h2>Si cela change</h2>
<p>Si nous ajoutons un jour un outil qui dépose des cookies (statistiques, vidéo, carte intégrée…), nous mettrons cette page à jour et nous vous demanderons votre accord avant tout dépôt de cookie non indispensable, avec la possibilité de refuser aussi facilement que d'accepter.</p>
<h2>Gérer les cookies dans votre navigateur</h2>
<p>Vous pouvez à tout moment supprimer ou bloquer les cookies dans les réglages de votre navigateur (Chrome, Safari, Firefox, Edge…).</p>
<h2>Contact</h2>
<p>Pour toute question : <a href="mailto:{MAIL}">{MAIL}</a>. Voir aussi notre <a href="confidentialite.html">politique de confidentialité</a>.</p>''')

# ---------- Fichiers SEO ----------
urls = ["index.html"] + [s for s,_,_,_ in SERVICES] + ["contact.html"]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}/{'' if u=='index.html' else u}</loc></url>\n" for u in urls) + "</urlset>\n"
write("sitemap.xml", sm)
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
print("ok", len(urls)+2, "pages")
