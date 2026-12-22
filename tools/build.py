#!/usr/bin/env python3
"""Génère le site commercial de Nhill (français à la racine, anglais dans en/).

    python3 tools/build.py

Les pages légales reprennent le texte du site du dépôt Nhill (website/src/pages), adapté
à un site statique publié avec GitHub Pages (pas de formulaire). Le chemin de ce dépôt se
donne avec NHILL_REPO (par défaut ../nhill).
"""
import html, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = Path(os.environ.get("NHILL_REPO", ROOT.parent / "nhill"))
SRC = REPO / "website" / "src" / "pages"

MAIL = "info@nhill.online"
SUPPORT = "support@nhill.online"

def mailto(subject, addr=MAIL):
    from urllib.parse import quote
    return f"mailto:{addr}?subject={quote(subject)}"

# ------------------------------------------------------------------ pages et chemins
PAGES = ["accueil", "fonctions", "tarifs", "essai", "faq", "contact", "mentions", "confidentialite", "conditions"]
FILES = {
    "fr": {"accueil": "index.html", "fonctions": "fonctionnalites.html", "tarifs": "tarifs.html",
           "essai": "essai-gratuit.html", "faq": "faq.html", "contact": "contact.html",
           "mentions": "mentions-legales.html", "confidentialite": "confidentialite.html",
           "conditions": "conditions.html"},
    "en": {"accueil": "index.html", "fonctions": "features.html", "tarifs": "pricing.html",
           "essai": "free-trial.html", "faq": "faq.html", "contact": "contact.html",
           "mentions": "legal-notice.html", "confidentialite": "privacy.html", "conditions": "terms.html"},
}
NAV = ["fonctions", "tarifs", "essai", "contact"]

T = {
    "fr": {
        "nav": {"fonctions": "Fonctionnalités", "tarifs": "Tarifs", "essai": "Essai gratuit", "faq": "Questions", "contact": "Contact",
                "mentions": "Mentions légales", "confidentialite": "Confidentialité", "conditions": "Conditions d'utilisation", "accueil": "Accueil"},
        "demo": "Demander une démonstration", "demo_subject": "Demande de démonstration Nhill",
        "trial": "Demander l'essai gratuit", "trial_subject": "Demande d'essai gratuit Nhill",
        "skip": "Aller au contenu", "menu": "Menu", "home_aria": "Nhill, page d'accueil",
        "lang_label": "English", "lang_short": "EN", "lang_aria": "Read this page in English",
        "f_produit": "Produit", "f_entreprise": "Nhill Solution", "f_legal": "Informations",
        "f_place": "Kinshasa, République démocratique du Congo",
        "reed": "Nhill, un projet de REED",
        "reed_sub": "structure d'innovation et de développement technologique",
        "reed_note": "Nhill est un projet de REED, structure d'innovation et de développement technologique. Nhill Solution est le nom commercial de Nhill.",
        "f_note": "Nhill est un logiciel de gestion commerciale et de caisse. Pour la facture normalisée, il fonctionne avec votre dispositif électronique fiscal (DEF) : il reprend ses éléments de sécurité et le code QR sur vos documents.",
        "f_shots": "Les captures d'écran montrent l'application, version 3.1.0.",
        "final_title": "Voyons Nhill sur vos produits",
        "final_text": "45 minutes en visioconférence, avec votre catalogue. Vous décidez ensuite si l'essai de 30 jours vous intéresse.",
        "final_mail": "ou écrivez à",
        "caption_real": "Nhill 3.1.0.",
    },
    "en": {
        "nav": {"fonctions": "Features", "tarifs": "Pricing", "essai": "Free trial", "faq": "FAQ", "contact": "Contact",
                "mentions": "Legal notice", "confidentialite": "Privacy", "conditions": "Terms of use", "accueil": "Home"},
        "demo": "Book a demo", "demo_subject": "Nhill demo request",
        "trial": "Request the free trial", "trial_subject": "Nhill free trial request",
        "skip": "Skip to content", "menu": "Menu", "home_aria": "Nhill, home page",
        "lang_label": "Français", "lang_short": "FR", "lang_aria": "Lire cette page en français",
        "f_produit": "Product", "f_entreprise": "Nhill Solution", "f_legal": "Information",
        "f_place": "Kinshasa, Democratic Republic of the Congo",
        "reed": "Nhill, a REED project",
        "reed_sub": "innovation and technology development structure",
        "reed_note": "Nhill is a project of REED, an innovation and technology development structure. Nhill Solution is the trade name of Nhill.",
        "f_note": "Nhill is business management and point-of-sale software. For standardised invoices, it works with your electronic fiscal device (DEF): it carries its security elements and QR code onto your documents.",
        "f_shots": "Screenshots show the application, version 3.1.0, French interface.",
        "final_title": "See Nhill with your own products",
        "final_text": "45 minutes by video call, with your catalogue. You then decide whether the 30-day trial is for you.",
        "final_mail": "or write to",
        "caption_real": "Nhill 3.1.0, French interface.",
    },
}

CHECK = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M4 10.5l4 4 8-9"/></svg>'
DASH = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 10h10"/></svg>'

ICONS = {
    "caisse": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M7 20h10M12 16v4"/>',
    "factures": '<path d="M6 3h9l3 3v15H6z"/><path d="M9 10h6M9 14h6M9 18h3"/>',
    "stock": '<path d="M3 8l9-5 9 5v8l-9 5-9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "rapports": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "equipe": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17.5" cy="9" r="2.4"/><path d="M16 14.2c3 .1 5 2.4 5 5.8"/>',
    "appareils": '<rect x="2" y="4" width="14" height="10" rx="1.5"/><path d="M5 18h8"/><rect x="17" y="8" width="5" height="11" rx="1.2"/>',
    "devises": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 4 5.6 4 9s-1.4 6.5-4 9c-2.6-2.5-4-5.6-4-9s1.4-6.5 4-9z"/>',
}
def icon(k):
    return f'<div class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">{ICONS[k]}</svg></div>'

# ------------------------------------------------------------------ gabarit
def page(lang, key, title, description, body, final=True):
    t = T[lang]
    pre = "" if lang == "fr" else "../"
    other = "en" if lang == "fr" else "fr"
    other_href = (("en/" if lang == "fr" else "../") + FILES[other][key])
    def link(k): return FILES[lang][k]
    nav = "\n".join(
        f'      <a href="{link(k)}"{" aria-current=\"page\"" if k == key else ""}>{t["nav"][k]}</a>' for k in NAV)
    final_html = ""
    if final:
        final_html = f'''
<section class="final" aria-labelledby="t-final">
  <div class="wrap">
    <div>
      <h2 id="t-final">{t["final_title"]}</h2>
      <p>{t["final_text"]}</p>
    </div>
    <div>
      <div class="actions">
        <a class="btn btn-plein" href="{mailto(t["demo_subject"])}">{t["demo"]}</a>
        <a class="btn btn-ligne" href="{mailto(t["trial_subject"])}">{t["trial"]}</a>
      </div>
      <p class="mail">{t["final_mail"]} <a href="mailto:{MAIL}">{MAIL}</a></p>
    </div>
  </div>
</section>'''
    foot_prod = "".join(f'<li><a href="{link(k)}">{t["nav"][k]}</a></li>' for k in ["fonctions", "tarifs", "essai", "faq"])
    foot_legal = "".join(f'<li><a href="{link(k)}">{t["nav"][k]}</a></li>' for k in ["mentions", "confidentialite", "conditions"])
    full_title = title if key == "accueil" else f"{title} — Nhill"
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="{pre}assets/img/business-tableau-de-bord.webp">
<meta property="og:locale" content="{"fr_FR" if lang == "fr" else "en_GB"}">
<meta name="theme-color" content="#173F5F">
<link rel="alternate" hreflang="{other}" href="{other_href}">
<link rel="icon" href="{pre}assets/img/nhill-mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{pre}assets/site.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<a class="skip" href="#contenu">{t["skip"]}</a>
<header class="top">
  <div class="wrap">
    <a class="logo" href="{link("accueil")}" aria-label="{t["home_aria"]}"><img src="{pre}assets/img/nhill-logo.svg" alt="Nhill" width="70" height="34"></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav-principale">{t["menu"]}</button>
    <nav id="nav-principale" aria-label="{"Navigation principale" if lang == "fr" else "Main navigation"}">
{nav}
    </nav>
    <a class="langue" href="{other_href}" hreflang="{other}" lang="{other}" aria-label="{t["lang_aria"]}">{t["lang_short"]}</a>
    <a class="btn btn-plein btn-sm cta-haut" href="{mailto(t["demo_subject"])}">{t["demo"]}</a>
  </div>
</header>
<main id="contenu">
{body}
</main>{final_html}
<footer>
  <div class="wrap">
    <div class="colonnes">
      <div><img src="{pre}assets/img/nhill-logo-reverse.svg" alt="Nhill" width="62" height="30"><p>{t["f_place"]}</p><p class="reed"><img src="{pre}assets/img/reed-mark-blanc.svg" alt="" width="17" height="28"><span><b>{t["reed"]}</b><br>{t["reed_sub"]}</span></p></div>
      <div><h3>{t["f_produit"]}</h3><ul>{foot_prod}</ul></div>
      <div><h3>{t["nav"]["contact"]}</h3><ul><li><a href="mailto:{MAIL}">{MAIL}</a></li><li><a href="mailto:{SUPPORT}">{SUPPORT}</a></li><li><a href="{link("contact")}">{t["nav"]["contact"]}</a></li></ul></div>
      <div><h3>{t["f_legal"]}</h3><ul>{foot_legal}</ul></div>
    </div>
    <div class="bas">
      <p>{t["reed_note"]}</p>
      <p>{t["f_note"]}</p>
      <p>{t["f_shots"]}</p>
    </div>
  </div>
</footer>
<script src="{pre}assets/site.js"></script>
</body>
</html>
'''

def head(lang, eyebrow, title, intro, extra=""):
    eb = f'<p class="sur">{eyebrow}</p>' if eyebrow else ""
    it = f'<p class="chapo">{intro}</p>' if intro else ""
    return f'''<section class="tete-page">
  <div class="wrap">
    {eb}
    <h1>{title}</h1>
    {it}{extra}
  </div>
