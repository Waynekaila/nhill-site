/* Page d'ouverture de nhill.online.
   Elle couvre l'accueil jusqu'au 4 janvier 2027 à 0 h (heure de Kinshasa), puis s'efface d'elle-même.
   Pour la retirer : supprimer ce fichier et la ligne qui l'appelle, sous <body>, dans index.html et en/index.html. */
(function () {
  var OUVERTURE = Date.UTC(2027, 0, 3, 23);
  var html = document.documentElement, ici = document.currentScript, titre = document.title;
  var fr = html.lang === 'fr', a = fr ? 'assets/' : '../assets/';
  var ecart = 0, page = null, horloge = 0, cases = [];

  var T = fr ? {
    titre: 'Nhill : ouverture le 4 janvier 2027',
    langue: '<a class="b-langue" href="en/index.html" hreflang="en" lang="en" aria-label="EN, read this page in English">EN</a>',
    h1: 'Votre caisse au clair, c\'est pour bientôt.',
    date: 'Nhill ouvre le <strong>lundi 4&nbsp;janvier&nbsp;2027</strong>.',
    reste: 'Temps restant avant l\'ouverture', unites: ['jour', 'heure', 'minute', 'seconde'],
    video: 'Vidéo : Nhill, la caisse qui parle', accroche: 'Et si votre caisse <b>parlait&nbsp;?</b>', lire: 'Lire la vidéo', piste: '',
    h2: 'Nhill en bref',
    bref: 'Le logiciel de gestion et de caisse des commerces qui tournent sans leur propriétaire au comptoir&nbsp;: dépôts, pharmacies, quincailleries, boutiques et PME.',
    points: [
      ['Au comptoir, Nhill POS', 'Vendre vite, encaisser en espèces, par carte ou par Mobile Money, et clôturer sans surprise&nbsp;: Nhill calcule l\'écart de caisse.'],
      ['Pour gérer, Nhill Business', 'Factures, clients, stock, achats et dépenses, au bureau, au dépôt ou en déplacement.'],
      ['Chaque soir, sur votre téléphone', 'Ce que chaque caisse et chaque dépôt ont vendu, encaissé et gardé en stock, et qui a encaissé quoi.'],
      ['Pour commencer, 30&nbsp;jours gratuits', 'Nous saisissons votre stock, formons vos vendeurs et vous remettons un bilan écrit des écarts de caisse et de stock.']],
    contact: 'Une question avant l\'ouverture&nbsp;? Écrivez à <a href="mailto:info@nhill.online?subject=Ouverture%20de%20Nhill">info@nhill.online</a>.',
    reed: 'Nhill, un projet de REED', lieu: 'Kinshasa, République démocratique du Congo'
  } : {
    titre: 'Nhill: opening on 4 January 2027',
    langue: '<a class="b-langue" href="../index.html" hreflang="fr" lang="fr" aria-label="FR, lire cette page en français">FR</a>',
    h1: 'Your till, crystal clear. Coming soon.',
    date: 'Nhill opens on <strong>Monday 4&nbsp;January&nbsp;2027</strong>.',
    reste: 'Time left before opening', unites: ['day', 'hour', 'minute', 'second'],
    video: 'Film: Nhill, the till that talks', accroche: 'What if your till <b>could talk?</b>', lire: 'Play the film',
    piste: '<track kind="subtitles" src="' + a + 'video/sous-titres-en.vtt" srclang="en" label="English" default>',
    h2: 'Nhill in brief',
    bref: 'Management and till software for businesses that run without their owner at the counter: depots, pharmacies, hardware stores, shops and SMEs.',
    points: [
      ['At the counter, Nhill POS', 'Sell fast, take cash, card or Mobile Money, and close without surprises: Nhill works out the cash gap.'],
      ['To manage, Nhill Business', 'Invoices, customers, stock, purchases and expenses, at the office, the warehouse or on the move.'],
      ['Every evening, on your phone', 'What each till and each depot sold, collected and kept in stock, and who rang up what.'],
      ['To start, 30&nbsp;days free', 'We enter your stock, train your sellers and hand you a written report of cash and stock gaps.']],
    contact: 'A question before we open? Write to <a href="mailto:info@nhill.online?subject=Nhill%20opening">info@nhill.online</a>.',
    reed: 'Nhill, a REED project', lieu: 'Kinshasa, Democratic Republic of the Congo'
  };

  var CSS = `
.bientot{background:var(--nuit)}
.bientot body>:not(.attente){display:none}
.b-scene{background:var(--nuit);color:var(--blanc);min-height:88vh;display:flex;flex-direction:column}
.b-haut{width:100%;display:flex;align-items:center;justify-content:space-between;height:84px}
.b-haut img{height:38px;width:auto}
.b-langue{font:13px/1 var(--mono);color:#C7D6E2;text-decoration:none;padding:12px 13px;border:1px solid #48708F;border-radius:6px}
.b-langue:hover{color:var(--blanc);border-color:var(--blanc)}
.b-corps{width:100%;flex:1;display:grid;grid-template-columns:.92fr 1.08fr;gap:60px;align-items:center;padding-top:28px;padding-bottom:76px}
.b-corps>*{min-width:0}
.b-corps h1{font-size:clamp(38px,4.5vw,58px);line-height:1.05;margin:0 0 20px;text-wrap:balance}
.b-date{font-size:20px;line-height:1.45;color:#C7D6E2;margin:0 0 30px}
.b-date strong{color:var(--blanc);font-weight:600}
.b-compte{display:grid;grid-template-columns:repeat(4,1fr);max-width:500px;padding:22px 10px 18px;border-radius:14px;background:var(--nuit-2);box-shadow:inset 0 3px 8px rgba(0,0,0,.45);text-align:center}
.b-compte div+div{border-left:1px solid #24496A}
.b-compte b{display:block;font:400 clamp(36px,4.3vw,54px)/1 var(--mono);letter-spacing:-.05em;color:#E3B65A}
.b-compte span{display:block;margin-top:10px;font-size:14.5px;line-height:1.2;color:#C7D6E2}
.b-ecran{position:relative;border-radius:14px;overflow:hidden;background:var(--nuit-2);box-shadow:0 30px 60px -28px rgba(0,0,0,.65)}
.b-ecran video{display:block;width:100%;height:auto;aspect-ratio:16/9}
.b-affiche{position:absolute;inset:0;width:100%;border:0;padding:0;cursor:pointer;color:#12143C;font-family:var(--sans);background:radial-gradient(62% 80% at 34% 128%,rgba(170,186,240,.34) 0 64%,transparent 64.4%),linear-gradient(155deg,#F7F9F6,#E6EAF7 48%,#CDD6F4)}
.b-affiche[hidden]{display:none}
.b-affiche:focus-visible{outline-offset:-6px;border-radius:14px}
.b-accroche{position:absolute;left:0;right:0;top:14%;font-size:min(2.7vw,34px);font-weight:600;line-height:1.15;letter-spacing:-.025em}
.b-accroche b{display:block;font-size:1.7em;font-weight:600;line-height:1.1;color:#2450E4}
.b-onde{position:absolute;left:19.5%;top:68%;width:61%;transform:translateY(-50%);color:#2450E4}
.b-lancer{position:absolute;left:50%;top:68%;transform:translate(-50%,-50%);display:inline-flex;align-items:center;gap:10px;padding:13px 24px 13px 18px;border-radius:999px;background:var(--nuit);color:var(--blanc);font-size:17px;font-weight:600;line-height:1.2;white-space:nowrap;box-shadow:0 10px 24px -10px rgba(15,42,64,.7)}
.b-affiche:hover .b-lancer{background:var(--nuit-2)}
.b-bref{background:var(--blanc);padding:84px 0 56px}
.b-bref .wrap{display:grid;grid-template:"resume points" auto "contact points" 1fr "pied pied" auto/.92fr 1.08fr;gap:28px 60px}
.b-points{grid-area:points;margin:0}
.b-contact{grid-area:contact;margin:0;color:var(--ardoise)}
.b-points div{padding:20px 0;border-top:1px solid var(--ligne)}
.b-points div:last-child{border-bottom:1px solid var(--ligne)}
.b-points dt{font-size:20px;line-height:1.3;font-weight:600;letter-spacing:-.005em}
.b-points dd{margin:6px 0 0;color:var(--ardoise)}
.b-pied{grid-area:pied;display:flex;align-items:center;gap:12px;margin:28px 0 0 -2px;font-size:15.5px;line-height:1.4;color:var(--ardoise)}
.b-pied img{flex:none;width:27px;height:44px}
.b-pied p{margin:0}
.b-pied b{color:#22392F;font-weight:600}
@media (max-width:1020px){
  .b-scene{min-height:0}
  .b-corps{grid-template-columns:1fr;gap:36px;padding-top:16px;padding-bottom:60px}
  .b-corps h1{font-size:clamp(38px,7vw,58px)}
  .b-bref .wrap{grid-template:"resume" "points" "contact" "pied"/1fr}
  .b-pied{margin-top:0}
  .b-accroche{font-size:calc(6.2vw - 2px)}
}
@media (max-width:760px){
  .b-haut{height:72px}
  .b-date{font-size:18px;margin-bottom:24px}
  .b-compte{padding:18px 4px 16px;max-width:none}
  .b-compte span{font-size:13.5px}
  .b-bref{padding:56px 0 44px}
  .b-pied{font-size:13.5px}
}`;

  function reste() { return OUVERTURE - Date.now() - ecart; }

  function tic() {
    if (reste() <= 0) ouvrir();
    var s = Math.max(0, Math.ceil(reste() / 1000));
    [s / 86400, s / 3600 % 24, s / 60 % 60, s % 60].forEach(function (v, i) {
      v = Math.floor(v);
      var chiffres = (v < 10 ? '0' : '') + v;
      if (!cases[i] || cases[i].textContent === chiffres) return;
      cases[i].textContent = chiffres;
      cases[i].nextElementSibling.textContent = T.unites[i] + ((fr ? v < 2 : v === 1) ? '' : 's');
    });
  }

  function poser() {
    if (page) return;
    var onde = [4, 4, 4, 5, 6, 8, 7, 9, 8, 7, 12, 9, 13, 10, 14, 17, 18, 17, 14, 10, 18, 13, 17, 9, 8, 7, 9, 8, 7, 6, 5, 5, 4, 4, 4]
      .map(function (h, i) { return 'M' + (6 + 12 * i) + ' ' + (20 - h) + 'v' + 2 * h; }).join('');
    page = document.createElement('main');
    page.className = 'attente';
    page.innerHTML = '<style>' + CSS + '</style>' +
      '<section class="b-scene" aria-labelledby="b-titre">' +
        '<div class="wrap b-haut"><img src="' + a + 'img/nhill-logo-reverse.svg" alt="Nhill" width="78" height="38">' + T.langue + '</div>' +
        '<div class="wrap b-corps"><div><h1 id="b-titre">' + T.h1 + '</h1><p class="b-date">' + T.date + '</p>' +
          '<div class="b-compte" role="timer" aria-label="' + T.reste + '">' + '<div><b></b><span></span></div>'.repeat(4) + '</div></div>' +
          '<div class="b-ecran"><video playsinline preload="none" width="1280" height="720" aria-label="' + T.video + '">' +
            '<source src="' + a + 'video/nhill-la-caisse-qui-parle-voix.mp4" type="video/mp4">' + T.piste + '</video>' +
            '<button type="button" class="b-affiche"><span class="b-accroche">' + T.accroche + '</span>' +
            '<svg class="b-onde" viewBox="0 0 420 40" aria-hidden="true"><path d="' + onde + '" fill="none" stroke="currentColor" stroke-width="4.5" stroke-linecap="round"/></svg>' +
            '<span class="b-lancer"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M7 4.5v15l12.5-7.5z" fill="currentColor"/></svg>' + T.lire + '</span></button></div>' +
        '</div></section>' +
      '<section class="b-bref" aria-labelledby="b-bref"><div class="wrap"><div><h2 id="b-bref">' + T.h2 + '</h2><p class="chapo">' + T.bref + '</p></div>' +
        '<dl class="b-points">' + T.points.map(function (p) { return '<div><dt>' + p[0] + '</dt><dd>' + p[1] + '</dd></div>'; }).join('') + '</dl>' +
        '<p class="b-contact">' + T.contact + '</p><div class="b-pied"><img src="' + a + 'img/reed-mark.svg" alt="" width="27" height="44"><p><b>' + T.reed + '</b><br>' + T.lieu + '</p></div></div></section>';
    ici.parentNode.insertBefore(page, ici);
    html.classList.add('bientot');
    document.title = T.titre;
    var video = page.querySelector('video'), affiche = page.querySelector('.b-affiche');
    affiche.addEventListener('click', function () {
      affiche.hidden = true; video.controls = true; video.focus();
      var lecture = video.play();
      if (lecture) lecture.catch(function () {});
    });
    cases = page.querySelectorAll('.b-compte b');
    tic();
    horloge = setInterval(tic, 250);
  }

  // Fin du compte à rebours : la page disparaît et l'accueil reprend sa place.
  function ouvrir() {
    clearInterval(horloge);
    if (!page) return;
    var video = page.querySelector('video');
    if (!video.paused) { video.addEventListener('pause', ouvrir, { once: true }); return; }
    page.remove(); page = null; cases = [];
    html.classList.remove('bientot');
    document.title = titre;
    scrollTo(0, 0);
  }

  if (reste() > 0) poser();
  // L'horloge de l'appareil peut être fausse : on se cale sur l'heure du serveur.
  fetch(location.href, { method: 'HEAD', cache: 'no-store' }).then(function (r) {
    var heure = Date.parse(r.headers.get('Date'));
    if (!heure) return;
    ecart = heure - Date.now();
    if (reste() > 0) poser(); else ouvrir();
  }).catch(function () {});
})();
