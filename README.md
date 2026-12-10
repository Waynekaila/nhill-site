# Site commercial de Nhill

Site statique (HTML, CSS et JavaScript sans dépendance) publié avec GitHub Pages :
français à la racine, anglais dans `en/`.

| Page | Français | English |
|---|---|---|
| Accueil | `index.html` | `en/index.html` |
| Fonctionnalités | `fonctionnalites.html` | `en/features.html` |
| Tarifs | `tarifs.html` | `en/pricing.html` |
| Essai gratuit | `essai-gratuit.html` | `en/free-trial.html` |
| Questions | `faq.html` | `en/faq.html` |
| Contact | `contact.html` | `en/contact.html` |
| Pages légales | `mentions-legales.html`, `confidentialite.html`, `conditions.html` | `en/legal-notice.html`, `en/privacy.html`, `en/terms.html` |

Les pages sont générées par `tools/build.py` (`python3 tools/build.py`). Les pages légales
reprennent le texte du site du dépôt Nhill (`website/src/pages`), adapté à un site sans
formulaire hébergé par GitHub Pages ; indiquer le chemin de ce dépôt avec `NHILL_REPO`.

Tarifs publiés (validés le 10/12/2026) : Solo 9 $, Commerce 25 $, PME 59 $ par mois, hors
taxes, annuel = 10 mois payés ; Sur mesure sur devis. Plafonds : 1/5/15 utilisateurs,
1/2/5 caisses, 1/1/3 dépôts ; plusieurs dépôts et transferts à partir de PME.

Captures : application réelle Nhill 3.1.0, données de démonstration. Le ticket de la page
d'accueil reproduit un exemple généré par Nhill 3.1.0 ; ses éléments DGI sont fictifs.
Nhill n'est pas un dispositif de facturation agréé ou normalisé par la DGI.

Polices IBM Plex sous licence SIL Open Font License 1.1 (`assets/fonts/OFL.txt`).