</section>'''

def shot(src, alt, lang, pre, caption=True, cls="ecran"):
    cap = f'<figcaption>{T[lang]["caption_real"]}</figcaption>' if caption else ""
    return f'<figure><div class="{cls}"><img src="{pre}assets/img/{src}" alt="{html.escape(alt)}" width="1280" height="707" loading="lazy"></div>{cap}</figure>'

def ticket(lang):
    if lang == "fr":
        lab = dict(tk="TICKET DE CAISSE", date="Date d'émission", caisse="Caisse", op="Opérateur", ht="Total HT", grp="Groupe B — 16 %",
                   ttc="Total TTC", esp="Espèces", rendu="Monnaie rendue", dgi="Éléments de sécurité DGI", nid="NID", cpt="Compteurs",
                   words="Arrêté à la somme de : vingt et un mille quatre cent soixante francs congolais", merci="Merci de votre visite.",
                   qr="Code QR d'exemple, non fiscal", aria="Exemple de ticket de caisse émis par Nhill POS",
                   cap="Exemple de ticket 58 mm généré par Nhill 3.1.0, avec des valeurs d'exemple.")
    else:
        lab = dict(tk="TICKET DE CAISSE", date="Date d'émission", caisse="Caisse", op="Opérateur", ht="Total HT", grp="Groupe B — 16 %",
                   ttc="Total TTC", esp="Espèces", rendu="Monnaie rendue", dgi="Éléments de sécurité DGI", nid="NID", cpt="Compteurs",
                   words="Arrêté à la somme de : vingt et un mille quatre cent soixante francs congolais", merci="Merci de votre visite.",
                   qr="Example QR code, not fiscal", aria="Example receipt issued by Nhill POS (French)",
                   cap="Example 58 mm receipt generated by Nhill 3.1.0, in French, with sample values.")
    pre = "" if lang == "fr" else "../"
    return f'''<div class="caisse" role="img" aria-label="{lab["aria"]}">
      <div class="bouche" aria-hidden="true"></div>
      <div class="ticket" lang="fr" aria-hidden="true">
        <div class="t-c t-b">EXEMPLE — Quincaillerie Démo</div>
        <div class="t-c">Avenue du Commerce 12, Gombe<br>Kinshasa</div>
        <hr class="t-sep">
        <div class="t-l"><span class="t-b">{lab["tk"]}</span><span>TK-2026-000001</span></div>
        <div class="t-l"><span>{lab["date"]}</span><span>10/12/2026 14:28</span></div>
        <div class="t-l"><span>{lab["caisse"]}</span><span>C1 · Session 1</span></div>
        <div class="t-l"><span>{lab["op"]}</span><span>Propriétaire Test</span></div>
        <hr class="t-sep">
        <div>Produit CIM-50</div>
        <div class="t-l"><span>&nbsp;1 u. × 18 500,00 · B · 16 %</span><span>18 500,00</span></div>
        <hr class="t-sep">
        <div class="t-l"><span>{lab["ht"]}</span><span>18 500,00</span></div>
        <div class="t-l"><span>{lab["grp"]}</span><span>2 960,00</span></div>
        <div class="t-l t-tot"><span>{lab["ttc"]}</span><span>21 460,00 CDF</span></div>
        <div class="t-l"><span>{lab["esp"]}</span><span>21 460,00</span></div>
        <div class="t-l"><span>{lab["rendu"]}</span><span>3 540,00</span></div>
        <div class="t-dgi">
          <div class="titre">{lab["dgi"]}</div>
          <div class="corps">
            <div>Code DEF/DGI :<br>EXEM-PLEX-XXXX-XXXX<br>{lab["nid"]} : EXEMPLE-NID-1<br>{lab["cpt"]} : 1/1 FV<br>ISF : EXEMPLE-ISF</div>
            <img src="{pre}assets/img/qr-exemple.svg" alt="" width="64" height="64">
          </div>
        </div>
        <div class="t-note">{lab["words"]}</div>
        <div class="t-c" style="margin-top:8px">{lab["merci"]}</div>
      </div>
      <p class="etiquette-exemple">{lab["cap"]}</p>
    </div>'''

# ------------------------------------------------------------------ formules (tarifs)
# Grille de l'étude « 16-etude-financiere-abonnements » (zone A), validée par le propriétaire
# du produit le 10/12/2026 pour publication : 9 / 25 / 59 $ par mois, annuel = 10 mois.
PLANS = [
    {"code": "solo", "users": "1", "registers": "1", "warehouses": "1", "multi": False, "month": 9, "year": 90},
    {"code": "commerce", "users": "5", "registers": "2", "warehouses": "1", "multi": False, "month": 25, "year": 250, "featured": True},
    {"code": "pme", "users": "15", "registers": "5", "warehouses": "3", "multi": True, "month": 59, "year": 590},
    {"code": "mesure", "users": "15+", "registers": None, "warehouses": None, "multi": True, "month": None, "year": None},
]
PLAN_TXT = {
    "fr": {
        "solo": ("Solo", "Indépendants et solopreneurs : vous vendez et facturez seul."),
        "commerce": ("Commerce", "Boutiques et petites équipes, avec une ou deux caisses."),
        "pme": ("PME", "Entreprises à plusieurs sites, plusieurs dépôts et caisses."),
        "mesure": ("Sur mesure", "Au-delà de 15 utilisateurs, 5 caisses ou 3 dépôts."),
    },
    "en": {
        "solo": ("Solo", "Freelancers and sole traders: you sell and invoice on your own."),
        "commerce": ("Retail", "Shops and small teams, with one or two tills."),
        "pme": ("SME", "Businesses with several sites, warehouses and tills."),
        "mesure": ("Custom", "Beyond 15 users, 5 tills or 3 warehouses."),
    },
}

def plan_cards(lang):
    fr = lang == "fr"
    out = []
    for p in PLANS:
        name, who = PLAN_TXT[lang][p["code"]]
        if p["users"] == "1":
            nb = f'<b>1</b><span>{"utilisateur" if fr else "user"}</span>'
        elif p["users"] == "15+":
            nb = f'<b>15+</b><span>{"utilisateurs" if fr else "users"}</span>'
        else:
            nb = f'<b>{p["users"]}</b><span>{"utilisateurs" if fr else "users"}</span>'
        if p["month"] is not None:
            per_m = "/ mois" if fr else "/ month"
            per_y = "/ an" if fr else "/ year"
            prix = f'''<div class="prix">
            <div data-mensuel><div class="montant">{p["month"]} $ <small>{per_m}</small></div><p class="detail">{"ou " + str(p["year"]) + " $ par an, 2 mois offerts" if fr else "or $" + str(p["year"]) + " a year, 2 months free"}</p></div>
            <div data-annuel><div class="montant">{p["year"]} $ <small>{per_y}</small></div><p class="detail">{"soit 10 mois payés sur 12" if fr else "that is 10 months paid out of 12"}</p></div>
          </div>'''
            cta = f'<a class="btn {"btn-plein" if p.get("featured") else "btn-ligne"}" href="{mailto(("Formule " if fr else "Plan ") + name + (" : demande d’essai gratuit" if fr else ": free trial request"))}">{"Commencer par l'essai gratuit" if fr else "Start with the free trial"}</a>'
        else:
            prix = f'<div class="prix"><div class="devis">{"Sur devis" if fr else "On quotation"}</div><p class="detail">{"Une proposition écrite selon vos sites, vos caisses et votre équipe." if fr else "A written proposal based on your sites, tills and team."}</p></div>'
            cta = f'<a class="btn btn-ligne" href="{mailto("Formule sur mesure Nhill" if fr else "Nhill custom plan")}">{"Demander une proposition" if fr else "Ask for a proposal"}</a>'
        lim = lambda v: v if v else ("sur devis" if fr else "on quotation")
        limites = f'''<ul class="limites">
            <li><span>{"Utilisateurs" if fr else "Users"}</span><b>{"plus de 15" if (p["users"] == "15+" and fr) else ("over 15" if p["users"] == "15+" else p["users"])}</b></li>
            <li><span>{"Caisses Nhill POS" if fr else "Nhill POS tills"}</span><b>{lim(p["registers"])}</b></li>
            <li><span>{"Dépôts" if fr else "Warehouses"}</span><b>{lim(p["warehouses"])}</b></li>
          </ul>'''
        badge = f'<span class="badge">{"Pour les commerces avec vendeurs" if fr else "For businesses with sellers"}</span>' if p.get("featured") else ""
        out.append(f'''<article class="formule{" repere" if p.get("featured") else ""}">
          {badge}
          <div class="nb">{nb}</div>
          <h3>{name}</h3>
          <p class="pour">{who}</p>
          {prix}
          {limites}
          {cta}
        </article>''')
    return "\n        ".join(out)

def comparatif(lang):
    fr = lang == "fr"
    names = [PLAN_TXT[lang][p["code"]][0] for p in PLANS]
    yes = f'<span class="oui">{CHECK}<span class="sr">{"inclus" if fr else "included"}</span></span>'
    no = f'<span class="non">{DASH}<span class="sr">{"non inclus" if fr else "not included"}</span></span>'
    q = "sur devis" if fr else "on quotation"
    rows_limits = [
        ("Utilisateurs" if fr else "Users", "Membres actifs et invitations en attente" if fr else "Active members and pending invitations", ["1", "5", "15", "plus de 15" if fr else "over 15"]),
        ("Caisses Nhill POS" if fr else "Nhill POS tills", "Caisses actives" if fr else "Active tills", ["1", "2", "5", q]),
        ("Dépôts" if fr else "Warehouses", "Dépôt principal compris" if fr else "Main warehouse included", ["1", "1", "3", q]),
    ]
    feats = [
        ("Factures et avoirs" if fr else "Invoices and credit notes", "", [1, 1, 1, 1]),
        ("Devis et bons de commande" if fr else "Quotes and sales orders", "", [1, 1, 1, 1]),
        ("Caisse Nhill POS" if fr else "Nhill POS till", "Sessions, tickets, retours, rapports X et Z" if fr else "Sessions, receipts, returns, X and Z reports", [1, 1, 1, 1]),
        ("Achats fournisseurs" if fr else "Supplier purchases", "", [1, 1, 1, 1]),
        ("Dépenses et justificatifs" if fr else "Expenses and receipts", "", [1, 1, 1, 1]),
        ("Documents en plusieurs devises" if fr else "Documents in several currencies", "36 devises" if fr else "36 currencies", [1, 1, 1, 1]),
        ("Import du catalogue (CSV)" if fr else "Catalogue import (CSV)", "", [1, 1, 1, 1]),
        ("Rapports d'analyse" if fr else "Analysis reports", "Ventes par produit et marge, activité par employé" if fr else "Sales per product and margin, activity per employee", [1, 1, 1, 1]),
        ("Plusieurs dépôts et transferts" if fr else "Several warehouses and transfers", "Stock par dépôt, transferts entre dépôts" if fr else "Stock per warehouse, transfers between warehouses", [0, 0, 1, 1]),
    ]
    def r(label, sub, cells):
        s = f"<small>{sub}</small>" if sub else ""
        return f'<tr><th scope="row">{label}{s}</th>' + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
    body = f'<tr class="groupe"><th colspan="5" scope="colgroup">{"Selon le nombre de personnes et de sites" if fr else "By number of people and sites"}</th></tr>'
    body += "".join(r(a, b, c) for a, b, c in rows_limits)
    body += f'<tr class="groupe"><th colspan="5" scope="colgroup">{"Fonctions" if fr else "Features"}</th></tr>'
    body += "".join(r(a, b, [yes if x else no for x in c]) for a, b, c in feats)
    th = "".join(f'<th scope="col">{n}</th>' for n in names)
    return f'''<div class="tableau-defile"><table class="comparatif">
      <caption class="sr">{"Comparaison des formules" if fr else "Plan comparison"}</caption>
      <thead><tr><th scope="col"><span class="sr">{"Fonction" if fr else "Feature"}</span></th>{th}</tr></thead>
      <tbody>{body}</tbody>
    </table></div>'''

# ------------------------------------------------------------------ contenus
def film(lang):
    """La vidéo de l'accueil. Une affiche en texte la couvre ; rien n'est chargé avant que le visiteur la lance."""
    fr = lang == "fr"; v = ("" if fr else "../") + "assets/video/"
    sous_titres = "" if fr else f'''
        <track kind="subtitles" src="{v}sous-titres-en.vtt" srclang="en" label="English" default>'''
    hauteurs = [4, 4, 4, 5, 6, 8, 7, 9, 8, 7, 12, 9, 13, 10, 14, 17, 18, 17, 14, 10, 18, 13, 17, 9, 8, 7, 9, 8, 7, 6, 5, 5, 4, 4, 4]
    onde = "".join(f"M{6 + 12 * i} {20 - h}v{2 * h}" for i, h in enumerate(hauteurs))
    return f'''<section class="film" aria-labelledby="t-film">
  <div class="wrap">
    <div>
      <h2 id="t-film">{"Il manque 5&nbsp;000 francs, et personne ne sait pourquoi." if fr else "5,000 francs are missing, and nobody knows why."}</h2>
      <p>{"En moins d'une minute, voyez comment Nhill retrouve l'erreur et protège la confiance entre une patronne et son caissier." if fr else "In under a minute, see how Nhill finds the error and protects the trust between an owner and her cashier."}</p>
    </div>
    <div class="ecran">
      <video controls playsinline preload="none" width="1280" height="720" aria-label="{"Vidéo : Nhill, la caisse qui parle" if fr else "Film: Nhill, the till that talks"}">
        <source src="{v}nhill-la-caisse-qui-parle-voix.mp4" type="video/mp4">{sous_titres}
        <a href="{v}nhill-la-caisse-qui-parle-voix.mp4">{"Télécharger la vidéo" if fr else "Download the film"}</a>
      </video>
      <button type="button" class="affiche" hidden>
        <span class="accroche">{"Et si votre caisse <b>parlait&nbsp;?</b>" if fr else "What if your till <b>could talk?</b>"}</span>
        <svg class="onde" viewBox="0 0 420 40" aria-hidden="true"><path d="{onde}" fill="none" stroke="currentColor" stroke-width="4.5" stroke-linecap="round"/></svg>
        <span class="lancer"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z" fill="currentColor"/></svg>{"Lire la vidéo" if fr else "Play the film"}</span>
      </button>
    </div>
  </div>
</section>'''

def accueil(lang):
    fr = lang == "fr"; t = T[lang]; pre = "" if fr else "../"
    L = FILES[lang]
    if fr:
        moments = [
            ("Le soir, le cahier de caisse ne tombe pas juste, et personne ne sait d'où vient la différence.",
             "Chaque vente porte le nom du caissier. À la clôture, Nhill calcule les espèces attendues et enregistre l'écart : vous savez quelle session, quel jour, quelle personne."),
            ("La rupture de stock se découvre devant le client.",
             "Le stock bouge avec chaque vente et chaque achat reçu. Une alerte signale les produits qui passent sous leur seuil, dépôt par dépôt."),
            ("Les crédits clients se suivent de mémoire ou dans un carnet.",
             "Chaque facture garde son solde. Vous voyez ce que chaque client vous doit, dans la devise de sa facture, et les paiements partiels se rattachent à la bonne facture."),
            ("Impossible de s'absenter sans perdre le fil du magasin.",
             "Vous suivez tout à distance : tableau de bord, ventes par employé et journal d'activité, depuis votre ordinateur ou votre téléphone Android."),
        ]
        sans, avec = "Sans Nhill", "Avec Nhill"
    else:
        moments = [
            ("In the evening, the cash book does not add up, and nobody knows where the difference comes from.",
             "Every sale carries the cashier's name. At closing, Nhill works out the expected cash and records the difference: you know which session, which day, which person."),
            ("You find out an item is out of stock in front of the customer.",
             "Stock moves with every sale and every purchase received. An alert flags products that fall below their threshold, warehouse by warehouse."),
            ("Customer credit is tracked from memory or in a notebook.",
             "Every invoice keeps its balance. You see what each customer owes you, in the invoice currency, and part payments are matched to the right invoice."),
            ("You cannot step away without losing track of the shop.",
             "You follow everything remotely: dashboard, sales per employee and activity log, from your computer or your Android phone."),
        ]
        sans, avec = "Without Nhill", "With Nhill"
    mom = "\n      ".join(
        f'<article class="moment apparait"><p class="avant"><span class="lbl">{sans}</span>{a}</p><p class="avec"><span class="lbl">{avec}</span>{b}</p></article>'
        for a, b in moments)
    teaser = "".join(
        f'<a class="fonction" href="{L["tarifs"]}"><div class="nb" style="display:flex;align-items:baseline;gap:8px"><b style="font-size:40px;line-height:1;font-weight:600;color:var(--nuit)">{p["users"]}</b><span style="color:var(--ardoise);font-size:15px">{("utilisateur" if p["users"]=="1" else "utilisateurs") if fr else ("user" if p["users"]=="1" else "users")}</span></div><h3 style="margin-top:14px">{PLAN_TXT[lang][p["code"]][0]}</h3><p>{(str(p["month"]) + " $ par mois" if fr else "$" + str(p["month"]) + " a month") if p["month"] else ("Sur devis" if fr else "On quotation")}</p></a>'
        for p in PLANS)
    body = f'''<section class="hero" aria-labelledby="titre">
  <div class="wrap">
    <div>
      <p class="sur">{"Gestion commerciale et caisse · Kinshasa" if fr else "Business management and till · Kinshasa"}</p>
      <h1 id="titre">{"Vos ventes, votre stock et votre caisse, <span class=\"accent\">au clair.</span>" if fr else "Your sales, your stock and your till, <span class=\"accent\">crystal clear.</span>"}</h1>
      <p class="chapo">{"Nhill est le logiciel de gestion et de caisse des commerces qui tournent sans leur propriétaire au comptoir : dépôts, pharmacies, quincailleries, boutiques à plusieurs points de vente et PME. Chaque soir, sur votre téléphone, vous voyez ce que chaque caisse et chaque dépôt ont vendu, encaissé et gardé en stock, et qui a encaissé quoi." if fr else "Nhill is the management and till software for businesses that run without their owner at the counter: depots, pharmacies, hardware stores, shops with several outlets and SMEs. Every evening, on your phone, you see what each till and each depot sold, collected and kept in stock, and who rang up what."}</p>
      <div class="actions">
        <a class="btn btn-plein" href="{mailto(t["demo_subject"])}">{t["demo"]}</a>
        <a class="btn btn-ligne" href="{L["tarifs"]}">{"Voir les tarifs" if fr else "See pricing"}</a>
      </div>
      <p class="precis">{"<strong>Démonstration de 45 minutes</strong> sur vos propres produits. <strong>Essai « Caisse au clair » de 30 jours</strong>, gratuit : nous saisissons votre stock, formons vos vendeurs et vous remettons un bilan écrit des écarts de caisse et de stock." if fr else "<strong>45-minute demo</strong> on your own products. <strong>\u201cClear till\u201d 30-day trial</strong>, free: we enter your stock, train your sellers and hand you a written report of cash and stock gaps."}</p>
      <ul class="plateformes" aria-label="{"Appareils et langues" if fr else "Devices and languages"}">
        <li>Windows 10 {"et" if fr else "and"} 11</li><li>Linux</li><li>Android 7 {"et plus" if fr else "and later"}</li><li>{"Français et anglais" if fr else "English and French"}</li><li>36 {"devises" if fr else "currencies"}</li>
      </ul>
    </div>
    {ticket(lang)}
  </div>
</section>

{film(lang)}

<section class="bloc bloc-brume" aria-labelledby="t-moments">
  <div class="wrap">
    <div class="tete apparait">
      <h2 id="t-moments">{"Ce que Nhill change dans votre journée" if fr else "What Nhill changes in your day"}</h2>
      <p>{"Quatre moments que connaissent toutes les petites entreprises, et ce qui se passe avec Nhill." if fr else "Four moments every small business knows, and what happens with Nhill."}</p>
    </div>
    <div class="moments">
      {mom}
    </div>
  </div>
</section>

<section class="bloc" aria-labelledby="t-apps">
  <div class="wrap">
    <div class="tete apparait">
      <h2 id="t-apps">{"Deux applications, un seul compte" if fr else "Two applications, one account"}</h2>
      <p>{"La caisse au comptoir, la gestion au bureau ou en déplacement. Les deux partagent les mêmes produits, les mêmes clients, le même stock et les mêmes modèles de documents." if fr else "The till at the counter, management at the office or on the move. Both share the same products, customers, stock and document templates."}</p>
    </div>
    <div class="app apparait">
      <div class="texte">
        <div class="nom"><img src="{pre}assets/img/nhill-icon-business.svg" alt="" width="40" height="40"><div><h3>Nhill Business</h3><span>Windows · Linux · Android</span></div></div>
        <p>{"Pour gérer : au bureau, au dépôt ou en déplacement." if fr else "To manage: at the office, the warehouse or on the move."}</p>
        <ul class="liste">
          {"".join(f"<li>{x}</li>" for x in (["Devis, commandes, factures et avoirs en PDF, à votre nom", "Clients, fournisseurs et ce que chacun vous doit", "Stock par dépôt, achats, dépenses avec justificatifs", "Rapports en PDF et CSV, journal d'activité non modifiable"] if fr else ["Quotes, orders, invoices and credit notes as PDF, in your name", "Customers, suppliers and what each one owes you", "Stock per warehouse, purchases, expenses with receipts", "Reports as PDF and CSV, tamper-proof activity log"]))}
        </ul>
      </div>
      <figure class="ecran-duo">
        <div class="ecran"><img src="{pre}assets/img/business-tableau-de-bord.webp" alt="{"Tableau de bord de Nhill Business" if fr else "Nhill Business dashboard"}" width="1280" height="707" loading="lazy"></div>
        <div class="tel"><img src="{pre}assets/img/telephone-tableau-de-bord.webp" alt="{"Le même tableau de bord au format téléphone" if fr else "The same dashboard on a phone-sized screen"}" width="390" height="844" loading="lazy"></div>
        <figcaption>{t["caption_real"]}</figcaption>
      </figure>
    </div>
    <div class="app inverse apparait">
      <div class="texte">
        <div class="nom"><img src="{pre}assets/img/nhill-icon-pos.svg" alt="" width="40" height="40"><div><h3>Nhill POS</h3><span>Windows 10 {"et" if fr else "and"} 11 · Linux</span></div></div>
        <p>{"Pour vendre vite, au comptoir." if fr else "To sell fast, at the counter."}</p>
        <ul class="liste">
          {"".join(f"<li>{x}</li>" for x in (["Vente au toucher ou au lecteur de codes-barres, monnaie à rendre calculée", "Espèces, carte, Mobile Money, virement et chèque sur une même vente", "Ticket 58 ou 80 mm, ou facture A4 au nom du client", "Clôture à l'aveugle : Nhill calcule l'écart et le garde dans le rapport Z"] if fr else ["Sales by touch or barcode scanner, change worked out for you", "Cash, card, Mobile Money, transfer and cheque on one sale", "58 or 80 mm receipt, or an A4 invoice in the customer's name", "Blind closing: Nhill works out the difference and keeps it in the Z report"]))}
        </ul>
      </div>
      {shot("pos-panier.webp", "Écran de vente de Nhill POS" if fr else "Nhill POS sales screen", lang, pre)}
    </div>
    <p class="apparait" style="margin:48px 0 0"><a class="btn btn-ligne" href="{L["fonctions"]}">{"Voir toutes les fonctionnalités" if fr else "See all features"}</a></p>
  </div>
</section>

<section class="bloc bloc-brume" aria-labelledby="t-formules">
  <div class="wrap">
    <div class="tete apparait">
      <h2 id="t-formules">{"Une formule selon la taille de votre équipe" if fr else "A plan for the size of your team"}</h2>
      <p>{"Un abonnement par établissement, sans licence à payer pour chaque employé. Chaque formule commence par 30 jours d'essai gratuit, et votre premier mois payé vous est remboursé si votre caisse et votre stock ne sont pas plus clairs, jusqu'à 25 $." if fr else "One subscription per business, with no licence to pay for each employee. Every plan starts with a free 30-day trial, and your first paid month is refunded if your till and stock are not clearer, up to $25."}</p>
    </div>
    <div class="fonctions quatre apparait">{teaser}</div>
    <p class="apparait" style="margin:28px 0 0"><a href="{L["tarifs"]}">{"Comparer les formules et les fonctions" if fr else "Compare plans and features"}</a></p>
  </div>
</section>

<section class="bloc" aria-labelledby="t-norme">
  <div class="wrap norme">
    <div class="apparait">
      <p class="sur">{"Nouveau dans la version 3.1.0" if fr else "New in version 3.1.0"}</p>
      <h2 id="t-norme">{"Des documents qui reprennent la forme de la facture normalisée" if fr else "Documents that follow the form of the standardised invoice"}</h2>
      <p class="chapo" style="font-size:18px">{"Groupe de taxation par ligne, heure et opérateur, total en toutes lettres et éléments de sécurité du DEF avec code QR, sur la facture A4 comme sur le ticket." if fr else "Taxation group per line, time and operator, total in words and the fiscal device's security elements with a QR code, on the A4 invoice as on the receipt (DRC)."}</p>
      <p style="margin:22px 0 0"><a href="{L["fonctions"]}#facture-normalisee">{"Ce qui figure sur vos documents" if fr else "What appears on your documents"}</a></p>
    </div>
    <div class="apparait">{shot("business-facture.webp", "Une facture dans Nhill Business" if fr else "An invoice in Nhill Business", lang, pre)}</div>
  </div>
</section>'''
    title = "Nhill — gestion commerciale et caisse pour commerces et PME" if fr else "Nhill — business management and till software for shops and SMEs"
    desc = ("Nhill réunit la caisse, les factures, le stock et les paiements des indépendants, commerces et PME. Formules dès 9 $ par mois, essai accompagné de 30 jours."
            if fr else "Nhill brings together the till, invoices, stock and payments of freelancers, shops and SMEs. Plans from $9 a month, 30-day assisted trial.")
    return title, desc, body

def fonctions(lang):
    fr = lang == "fr"; pre = "" if fr else "../"
    sections = [
        ("caisse", "La caisse" if fr else "The till", "Encaisser vite, clôturer juste" if fr else "Ring up fast, close right",
         "Nhill POS est fait pour le comptoir : peu de gestes par vente, et une clôture qui s'appuie sur des chiffres. Chaque caissier se connecte avec son propre compte et ne voit que sa caisse et sa session." if fr else
         "Nhill POS is made for the counter: few actions per sale, and a closing based on figures. Each cashier signs in with their own account and sees only their till and session.",
         ["Ouverture avec fond de caisse ; vente au toucher ou au lecteur de codes-barres USB.",
          "Plusieurs moyens de paiement sur une même vente (espèces, carte, Mobile Money, virement, chèque) et monnaie à rendre calculée.",
          "Au choix pour chaque vente : un ticket, ou une facture A4 au nom du client, construite sur le même modèle que dans Nhill Business.",
          "Remise au-delà du plafond, retour ou annulation : accord d'un responsable, avec son propre mot de passe, valable une fois.",
          "Entrées et sorties d'espèces motivées, lecture X en cours de journée.",
          "Clôture : le caissier compte son tiroir sans voir le montant attendu ; Nhill calcule l'écart et le garde dans le rapport Z.",
          "Tickets PDF de 58 ou 80 mm ; raccourcis clavier F2 (recherche et lecteur) et F9 (encaisser)."] if fr else
         ["Opening with a cash float; sales by touch or USB barcode scanner.",
          "Several payment methods on one sale (cash, card, Mobile Money, bank transfer, cheque) and change worked out for you.",
          "For each sale, your choice: a receipt, or an A4 invoice in the customer's name, built on the same template as in Nhill Business.",
          "Discount above the limit, return or void: approval by a manager, with their own password, valid once.",
          "Cash in and cash out with a reason, X reading during the day.",
          "Closing: the cashier counts the drawer without seeing the expected amount; Nhill works out the difference and keeps it in the Z report.",
          "PDF receipts 58 or 80 mm wide; keyboard shortcuts F2 (search and scanner) and F9 (pay)."],
         ("pos-session.webp", "Le suivi d'une session de caisse" if fr else "Tracking a cash session")),
        ("factures", "Factures et crédits" if fr else "Invoices and credit", "Des factures propres, des crédits suivis" if fr else "Clean invoices, tracked credit",
         "Vos documents sortent à votre nom, et chaque client a un solde à jour." if fr else "Your documents go out in your name, and every customer has an up-to-date balance.",
         ["Devis, bons de commande, factures et avoirs, numérotés par le serveur sans trou ni doublon.",
          "Un devis devient facture en un clic ; un avoir corrige une facture et remet en stock.",
          "Remises et taxes par ligne, calculs exacts ; vos taux de taxe se règlent dans les paramètres (par exemple TVA 16 %, 0 % ou exonéré avec le profil RDC).",
          "Documents dans l'une des 36 devises proposées, avec le taux de change enregistré.",
          "PDF avec votre logo, vos identifiants et les mentions que votre activité exige, en français ou en anglais.",
          "Paiements partiels rattachés à la bonne facture ; liste de ce que chaque client vous doit, par devise."] if fr else
         ["Quotes, purchase orders, invoices and credit notes, numbered by the server with no gap or duplicate.",
          "A quote becomes an invoice in one click; a credit note corrects an invoice and puts items back in stock.",
          "Discounts and taxes per line, exact calculations; your tax rates are set in the settings (for example VAT 16%, 0% or exempt with the DRC profile).",
          "Documents in any of the 36 available currencies, with the exchange rate recorded.",
          "PDF with your logo, your identifiers and the notices your business requires, in English or French.",
          "Part payments matched to the right invoice; list of what each customer owes you, per currency."],
         ("business-facture.webp", "Une facture payée en partie" if fr else "A partly paid invoice")),
        ("stock", "Stock et achats" if fr else "Stock and purchases", "Un stock juste, sans inventaire permanent" if fr else "Accurate stock, without constant stocktaking",
         "Les quantités bougent seulement par des mouvements enregistrés : vous savez toujours pourquoi un chiffre a changé." if fr else "Quantities only change through recorded movements: you always know why a figure changed.",
         ["Produits et services, références, codes-barres, catégories, prix de vente et d'achat.",
          "Stock par dépôt et transferts entre dépôts (formules PME et sur mesure).",
          "Mouvements tracés : vente, achat reçu, ajustement avec motif, retour.",
          "Alertes sur les produits sous leur seuil, valeur du stock estimée.",
          "Import et export du catalogue en CSV pour démarrer vite.",
          "Achats fournisseurs : la réception met le stock à jour et garde le montant restant à payer."] if fr else
         ["Products and services, references, barcodes, categories, sale and purchase prices.",
          "Stock per warehouse and transfers between warehouses (SME and Custom plans).",
          "Tracked movements: sale, purchase received, adjustment with a reason, return.",
          "Alerts on products below their threshold, estimated stock value.",
          "Catalogue import and export as CSV to get started quickly.",
          "Supplier purchases: receiving updates the stock and keeps the amount still to pay."],
         ("business-stock.webp", "Les niveaux de stock" if fr else "Stock levels")),
        ("rapports", "Rapports et données" if fr else "Reports and data", "Des chiffres prêts pour vous et pour votre comptable" if fr else "Figures ready for you and your accountant",
         "Les rapports sont calculés par le serveur à partir des documents enregistrés : tout le monde lit les mêmes chiffres." if fr else "Reports are computed by the server from the recorded documents: everyone reads the same figures.",
         ["Journal des ventes, paiements, dépenses, ventes par produit avec marge estimée.",
          "Mouvements de stock, créances clients, montants à payer aux fournisseurs.",
          "Dépenses par catégorie avec leurs justificatifs (photo ou PDF).",
          "Export PDF et CSV de chaque rapport.",
          "Export complet de vos données à tout moment, par le titulaire du compte."] if fr else
         ["Sales journal, payments, expenses, sales per product with estimated margin.",
          "Stock movements, customer receivables, amounts payable to suppliers.",
          "Expenses by category with their receipts (photo or PDF).",
          "PDF and CSV export of every report.",
          "Full export of your data at any time, by the account holder."],
         ("business-rapports.webp", "Le journal des ventes" if fr else "The sales journal")),
        ("equipe", "Équipe et contrôles" if fr else "Team and controls", "Une équipe, des rôles, un journal" if fr else "One team, roles, one log",
         "Chacun travaille avec son propre accès ; vous gardez la main sur qui fait quoi." if fr else "Everyone works with their own access; you stay in charge of who does what.",
         ["Rôles : propriétaire, administrateur, gérant, vendeur, comptable, lecture seule, responsable de caisse, caissier.",
          "Les employés rejoignent l'établissement avec le code de l'établissement et une invitation ; le code est renouvelé régulièrement.",
          "Journal d'activité : qui a fait quoi et quand, non modifiable, exportable.",
          "Mot de passe oublié : l'administrateur donne un mot de passe temporaire à l'employé ; propriétaires et administrateurs reçoivent un code par e-mail."] if fr else
         ["Roles: owner, administrator, manager, seller, accountant, read-only, cash manager, cashier.",
          "Employees join the business with the business code and an invitation; the code is renewed regularly.",
          "Activity log: who did what and when, tamper-proof, exportable.",
          "Forgotten password: the administrator gives the employee a temporary password; owners and administrators receive a code by e-mail."],
         ("business-journal.webp", "Le journal d'activité" if fr else "The activity log")),
    ]
    somm = "".join(f'<li><a href="#{k}">{lbl}</a></li>' for k, lbl, *_ in sections)
    somm += f'<li><a href="#facture-normalisee">{"Facture normalisée" if fr else "Standardised invoice"}</a></li><li><a href="#appareils">{"Appareils" if fr else "Devices"}</a></li>'
    blocs = []
    for i, (k, lbl, h2, intro, items, (img, alt)) in enumerate(sections):
        inv = " inverse" if i % 2 else ""
        bg = " bloc-brume" if i % 2 else ""
        blocs.append(f'''<section class="bloc{bg}" id="{k}" aria-labelledby="t-{k}">
  <div class="wrap">
    <div class="app{inv} apparait">
      <div class="texte">
        <p class="sur">{lbl}</p>
        <h2 id="t-{k}">{h2}</h2>
        <p>{intro}</p>
        <ul class="liste">{"".join(f"<li>{x}</li>" for x in items)}</ul>
      </div>
      {shot(img, alt, lang, pre)}
    </div>
  </div>
</section>''')
    norme = f'''<section class="bloc" id="facture-normalisee" aria-labelledby="t-norme">
  <div class="wrap norme">
    <div class="apparait">
      <p class="sur">{"Nouveau dans la version 3.1.0" if fr else "New in version 3.1.0"}</p>
      <h2 id="t-norme">{"La forme de la facture normalisée" if fr else "The form of the standardised invoice"}</h2>
      <p class="chapo" style="font-size:18px">{"Factures, avoirs, tickets et devis émis par Nhill Business et Nhill POS sont mis en page selon la forme de la facture normalisée de la RDC." if fr else "Invoices, credit notes, receipts and quotes issued by Nhill Business and Nhill POS are laid out following the form of the DRC standardised invoice."}</p>
      <div class="champs">
        {"".join(f'<div class="champ"><b>{a}</b><span>{b}</span></div>' for a, b in ([("Groupe de taxation", "Sur chaque ligne et dans les totaux : B = TVA 16 %, A = exonéré."), ("Heure et opérateur", "Sur tout document émis, à côté de la date."), ("Total en toutes lettres", "« Arrêté à la somme de … », en CDF, USD ou EUR."), ("Éléments de sécurité", "Code DEF/DGI, NID, compteurs, date du DEF, ISF et code QR.")] if fr else [("Taxation group", "On every line and in the totals: B = 16% VAT, A = exempt."), ("Time and operator", "On every issued document, next to the date."), ("Total in words", "\"Arrêté à la somme de …\", in CDF, USD or EUR."), ("Security elements", "DEF/DGI code, NID, counters, DEF date, ISF and QR code.")]))}
      </div>
      <p class="avertissement">{"Nhill fonctionne avec votre dispositif électronique fiscal (DEF) : il reprend ses éléments de sécurité et le code QR sur vos factures et tickets." if fr else "Nhill works with your electronic fiscal device (DEF): it carries its security elements and QR code onto your invoices and receipts."}</p>
    </div>
    {ticket(lang).replace('class="caisse"', 'class="caisse apparait" style="border-radius:18px"')}
  </div>
</section>'''
    appareils = f'''<section class="bloc bloc-brume" id="appareils" aria-labelledby="t-app">
  <div class="wrap deux">
    <div class="apparait">
      <p class="sur">{"Appareils" if fr else "Devices"}</p>
      <h2 id="t-app">{"Sur vos ordinateurs et vos téléphones" if fr else "On your computers and phones"}</h2>
      <ul class="liste" style="margin-top:22px">
        {"".join(f"<li>{x}</li>" for x in (["Nhill Business : Windows 10 et 11 (64 bits), Linux (Debian 13, Ubuntu 24.04), téléphones et tablettes Android 7 ou plus récent.", "Nhill POS : Windows 10 et 11 (64 bits), Linux, avec un lecteur de codes-barres USB si vous le souhaitez.", "Interface, documents et rapports en français ou en anglais, au choix de chaque utilisateur.", "Une connexion internet, même mobile, suffit. Sans réseau, la caisse Nhill POS continue de vendre au ticket et envoie les ventes au retour de la connexion, sans jamais les compter deux fois."] if fr else ["Nhill Business: Windows 10 and 11 (64-bit), Linux (Debian 13, Ubuntu 24.04), Android 7 and later phones and tablets.", "Nhill POS: Windows 10 and 11 (64-bit), Linux, with a USB barcode scanner if you wish.", "Interface, documents and reports in English or French, as each user chooses.", "An Internet connection, even mobile, is enough. Without network, the Nhill POS till keeps selling receipts and sends the sales when the connection returns, never counting them twice."]))}
      </ul>
    </div>
    <figure class="apparait"><div class="tel-seul"><img src="{pre}assets/img/telephone-tableau-de-bord.webp" alt="{"Nhill Business au format téléphone" if fr else "Nhill Business on a phone-sized screen"}" width="390" height="844" loading="lazy"></div><figcaption style="text-align:center">{"Format téléphone." if fr else "Phone format."}</figcaption></figure>
  </div>
</section>'''
    body = head(lang, "", "Tout ce qu'il faut pour vendre, suivre et décider" if fr else "Everything you need to sell, track and decide",
                "Nhill réunit la caisse, les factures, le stock, les paiements et les rapports. Voici ce que chaque partie fait pour vous, avec des captures de l'application réelle." if fr else
                "Nhill brings together the till, invoices, stock, payments and reports. Here is what each part does for you, with screenshots of the real application.",
                f'<ul class="sommaire">{somm}</ul>') + "\n" + "\n".join(blocs) + "\n" + norme + "\n" + appareils
    return ("Fonctionnalités" if fr else "Features"), ("Caisse, factures, stock, rapports et équipe : ce que fait Nhill, avec des captures de l'application réelle." if fr else "Till, invoices, stock, reports and team: what Nhill does, with screenshots of the real application."), body

def tarifs(lang):
    fr = lang == "fr"
    communs = (["Nhill Business sur Windows, Linux et Android", "Nhill POS sur Windows et Linux", "Interface et documents en français et en anglais",
                "Forme de la facture normalisée (RDC)", "Journal d'activité non modifiable", "Exports PDF et CSV de chaque rapport",
                "Export complet de vos données", "Mises à jour de l'application", "Essai accompagné de 30 jours"] if fr else
               ["Nhill Business on Windows, Linux and Android", "Nhill POS on Windows and Linux", "Interface and documents in English and French",
                "Standardised invoice form (DRC)", "Tamper-proof activity log", "PDF and CSV export of every report",
                "Full export of your data", "Application updates", "30-day assisted trial"])
    notes = ([("Prix hors taxes, en dollars US", "La devise de facturation et les moyens de paiement sont précisés dans votre proposition écrite."),
              ("Par établissement", "Un abonnement couvre un établissement : ses utilisateurs, ses caisses et ses dépôts, selon la formule."),
              ("Mensuel ou annuel", "L'abonnement annuel correspond à 10 mois payés sur 12."),
              ("D'abord l'essai", "30 jours gratuits, sans moyen de paiement demandé. Vous ne payez qu'après avoir accepté une proposition."),
              ("Changer de formule", "Quand votre équipe grandit, vous passez à la formule suivante ; vos données restent les mêmes."),
              ("Vos données", "Les exports restent possibles à tout moment, même si l'abonnement est suspendu.")] if fr else
             [("Prices excluding tax, in US dollars", "The billing currency and payment methods are stated in your written proposal."),
              ("Per business", "One subscription covers one business: its users, tills and warehouses, according to the plan."),
              ("Monthly or yearly", "The yearly subscription is 10 months paid out of 12."),
              ("Trial first", "30 days free, with no payment method required. You only pay after accepting a proposal."),
              ("Changing plan", "When your team grows, you move to the next plan; your data stays the same."),
              ("Your data", "Exports remain available at any time, even if the subscription is suspended.")])
    body = head(lang, "", "Une formule selon votre équipe et vos sites" if fr else "A plan for your team and your sites",
                "Les formules se distinguent par le nombre d'utilisateurs, de caisses et de dépôts, et par la gestion de plusieurs dépôts. Toutes commencent par 30 jours d'essai gratuit." if fr else
                "Plans differ by the number of users, tills and warehouses, and by multi-warehouse management. Every plan starts with a free 30-day trial.") + f'''
<section class="bloc" aria-labelledby="t-formules" style="padding-top:64px">
  <div class="wrap">
    <h2 id="t-formules" class="sr">{"Formules" if fr else "Plans"}</h2>
    <div class="periode" role="group" aria-label="{"Période de paiement" if fr else "Billing period"}">
      <button type="button" data-periode="mensuel" aria-pressed="true">{"Mensuel" if fr else "Monthly"}</button>
      <button type="button" data-periode="annuel" aria-pressed="false">{"Annuel" if fr else "Yearly"}<span class="offert">{"2 mois offerts" if fr else "2 months free"}</span></button>
    </div>
    <div class="formules" id="formules">
        {plan_cards(lang)}
    </div>
  </div>
</section>

<section class="bloc bloc-brume" aria-labelledby="t-comp">
  <div class="wrap">
    <div class="tete apparait">
      <h2 id="t-comp">{"Utilisateurs et fonctions, formule par formule" if fr else "Users and features, plan by plan"}</h2>
      <p>{"Ce qui change d'une formule à l'autre : le nombre de personnes, de caisses et de dépôts, et la gestion de plusieurs dépôts avec transferts." if fr else "What changes from one plan to the next: the number of people, tills and warehouses, and multi-warehouse management with transfers."}</p>
    </div>
    <div class="apparait">{comparatif(lang)}</div>
  </div>
</section>

<section class="bloc" aria-labelledby="t-communs">
  <div class="wrap">
    <div class="tete apparait"><h2 id="t-communs">{"Inclus dans toutes les formules" if fr else "Included in every plan"}</h2></div>
    <ul class="communs apparait">{"".join(f"<li>{CHECK}{x}</li>" for x in communs)}</ul>
  </div>
</section>

<section class="bloc bloc-brume" aria-labelledby="t-notes">
  <div class="wrap">
    <div class="tete apparait"><h2 id="t-notes">{"Bon à savoir" if fr else "Good to know"}</h2></div>
    <div class="notes apparait">{"".join(f"<div><b>{a}</b>{b}</div>" for a, b in notes)}</div>
  </div>
</section>'''
    return ("Tarifs" if fr else "Pricing"), ("Formules Nhill : Solo 9 $, Commerce 25 $, PME 59 $ par mois, ou sur mesure. Par établissement, sans licence par employé, avec 30 jours d'essai gratuit." if fr else "Nhill plans: Solo $9, Retail $25, SME $59 a month, or custom. Per business, no per-employee licence, with a free 30-day trial."), body

def essai(lang):
    fr = lang == "fr"; t = T[lang]
    steps = ([("Votre demande", "Un e-mail suffit ; nous vous recontactons pour un premier échange."),
              ("La démonstration", "Sur vos produits, puis un accord d'essai simple : durée, confidentialité, données."),
              ("La mise en route", "Nous saisissons vos produits et votre stock de départ, installons Nhill et formons vos vendeurs sur place : une demi-journée."),
              ("30 jours d'utilisation", "Chaque semaine, un point avec vous et un comptage d'une sélection de produits, pour faire apparaître les ventes non enregistrées."),
              ("Le bilan des écarts", "Un document écrit : écarts de caisse et de stock constatés, clôtures faites, et une proposition de formule si vous continuez.")] if fr else
             [("Your request", "An e-mail is enough; we get back to you for a first conversation."),
              ("The demo", "On your products, then a simple trial agreement: duration, confidentiality, data."),
              ("Getting started", "We enter your products and opening stock, install Nhill and train your sellers on site: half a day."),
              ("30 days of use", "Every week, a check-in with you and a count of selected products, to reveal sales that were not recorded."),
              ("The gap report", "A written document: cash and stock gaps found, closings done, and a plan proposal if you continue.")])
    inclus = ([("Les applications", "Nhill Business, et Nhill POS si vous avez une caisse, pendant toute la durée de l'essai."),
               ("L'installation", "Sur vos ordinateurs et téléphones, avec la saisie de vos produits et de votre stock de départ."),
               ("Le bilan des écarts", "Un comptage hebdomadaire avec vous, puis un bilan écrit des écarts entre ventes, caisse et stock."),
               ("Votre comptable", "Invité gratuitement pendant l'essai, pour consulter les journaux préparés par Nhill."),
               ("La formation", "Une formation de départ pour chaque personne qui utilisera Nhill, selon son rôle."),
               ("Le suivi", "Un point chaque semaine et une assistance joignable aux heures de travail."),
               ("Vos données", "À la fin, l'export complet de vos données, que vous continuiez ou non."),
               ("Aucun moyen de paiement", "Aucune carte ni aucun compte de paiement ne vous est demandé pour l'essai.")] if fr else
              [("The applications", "Nhill Business, and Nhill POS if you have a till, for the whole trial."),
               ("Installation", "On your computers and phones, with your products and opening stock entered for you."),
               ("The gap report", "A weekly count with you, then a written report of the gaps between sales, cash and stock."),
               ("Your accountant", "Invited free of charge during the trial, to review the journals prepared by Nhill."),
               ("Training", "Initial training for each person who will use Nhill, according to their role."),
               ("Follow-up", "A check-in every week and support reachable during working hours."),
               ("Your data", "At the end, the full export of your data, whether you continue or not."),
               ("No payment method", "No card or payment account is asked of you for the trial.")])
    qa = ([("Est-ce vraiment gratuit ?", "Oui. Pendant l'essai, vous ne payez ni l'accès ni l'accompagnement, et aucun moyen de paiement ne vous est demandé."),
           ("Et après l'essai ?", "Vous décidez. Les conditions pour continuer vous sont présentées par écrit avant la fin de l'essai, avec la formule adaptée à votre entreprise. Vous ne payez qu'après avoir accepté une proposition, et vous gardez dans tous les cas l'export de vos données."),
           ("Qui voit mes données ?", "Vous et les personnes que vous invitez. L'équipe Nhill ne lit pas vos factures, vos clients ni vos produits ; elle voit des chiffres globaux d'utilisation, et chaque consultation figure dans votre journal d'activité. Vos données ne sont communiquées à une autorité que sur demande légale écrite, et nous vous en informons, sauf si la loi l'interdit."),
           ("Puis-je arrêter en cours de route ?", "Oui, à tout moment, en nous prévenant. Vous gardez l'export complet de vos données."),
           ("Et si je ne vois pas de différence ?", "Après votre premier mois payé, si votre caisse et votre stock ne sont pas plus clairs qu'avant, nous vous remboursons ce mois, jusqu'à 25 $.")] if fr else
          [("Is it really free?", "Yes. During the trial, you pay neither for access nor for support, and no payment method is asked of you."),
           ("And after the trial?", "You decide. The terms for continuing are presented to you in writing before the trial ends, with the plan suited to your business. You only pay after accepting a proposal, and you keep the export of your data in any case."),
           ("Who sees my data?", "You and the people you invite. The Nhill team does not read your invoices, customers or products; it sees overall usage figures, and each consultation appears in your activity log. Your data is disclosed to an authority only on a written legal request, and we inform you of it, unless the law forbids it."),
           ("Can I stop along the way?", "Yes, at any time, by letting us know. You keep the full export of your data."),
           ("What if I see no difference?", "After your first paid month, if your till and stock are not clearer than before, we refund that month, up to $25.")])
    mail_lines = (["le nom de votre entreprise et votre ville", "votre secteur d'activité", "le nombre de personnes qui utiliseront Nhill", "si vous avez une caisse au comptoir", "un numéro de téléphone ou WhatsApp, si vous préférez être rappelé"] if fr else
                  ["your business name and city", "your line of business", "the number of people who will use Nhill", "whether you have a till at the counter", "a phone or WhatsApp number, if you prefer a call back"])
    body = head(lang, "", "Caisse au clair : essayez Nhill 30 jours, gratuitement et accompagné" if fr else "Clear till: try Nhill for 30 days, free and with support",
                "Nous saisissons votre stock, formons vos vendeurs sur place à Kinshasa, faisons le point chaque semaine et vous remettons à la fin un bilan écrit des écarts de caisse et de stock. Vous ne payez rien et vous ne vous engagez à rien." if fr else
                "We enter your stock, train your sellers on site in Kinshasa, check in every week and hand you, at the end, a written report of cash and stock gaps. You pay nothing and commit to nothing.",
                f'<div class="actions" style="margin:30px 0 0"><a class="btn btn-plein" href="{mailto(t["trial_subject"])}">{t["trial"]}</a></div>') + f'''
<section class="bloc" aria-labelledby="t-etapes">
  <div class="wrap">
    <div class="tete apparait"><h2 id="t-etapes">{"Comment ça se passe" if fr else "How it works"}</h2></div>
    <ol class="etapes apparait">{"".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in steps)}</ol>
  </div>
</section>
<section class="bloc bloc-brume" aria-labelledby="t-inclus">
  <div class="wrap">
    <div class="tete apparait"><h2 id="t-inclus">{"Ce qui est compris" if fr else "What is included"}</h2></div>
    <div class="cartes apparait">{"".join(f'<div class="carte"><h3>{a}</h3><p>{b}</p></div>' for a, b in inclus)}</div>
  </div>
</section>
<section class="bloc" aria-labelledby="t-pourqui">
  <div class="wrap deux">
    <div class="apparait">
      <h2 id="t-pourqui">{"Pour qui" if fr else "Who it is for"}</h2>
      <p>{"Pour les propriétaires qui ne sont pas toujours derrière le comptoir : dépôts, pharmacies, quincailleries et boutiques avec vendeurs, commerces à plusieurs points de vente et PME. Il suffit d'un ordinateur à la caisse ; vous suivez tout depuis votre téléphone Android." if fr else "For owners who are not always behind the counter: depots, pharmacies, hardware stores and shops with sellers, businesses with several outlets and SMEs. A computer at the till is enough; you follow everything from your Android phone."}</p>
      <p><strong>{"Places limitées." if fr else "Limited places."}</strong> {"Pour bien accompagner chaque entreprise, nous n'en suivons qu'un petit nombre à la fois. En retour, nous vous demandons d'utiliser Nhill pour une partie réelle de votre activité, une personne référente disponible 20 à 30 minutes par semaine, et vos retours sur ce qui marche et ce qui manque." if fr else "To support each business well, we only follow a small number at a time. In return, we ask you to use Nhill for a real part of your business, a contact person available 20 to 30 minutes a week, and your feedback on what works and what is missing."}</p>
    </div>
    <div class="apparait">
      <h2>{"Votre demande par e-mail" if fr else "Your request by e-mail"}</h2>
      <p>{"Écrivez à" if fr else "Write to"} <a href="{mailto(t["trial_subject"])}">{MAIL}</a> {"en indiquant :" if fr else "stating:"}</p>
      <ul class="liste">{"".join(f"<li>{x}</li>" for x in mail_lines)}</ul>
    </div>
  </div>
</section>
<section class="bloc bloc-brume" aria-labelledby="t-qa">
  <div class="wrap">
    <div class="tete apparait"><h2 id="t-qa">{"Questions sur l'essai" if fr else "Questions about the trial"}</h2></div>
    <div class="faq apparait" style="max-width:820px">{"".join(f"<details><summary>{a}</summary><p>{b}</p></details>" for a, b in qa)}</div>
  </div>
</section>'''
    return ("Essai gratuit" if fr else "Free trial"), ("Essai de Nhill accompagné et gratuit pendant 30 jours : installation, import du catalogue, formation et suivi chaque semaine." if fr else "Free 30-day assisted trial of Nhill: installation, catalogue import, training and weekly follow-up."), body

def faq(lang):
    fr = lang == "fr"; L = FILES[lang]
    if fr:
        groups = [
            ("demarrer", "Démarrer", [
                ("Combien de temps faut-il pour démarrer ?", "Environ une demi-journée : installation des applications, import de vos produits depuis un fichier CSV ou un tableau, formation des personnes qui utiliseront Nhill. Pendant l'essai accompagné, nous le faisons avec vous."),
                ("Combien coûte Nhill ?", f"Nhill s'utilise par abonnement, par établissement : Solo à 9 $ par mois (1 utilisateur), Commerce à 25 $ (5 utilisateurs), PME à 59 $ (15 utilisateurs), et une formule sur mesure au-delà. Prix hors taxes ; l'annuel correspond à 10 mois payés. Vous commencez par un essai accompagné de 30 jours, gratuit et sans engagement. <a href=\"{L['tarifs']}\">Voir les tarifs</a>."),
                ("Dans quelle devise suis-je facturé ?", "Les prix sont exprimés en dollars US. La devise de facturation, par exemple le dollar ou le franc congolais, et les moyens de paiement disponibles dans votre pays sont précisés dans votre proposition écrite."),
                ("Dans quels pays peut-on utiliser Nhill ?", "Partout où vous disposez d'une connexion internet. L'interface et les documents sont en français et en anglais, vos documents s'émettent dans 36 devises, et vous réglez vos taux de taxe, vos identifiants légaux et vos mentions. Un profil de paramètres est fourni pour la RDC ; dans les autres pays, votre comptable vous confirme les mentions propres à votre pays."),
                ("Quel matériel faut-il ?", "Un ordinateur Windows 10 ou 11 (64 bits) ou Linux pour Nhill Business et Nhill POS ; Nhill Business fonctionne aussi sur téléphone et tablette Android 7 ou plus récent. Pour la caisse : une imprimante de tickets ou une imprimante classique, et, si vous le souhaitez, un lecteur de codes-barres USB."),
            ]),
            ("quotidien", "Au quotidien", [
                ("Comment Nhill fonctionne-t-il avec ma connexion internet ?", "Nhill travaille en ligne : chaque vente est enregistrée sur un serveur sécurisé, et vous suivez votre activité de partout, depuis l'ordinateur ou le téléphone. Une connexion mobile suffit. Si le réseau coupe, la caisse continue de vendre au ticket : les ventes sont gardées sur la caisse et envoyées automatiquement au retour de la connexion, sans jamais être comptées deux fois. Les factures, les codes promotionnels et la clôture de la caisse attendent le retour du réseau."),
                ("Peut-on travailler en plusieurs devises ?", "Oui. Chaque document a sa devise, parmi 36 devises désignées par leur code ISO 4217 : USD, EUR, GBP, CHF, XAF, XOF, CDF, NGN, KES, ZAR et d'autres. Les montants sont calculés exactement, sans arrondi caché, et le taux de change du jour est enregistré avec chaque document en devise."),
                ("Les paiements Mobile Money sont-ils pris en charge ?", "Oui. Chaque paiement Mobile Money s'enregistre avec son montant et sa référence, sur un ticket de caisse ou une facture, à côté des espèces, de la carte, du virement et du chèque. Le rapport de clôture de caisse présente vos encaissements moyen par moyen."),
                ("La caisse peut-elle faire une facture ?", "Oui. Pour chaque vente, le caissier choisit un ticket ou une facture A4 au nom du client. La facture est la même que celle de Nhill Business : même numérotation, mêmes mentions, même mise en page."),
                ("Que se passe-t-il si un employé part ?", "Vous désactivez son accès dans Paramètres › Équipe ; ses sessions sont fermées. Ses actions passées restent dans le journal d'activité."),
            ]),
            ("factures", "Factures et obligations", [
                ("Nhill fait-il des factures normalisées ?", "Nhill met vos documents en page selon la forme de la facture normalisée de la RDC : groupe de taxation, heure et opérateur, total en toutes lettres et bloc des éléments de sécurité avec code QR. Ces éléments se recopient depuis votre dispositif électronique fiscal (DEF). Votre DEF normalise le document ; Nhill reprend ses éléments sur la facture ou le ticket."),
                ("Nhill prépare-t-il le travail de mon comptable ?", "Oui. Les journaux des ventes, des paiements et des dépenses, les créances clients et les montants à payer s'exportent en CSV et en PDF, prêts à transmettre à votre comptable."),
            ]),
            ("donnees", "Données et sécurité", [
                ("Qui peut voir mes données ?", "Vous et les personnes que vous invitez, selon leur rôle. Les données de chaque établissement sont séparées de celles des autres et circulent chiffrées. L'équipe Nhill ne consulte pas vos clients, vos produits ni vos factures ; elle voit des chiffres globaux d'utilisation pour faire fonctionner le service, et chaque consultation figure dans votre journal d'activité."),
                ("Où sont hébergées mes données ?", "Sur un serveur situé en France, dans l'Union européenne, loué à l'hébergeur Hostinger. Les données sont sauvegardées chaque jour, chiffrées."),
                ("J'ai oublié mon mot de passe : que faire ?", "Si vous êtes employé, demandez à l'administrateur de votre établissement : dans Paramètres › Équipe, il vous donne un mot de passe temporaire, et vous choisissez le vôtre à la connexion suivante. Si vous êtes propriétaire ou administrateur, utilisez « Mot de passe oublié ? » sur l'écran de connexion : vous recevez par e-mail un code à usage unique."),
                ("Puis-je récupérer mes données si j'arrête ?", "Oui. Les exports CSV et PDF restent possibles à tout moment, même si votre abonnement est suspendu, et le titulaire du compte peut télécharger en une fois l'archive complète de ses données."),
            ]),
        ]
    else:
        groups = [
            ("getting-started", "Getting started", [
                ("How long does it take to get started?", "About half a day: installing the applications, importing your products from a CSV file or a spreadsheet, training the people who will use Nhill. During the assisted trial, we do it with you."),
                ("How much does Nhill cost?", f"Nhill is used by subscription, per business: Solo at $9 a month (1 user), Retail at $25 (5 users), SME at $59 (15 users), and a custom plan beyond that. Prices exclude tax; the yearly plan is 10 months paid. You start with a free 30-day assisted trial, with no commitment. <a href=\"{L['tarifs']}\">See pricing</a>."),
                ("In which currency am I billed?", "Prices are stated in US dollars. The billing currency, for example the dollar or the Congolese franc, and the payment methods available in your country are specified in your written proposal."),
                ("In which countries can Nhill be used?", "Wherever you have an Internet connection. The interface and documents are in English and French, your documents are issued in 36 currencies, and you set your tax rates, legal identifiers and notices. A settings profile is provided for the DRC; in other countries, your accountant confirms the notices your country requires."),
                ("What equipment do I need?", "A Windows 10 or 11 (64-bit) or Linux computer for Nhill Business and Nhill POS; Nhill Business also runs on Android 7 or later phones and tablets. For the till: a receipt printer or an ordinary printer, and, if you wish, a USB barcode scanner."),
            ]),
            ("day-to-day", "Day to day", [
                ("How does Nhill work with my Internet connection?", "Nhill works online: every sale is recorded on a secure server, and you follow your business from anywhere, on a computer or a phone. A mobile connection is enough. If the network drops, the till keeps selling receipts: sales are kept on the till and sent automatically when the connection returns, never counted twice. Invoices, promo codes and closing the till wait for the network."),
                ("Can I work in several currencies?", "Yes. Each document has its currency, among 36 currencies identified by their ISO 4217 code: USD, EUR, GBP, CHF, XAF, XOF, CDF, NGN, KES, ZAR and others. Amounts are computed exactly, with no hidden rounding, and the day's exchange rate is recorded with each document in a foreign currency."),
                ("Are Mobile Money payments supported?", "Yes. Each Mobile Money payment is recorded with its amount and reference, on a receipt or an invoice, alongside cash, card, bank transfer and cheque. The till closing report shows your takings method by method."),
                ("Can the till issue an invoice?", "Yes. For each sale, the cashier chooses a receipt or an A4 invoice in the customer's name. The invoice is the same as in Nhill Business: same numbering, same notices, same layout."),
                ("What happens when an employee leaves?", "You disable their access in Settings › Team; their sessions are closed. Their past actions stay in the activity log."),
            ]),
            ("invoices", "Invoices and obligations", [
                ("Does Nhill issue standardised invoices?", "Nhill lays out your documents following the form of the DRC standardised invoice: taxation group, time and operator, total in words and a block of security elements with a QR code. These elements are copied from your electronic fiscal device (DEF). Your DEF standardises the document; Nhill carries its elements onto the invoice or receipt."),
                ("Does Nhill prepare my accountant's work?", "Yes. Sales, payments and expenses journals, customer receivables and amounts payable export to CSV and PDF, ready to send to your accountant."),
            ]),
            ("data", "Data and security", [
                ("Who can see my data?", "You and the people you invite, according to their role. Each business's data is kept apart from the others and travels encrypted. The Nhill team does not look at your customers, products or invoices; it sees overall usage figures to run the service, and each consultation appears in your activity log."),
                ("Where is my data hosted?", "On a server located in France, in the European Union, rented from the hosting provider Hostinger. The data is backed up every day, encrypted."),
                ("I forgot my password: what should I do?", "If you are an employee, ask your business administrator: in Settings › Team, they give you a temporary password, and you choose your own at the next sign-in. If you are an owner or administrator, use \"Forgot your password?\" on the sign-in screen: you receive a one-time code by e-mail."),
                ("Can I get my data back if I stop?", "Yes. CSV and PDF exports remain available at any time, even if your subscription is suspended, and the account holder can download the full archive of their data in one go."),
            ]),
        ]
    nav = "".join(f'<a href="#{k}">{name}</a>' for k, name, _ in groups)
    grp = "".join(f'<div class="faq-groupe" id="{k}"><h2>{name}</h2><div class="faq">{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items)}</div></div>' for k, name, items in groups)
    body = head(lang, "", "Questions fréquentes" if fr else "Frequently asked questions",
                f'Les réponses courtes aux questions que posent les indépendants, les commerçants et les PME. Une autre question ? <a href="{L["contact"]}">Écrivez-nous</a>.' if fr else
                f'Short answers to the questions freelancers, traders and SMEs ask. Another question? <a href="{L["contact"]}">Write to us</a>.') + f'''
<section class="bloc">
  <div class="wrap faq-groupes">
    <nav aria-label="{"Thèmes" if fr else "Topics"}">{nav}</nav>
    <div>{grp}</div>
  </div>
</section>'''
    return ("Questions fréquentes" if fr else "FAQ"), ("Prix, matériel, connexion, devises, Mobile Money, facture normalisée et données : les réponses courtes sur Nhill." if fr else "Price, equipment, connection, currencies, Mobile Money, standardised invoice and data: short answers about Nhill."), body

def contact(lang):
    fr = lang == "fr"; t = T[lang]; L = FILES[lang]
    body = head(lang, "", "Écrivez-nous" if fr else "Write to us",
                "Une démonstration, l'essai gratuit, une question sur les tarifs ou une demande d'assistance : choisissez l'adresse qui correspond, nous vous répondons par e-mail ou par téléphone." if fr else
                "A demo, the free trial, a question about pricing or a support request: choose the matching address, and we reply by e-mail or phone.") + f'''
<section class="bloc">
  <div class="wrap">
    <div class="contacts">
      <div class="contact apparait">
        <p class="sur">{"Démonstration, essai, tarifs" if fr else "Demo, trial, pricing"}</p>
        <h2 style="font-size:28px">{"Équipe commerciale" if fr else "Sales team"}</h2>
        <p class="adresse"><a href="mailto:{MAIL}">{MAIL}</a></p>
        <p>{"Indiquez votre entreprise, votre ville, votre secteur, le nombre de personnes qui utiliseront Nhill et, si vous préférez être rappelé, un numéro de téléphone ou WhatsApp." if fr else "Tell us your business, city, line of business, the number of people who will use Nhill and, if you prefer a call back, a phone or WhatsApp number."}</p>
        <div class="actions" style="margin:0">
          <a class="btn btn-plein" href="{mailto(t["demo_subject"])}">{t["demo"]}</a>
          <a class="btn btn-ligne" href="{mailto(t["trial_subject"])}">{t["trial"]}</a>
        </div>
      </div>
      <div class="contact apparait">
        <p class="sur">{"Clients Nhill" if fr else "Nhill customers"}</p>
        <h2 style="font-size:28px">{"Assistance" if fr else "Support"}</h2>
        <p class="adresse"><a href="mailto:{SUPPORT}">{SUPPORT}</a></p>
        <p>{"Précisez le nom de votre établissement, l'application concernée (Nhill Business ou Nhill POS), ce que vous faisiez et le message affiché. Dans l'application, « Aide et assistance » ouvre aussi une demande suivie." if fr else "State your business name, the application concerned (Nhill Business or Nhill POS), what you were doing and the message shown. In the application, \"Help and support\" also opens a tracked request."}</p>
        <div class="actions" style="margin:0"><a class="btn btn-ligne" href="mailto:{SUPPORT}?subject={"Assistance%20Nhill" if fr else "Nhill%20support"}">{"Écrire à l'assistance" if fr else "Write to support"}</a></div>
      </div>
    </div>
  </div>
</section>
<section class="bloc bloc-brume">
  <div class="wrap deux">
    <div class="apparait">
      <h2>{"Basés à Kinshasa" if fr else "Based in Kinshasa"}</h2>
      <p>{"Nhill Solution est installée à Kinshasa. L'installation et la formation se font à distance ou sur place à Kinshasa." if fr else "Nhill Solution is based in Kinshasa. Installation and training take place remotely or on site in Kinshasa."}</p>
    </div>
    <div class="apparait">
      <h2>{"Avant d'écrire" if fr else "Before writing"}</h2>
      <p>{f'Les réponses aux questions courantes sont dans la <a href="{L["faq"]}">FAQ</a>, et les prix sur la page <a href="{L["tarifs"]}">Tarifs</a>.' if fr else f'Answers to common questions are in the <a href="{L["faq"]}">FAQ</a>, and prices on the <a href="{L["tarifs"]}">Pricing</a> page.'}</p>
    </div>
  </div>
</section>'''
    return "Contact", ("Contacter Nhill : démonstration, essai gratuit, tarifs et assistance, par e-mail." if fr else "Contact Nhill: demo, free trial, pricing and support, by e-mail."), body

# ------------------------------------------------------------------ pages légales
def prose_from(lang, name):
    raw = (SRC / lang / name).read_text(encoding="utf-8")
    m = re.search(r'<div class="wrap prose">(.*)</div>\s*</section>', raw, re.S)
    if not m:
        sys.exit(f"prose introuvable dans {name}")
    return m.group(1).strip()

def must(s, old, new):
    if old not in s:
        sys.exit(f"texte attendu absent : {old[:70]}")
    return s.replace(old, new)

GH_FR = "GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis (GitHub Pages)"
GH_EN = "GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, United States (GitHub Pages)"

LEGAL_REWORD = [
    ("Nhill n'est pas un dispositif de facturation agréé ou normalisé par une administration fiscale.</strong> Les documents qu'il produit sont des documents de gestion.",
     "La normalisation fiscale des factures relève du dispositif électronique fiscal (DEF) de l'établissement ; Nhill reprend les éléments de sécurité que l'établissement y saisit.</strong> Sans ces éléments, les documents produits sont des documents de gestion."),
    ("Nhill is not an invoicing device approved or standardised by a tax administration.</strong> The documents it produces are management documents.",
     "Fiscal standardisation of invoices is done by the business's electronic fiscal device (DEF); Nhill carries over the security elements the business enters.</strong> Without these elements, the documents produced are management documents."),
    ("<h2>Mention importante</h2>", "<h2>Facture normalisée</h2>"),
    ("<h2>Important notice</h2>", "<h2>Standardised invoices</h2>"),
    ("Nhill est un logiciel de gestion commerciale. Il n'est pas un dispositif de facturation agréé ou normalisé par une administration fiscale, notamment par la Direction générale des impôts de la RDC.",
     "Nhill est un logiciel de gestion commerciale et de caisse. Pour la facture normalisée de la Direction générale des impôts de la RDC, il fonctionne avec le dispositif électronique fiscal (DEF) de l'établissement, dont il reprend les éléments de sécurité et le code QR."),
    ("Nhill is business management software. It is not an invoicing device approved or standardised by a tax administration, in particular by the General Tax Directorate of the DRC.",
     "Nhill is business management and point-of-sale software. For the standardised invoices of the DRC General Tax Directorate, it works with the business's electronic fiscal device (DEF), carrying over its security elements and QR code."),
    (" Les captures d'écran montrent l'application réelle avec des données de démonstration.", " Les captures d'écran montrent l'application Nhill."),
    (" Screenshots show the real application with demo data.", " Screenshots show the Nhill application."),
]

def legal(lang, key):
    fr = lang == "fr"; L = FILES[lang]
    if key == "mentions":
        s = prose_from(lang, "mentions-legales.html" if fr else "legal-notice.html")
        if fr:
            s = must(s, '<tr><th scope="row">Nom commercial</th><td>Nhill Solution</td></tr>', '<tr><th scope="row">Nom commercial</th><td>Nhill Solution</td></tr>\n        <tr><th scope="row">Structure porteuse</th><td>REED, structure d’innovation et de développement technologique, dont Nhill est un projet</td></tr>')
        else:
            s = must(s, '<tr><th scope="row">Trade name</th><td>Nhill Solution</td></tr>', '<tr><th scope="row">Trade name</th><td>Nhill Solution</td></tr>\n        <tr><th scope="row">Parent structure</th><td>REED, innovation and technology development structure, of which Nhill is a project</td></tr>')
        if fr:
            s = must(s, '<tr><th scope="row">Service Nhill (serveur et base de données)</th>',
                     f'<tr><th scope="row">Ce site</th><td>{GH_FR}</td></tr>\n<tr><th scope="row">Service Nhill (serveur et base de données)</th>')
        else:
            s = must(s, '<tr><th scope="row">Nhill service (server and database)</th>',
                     f'<tr><th scope="row">This website</th><td>{GH_EN}</td></tr>\n<tr><th scope="row">Nhill service (server and database)</th>')
        title = "Mentions légales" if fr else "Legal notice"
    elif key == "confidentialite":
        s = prose_from(lang, "confidentialite.html" if fr else "privacy.html")
        if fr:
            s = must(s, "Elle concerne le site nhill.online,", "Elle concerne ce site,")
            s = re.sub(r"<h2>Données collectées par ce site</h2>\s*<ul>.*?</ul>", """<h2>Données collectées par ce site</h2>
<ul>
<li><strong>Aucun formulaire</strong> : ce site ne recueille rien par lui-même. Quand vous nous écrivez par e-mail, nous utilisons votre adresse et le contenu de votre message pour vous répondre et, seulement si vous l'avez accepté, pour vous envoyer des nouvelles de Nhill, au plus une fois par mois.</li>
<li><strong>Hébergement</strong> : ce site est servi par GitHub Pages. GitHub, Inc. enregistre l'adresse IP des visiteurs dans ses journaux techniques pour assurer la sécurité de son service, selon sa propre <a href="https://docs.github.com/fr/site-policy/privacy-policies/github-general-privacy-statement">déclaration de confidentialité</a>.</li>
<li><strong>Aucun cookie, aucun traceur</strong> : ce site ne dépose aucun cookie, n'utilise aucun outil de mesure d'audience ni de publicité, et ne charge aucune ressource d'un autre site.</li>
</ul>""", s, flags=re.S, count=1)
            s = must(s, '<tr><th scope="row">Protéger le site contre les abus</th><td>Notre intérêt légitime à assurer la sécurité du service.</td></tr>\n', "")
            s = must(s, "<li>Demandes reçues par le site : supprimées automatiquement 12 mois après leur envoi.</li>",
                     "<li>E-mails reçus : 12 mois après le dernier échange, sauf si un abonnement suit.</li>")
            s = must(s, "<li>Empreintes d'adresses IP : 30 jours.</li>\n", "")
            s = must(s, "<li>Accord pour recevoir des nouvelles : enregistré avec votre demande, il prend fin dès que vous le retirez et au plus tard à la suppression de la demande.</li>",
                     "<li>Accord pour recevoir des nouvelles : il prend fin dès que vous le retirez.</li>")
            s = must(s, "<li>Notre hébergeur, Hostinger International Ltd (Chypre), qui fournit le serveur du service Nhill, situé en France.</li>",
                     "<li>Notre hébergeur, Hostinger International Ltd (Chypre), qui fournit le serveur du service Nhill, situé en France.</li>\n<li>GitHub, Inc. (États-Unis), qui héberge ce site.</li>")
        else:
            s = re.sub(r"It covers the (?:website )?nhill\.online(?: website)?,", "It covers this website,", s)
            s = re.sub(r"<h2>Data collected by this website</h2>\s*<ul>.*?</ul>", """<h2>Data collected by this website</h2>
<ul>
<li><strong>No forms</strong>: this website collects nothing by itself. When you write to us by e-mail, we use your address and the content of your message to answer you and, only if you agreed, to send you news from Nhill, at most once a month.</li>
<li><strong>Hosting</strong>: this website is served by GitHub Pages. GitHub, Inc. records visitors' IP addresses in its technical logs to keep its service secure, under its own <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">privacy statement</a>.</li>
<li><strong>No cookies, no trackers</strong>: this website sets no cookie, uses no audience measurement or advertising tool, and loads no resource from another website.</li>
</ul>""", s, flags=re.S, count=1)
            s = re.sub(r'<tr><th scope="row">Protecting the website against abuse</th><td>[^<]*</td></tr>\n', "", s)
            s = re.sub(r"<li>Requests received through the website:[^<]*</li>", "<li>E-mails received: 12 months after the last exchange, unless a subscription follows.</li>", s)
            s = re.sub(r"<li>IP address fingerprints:[^<]*</li>\n", "", s)
            s = must(s, "<li>Agreement to receive news: recorded with your request, it ends as soon as you withdraw it and at the latest when the request is deleted.</li>", "<li>Agreement to receive news: it ends as soon as you withdraw it.</li>")
            s = re.sub(r"(<li>Our hosting provider, Hostinger[^<]*</li>)", r"\1\n<li>GitHub, Inc. (United States), which hosts this website.</li>", s)
        title = "Politique de confidentialité" if fr else "Privacy policy"
    else:
        s = prose_from(lang, "conditions.html" if fr else "terms.html")
        s = s.replace("{{p:confidentialite}}", L["confidentialite"]).replace("{{p:privacy}}", L["confidentialite"])
        if fr:
            s = must(s, "l'utilisation du site nhill.online et des applications", "l'utilisation de ce site et des applications")
        else:
            s = re.sub(r"the (?:website )?nhill\.online(?: website)?", "this website", s)
        title = "Conditions d'utilisation" if fr else "Terms of use"
    for _a, _b in LEGAL_REWORD:
        s = s.replace(_a, _b)
    # Les pages publiques ne citent que les deux applications vendues.
    s = re.sub(r"Nhill Business, Nhill POS (et|and) Nhill \w+", r"Nhill Business \1 Nhill POS", s)
    if "nhill.online" in re.sub(r"[a-z]+@nhill\.online", "", s):
        sys.exit(f"{key}/{lang} : mention du domaine nhill.online restante")
    autres = set(re.findall(r"\bNhill [A-Z]\w+", s)) - {"Nhill Business", "Nhill POS", "Nhill Solution"}
    if autres:
        sys.exit(f"{key}/{lang} : nom à vérifier {sorted(autres)}")
    if "{{" in s:
        sys.exit(f"{key}/{lang} : lien non résolu")
    if key == "mentions":
        maj = "Version du 10 décembre 2026" if fr else "Version of 10 December 2026"
    else:
        maj = "Version du 22 décembre 2026" if fr else "Version of 22 December 2026"
    body = head(lang, "", title, "", f'<p class="maj">{maj}</p>') + f'\n<section class="bloc"><div class="wrap prose">\n{s}\n</div></section>'
    return title, title, body

# ------------------------------------------------------------------ génération
BUILDERS = {"accueil": accueil, "fonctions": fonctions, "tarifs": tarifs, "essai": essai, "faq": faq, "contact": contact}

def main():
    for lang in ("fr", "en"):
        outdir = ROOT if lang == "fr" else ROOT / "en"
        outdir.mkdir(exist_ok=True)
        for key in PAGES:
            if key in BUILDERS:
                title, desc, body = BUILDERS[key](lang)
                final = key not in ("contact",)
            else:
                title, desc, body = legal(lang, key)
                final = False
            (outdir / FILES[lang][key]).write_text(page(lang, key, title, desc, body, final), encoding="utf-8")
    nf = {"fr": ("Page introuvable", "Cette adresse ne correspond à aucune page du site.", "Retour à l'accueil")}
    body = head("fr", "", "Page introuvable", "Cette adresse ne correspond à aucune page du site Nhill.",
                '<div class="actions" style="margin:28px 0 0"><a class="btn btn-plein" href="/nhill-site/">Retour à l\'accueil</a> <a class="btn btn-ligne" href="/nhill-site/en/" lang="en">English home page</a></div>')
    p404 = page("fr", "accueil", "Page introuvable", "Page introuvable", body, False)
    p404 = p404.replace('href="', 'href="/nhill-site/').replace('src="', 'src="/nhill-site/')
    p404 = p404.replace('/nhill-site/mailto:', 'mailto:').replace('/nhill-site/#', '#').replace('/nhill-site//nhill-site/', '/nhill-site/')
    (ROOT / "404.html").write_text(p404, encoding="utf-8")
    print("pages générées")

if __name__ == "__main__":
    main()
