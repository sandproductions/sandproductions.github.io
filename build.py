#!/usr/bin/env python3
"""Génère les pages du site SAND Productions (français à la racine, anglais dans /en/).

Modifier les textes ici, puis lancer :  python3 build.py
"""
import json
import hashlib, re
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
DOMAIN = "https://sandproductions.com"
EMAIL = "hello@sandproductions.com"
INSTAGRAM = "https://www.instagram.com/sandrine__lessard/"
# Adresse d'un service de formulaire (ex. Formspree). Vide = le bouton ouvre un courriel déjà rempli.
FORM_ENDPOINT = ""
YEAR = 2026

# Moment (en secondes) où chaque projet commence dans media/hero-harricana.mp4.
# Si le montage change, donner un NOUVEAU nom à la vidéo : une page gardée en mémoire garderait sinon les anciens titres.
CHAPTERS = [("harricana", 0), ("workleap", 3.92), ("borealys", 7.83), ("noemie-bouchard", 14.79), ("arcteryx", 19.88), ("emma-deguara", 24.75), ("tremblant", 30.12)]
HERO_END = 34.04

T = {
    "fr": dict(
        lang="fr", other="en", other_label="English", home="/", films="Films", about="À propos", contact="Contact",
        skip="Aller au contenu",
        title="SAND Productions | Films et documentaires à Montréal",
        desc="Sandrine Lessard réalise des films et des documentaires sur des athlètes, des équipes et des entreprises. SAND Productions, Montréal.",
        h1="Des films tournés au cœur de l’action.",
        foot="Bas de page", cta="Parlons-en", menu="Menu", pause="Mettre la vidéo en pause", play="Lire la vidéo",
        chapters="Projets dans la vidéo",
        work="Réalisations", see="Voir les réalisations", clients="Clients",
        story=("Vous avez une histoire à raconter.", "Allons la filmer."),
        do_label="Services",
        do=[("Documentaires", "Une personne, une équipe, un défi. Des gens dans leur élément, filmés là où ils brillent."),
            ("Épisodes", "Certaines histoires méritent plus qu’un seul film. Un tournage en plusieurs épisodes, pour s’y immerger complètement."),
            ("Couverture d’événements", "Des capsules tournées, montées et livrées pendant que l’événement se déroule encore.")],
        us=("Créer des films qui font briller les gens dans leur élément.", "Basée à Montréal, Canada.<br>En tournage partout à travers le monde."),
        do_ask=("Parlons de votre documentaire", "Parlons de votre série", "Parlons de votre événement"),
        about_desc="SAND Productions, fondée par Sandrine Lessard à Montréal, documente les projets de marques, d’athlètes et d’organisations sportives.",
        act_h="En action.", act_p="En montagne, en pleine nature ou en mer, toujours au cœur de l’action.",
        about_alt="Sandrine Lessard, bras ouverts et tout sourire devant un fjord en Norvège",
        contact_h="Prêt à documenter votre prochaine aventure ?",
        start="Parlons-en", close="Fermer",
        ask=dict(first="Prénom", last="Nom", email="Courriel", message="Votre histoire en quelques mots"),
        role="Fondatrice et réalisatrice", copy="Copier", copied="Copié",
        need=dict(first="Il manque votre prénom.", last="Il manque votre nom.", email="Il manque votre courriel.", message="Il manque votre message.", bad="Cette adresse semble incomplète."),
        status=["Prêt à partir", "Encore 1 champ", "Encore 2 champs", "Encore 3 champs", "En attente de votre histoire"],
        topics=dict(documentaire=("Votre documentaire en quelques mots", "Projet de documentaire"), serie=("Votre série en quelques mots", "Projet de série"), evenement=("Votre événement en quelques mots", "Événement à couvrir")),
        thanks="Merci", copy_msg="Copier le message", edit="Modifier", talk_alt="Sandrine Lessard, tout sourire devant un fjord en Norvège", rule=("Contact", "Formulaire"),
        send="Envoyer le message", mail_note="Votre application de courriel s’ouvre avec votre message. Si rien ne se passe, écrivez à " + EMAIL + ".",
        sent="Votre message est envoyé.", fail="Le message n’est pas parti. Écrivez à " + EMAIL + ".",
        next="Film suivant", back="Toutes les réalisations", watch="Voir le documentaire", play_film="Voir le film", play_clips="Voir les extraits", play_clip="Voir l’extrait", play_ep="Voir l’épisode", teaser="Teaser", recap="Récapitulatif", clip="Extrait",
        subject="Projet de film", notfound="Cette page n’existe pas.", gohome="Retour à l’accueil"),
    "en": dict(
        lang="en", other="fr", other_label="Français", home="/en/", films="Films", about="About", contact="Contact",
        skip="Skip to content",
        title="SAND Productions | Films and documentaries in Montreal",
        desc="Sandrine Lessard directs films and documentaries about athletes, teams and companies. SAND Productions, Montreal.",
        h1="Films shot in the heart of the action.",
        foot="Footer", cta="Let’s talk", menu="Menu", pause="Pause video", play="Play video",
        chapters="Projects in the video",
        work="Work", see="See our work", clients="Clients",
        story=("Got a story to tell?", "Let’s go film it."),
        do_label="Services",
        do=[("Documentaries", "A person, a team, a challenge. People in their element, filmed where they shine."),
            ("Episodes", "Some stories deserve more than a single film. A series shot over several episodes, for full immersion."),
            ("Event coverage", "Short films shot, edited and delivered while the event is still unfolding.")],
        us=("Creating films that make people shine in their element.", "Based in Montreal, Canada.<br>Filming all over the world."),
        do_ask=("Let’s talk about your documentary", "Let’s talk about your series", "Let’s talk about your event"),
        about_desc="SAND Productions, founded by Sandrine Lessard in Montreal, documents the projects of brands, athletes and sports organizations.",
        act_h="In action.", act_p="In the mountains, out in nature or at sea, always in the heart of the action.",
        about_alt="Sandrine Lessard smiling, arms wide open in front of a fjord in Norway",
        contact_h="Ready to document your next adventure?",
        start="Let’s talk", close="Close",
        ask=dict(first="First name", last="Last name", email="Email", message="Your story in a few words"),
        role="Founder and director", copy="Copy", copied="Copied",
        need=dict(first="Please add your first name.", last="Please add your last name.", email="Please add your email.", message="Please add your message.", bad="This address looks incomplete."),
        status=["Ready to send", "1 field to go", "2 fields to go", "3 fields to go", "Waiting for your story"],
        topics=dict(documentaire=("Your documentary in a few words", "Documentary project"), serie=("Your series in a few words", "Series project"), evenement=("Your event in a few words", "Event to cover")),
        thanks="Thank you", copy_msg="Copy the message", edit="Edit", talk_alt="Sandrine Lessard smiling in front of a fjord in Norway", rule=("Contact", "Form"),
        send="Send message", mail_note="Your email app is opening with your message. If nothing happens, write to " + EMAIL + ".",
        sent="Your message was sent.", fail="The message did not go through. Please write to " + EMAIL + ".",
        next="Next film", back="All work", watch="Watch the documentary", play_film="Watch the film", play_clips="Watch the clips", play_clip="Watch the clip", play_ep="Watch the episode", teaser="Teaser", recap="Recap", clip="Clip",
        subject="Film project", notfound="This page doesn’t exist.", gohome="Back to home"),
}

# shape : "wide" (16:9) ou "tall" (vertical)
FILMS = [
    dict(slug="borealys", name="Boréalys by UTMB", shape="wide",
         kind=dict(fr="Événement sportif", en="Sports event"),
         line=dict(fr="Du contenu créé en direct : tourné, monté et publié le jour même de la course.",
                   en="Content created live: shot, edited and published on race day."),
         body=dict(fr=["Trois jours de tournage à Mont-Tremblant pour Boréalys by UTMB. Il fait encore nuit quand les coureurs du 100 km se rassemblent sous l’arche, lampe frontale sur la tête. La caméra les retrouve ensuite au sommet, puis à l’arrivée.",
                       "Les capsules ont été tournées, montées et livrées en quelques heures, pour que le public suive l’aventure pendant qu’elle se déroulait."],
                   en=["Three days of filming in Mont-Tremblant for Boréalys by UTMB. It is still night when the 100 km runners gather under the arch, headlamps on. The camera meets them again at the summit, then at the finish.",
                       "The short films were shot, edited and delivered within hours, so the public could follow the adventure as it unfolded."]),
         videos=[("borealys-depart", "Le départ", "The start"), ("borealys-parcours", "Au sommet", "At the summit"), ("borealys-arrivee", "L’arrivée", "The finish")]),
    dict(slug="workleap", name="Workleap", shape="wide",
         kind=dict(fr="Documentaire de marque", en="Branded documentary"),
         line=dict(fr="Le fondateur Simon De Baene entraîne son équipe jusqu’au marathon. Un portrait de la culture d’entreprise en mouvement.",
                   en="Founder Simon De Baene rallies his team to run a marathon. A portrait of company culture in motion."),
         body=dict(fr=["Une invitation lancée par Simon De Baene devient un mouvement collectif : courir le Marathon de Montréal.",
                       "Le film raconte l’aventure humaine derrière le défi et ce qu’elle révèle de la culture de Workleap : l’entraide, le dépassement de soi et la force du groupe."],
                   en=["An invitation from Simon De Baene turns into a collective movement: running the Montreal Marathon.",
                       "The film tells the human story behind the challenge and what it reveals about Workleap’s culture: people helping each other go further than they thought they could."]),
         video="workleap"),
    dict(slug="harricana", name="Ultra-Trail Harricana", shape="wide",
         kind=dict(fr="Documentaire", en="Documentary"),
         line=dict(fr="Dans les coulisses d’un événement sportif de haut niveau, avec l’équipe médicale qui veille sur les coureurs.",
                   en="Behind the scenes of a top-level sports event, with the medical team watching over the runners."),
         body=dict(fr=["À l’Ultra-Trail Harricana, dans Charlevoix, la caméra suit les interventions de Montagne Explore sur le terrain : une piqûre de guêpe, un genou à bander, un coude disloqué au bas d’un pont.",
                       "Le film montre une expertise essentielle à travers les gestes et les gens qui la portent."],
                   en=["At Ultra-Trail Harricana, in Charlevoix, the camera follows the Montagne Explore team on call: a wasp sting, a knee to wrap, a dislocated elbow at the bottom of a bridge.",
                       "The film shows an essential expertise through the hands and the people behind it."]),
         video="harricana"),
    dict(slug="noemie-bouchard", name="Noémie Bouchard", shape="wide",
         kind=dict(fr="Documentaire", en="Documentary"),
         line=dict(fr="Son Ironman 70.3 à Tremblant, de la préparation aux bras de sa famille.",
                   en="Her Ironman 70.3 in Tremblant, from training to her family’s arms."),
         body=dict(fr=["Le film suit l’athlète Noémie Bouchard dans son parcours vers l’Ironman 70.3 de Tremblant, de sa préparation à la ligne d’arrivée, entourée de sa famille.",
                       "Le projet comprend un documentaire publié sur YouTube et deux courtes vidéos récapitulatives pour ses réseaux sociaux."],
                   en=["The film follows athlete Noémie Bouchard on her way to the Ironman 70.3 in Tremblant, from training to the finish line, surrounded by her family.",
                       "The project includes a documentary published on YouTube and two short recap videos for her social media."]),
         video="noemie-bouchard", youtube="7lxmwqhYYbE"),
    dict(slug="arcteryx", name="Arc’teryx", shape="tall",
         kind=dict(fr="Événement sportif", en="Sports event"),
         line=dict(fr="Suivre les athlètes d’Arc’teryx lors de La Classique Tremblant.",
                   en="Following Arc’teryx athletes at La Classique Tremblant."),
         body=dict(fr=["Au départ, le village est encore aux couleurs de l’automne. Au sommet, les athlètes traversent la neige.",
                       "Le mandat : rester à leur hauteur, à pied et en mouvement, avec des plans verticaux pensés pour les réseaux sociaux."],
                   en=["At the start, the village is still in autumn colours. At the summit, the athletes are crossing snow.",
                       "The brief: keep pace with them, on foot and on the move, with vertical shots made for social media."]),
         loops=["arcteryx-08", "arcteryx-12", "arcteryx-10"]),
    dict(slug="tremblant", name="Tremblant", shape="tall",
         kind=dict(fr="Événement sportif", en="Sports event"),
         line=dict(fr="Promouvoir le shakeout run de Boréalys et faire monter l’engouement avant la grande course.",
                   en="Promoting the Boréalys shakeout run and building excitement ahead of the big race."),
         body=dict(fr=["À Mont-Tremblant, la caméra suit les coureurs du shakeout run de Boréalys : le départ au village, les sentiers en forêt, les rires et les accolades.",
                       "Un récapitulatif vertical d’une trentaine de secondes, pensé pour les réseaux sociaux."],
                   en=["In Mont-Tremblant, the camera follows the runners of the Boréalys shakeout run: the start in the village, the forest trails, the laughs and the hugs.",
                       "A vertical recap of about thirty seconds, made for social media."]),
         video="tremblant", button="play_clip"),
    dict(slug="emma-deguara", name="Emma Deguara", shape="wide",
         kind=dict(fr="Épisode YouTube", en="YouTube episode"),
         line=dict(fr="L’alpiniste lance sa chaîne YouTube et nous embarque avec elle dans ses prochaines grandes aventures.",
                   en="The mountaineer launches her YouTube channel and takes us with her on her next great adventures."),
         body=dict(fr=["Emma Deguara a atteint le sommet de l’Everest. Sur sa chaîne YouTube, elle ouvre maintenant les portes de son quotidien et nous emmène vers ses prochains grands projets.",
                       "La caméra la suit de près : la course du matin dans la neige, la route, puis la scène devant les élèves de la tournée « À chacune son sommet », avec Fillactive."],
                   en=["Emma Deguara has stood on the summit of Everest. On her YouTube channel, she now opens the door to her daily life and takes us toward her next big projects.",
                       "The camera follows her up close: a morning run in the snow, the drive, then the stage in front of students on the “À chacune son sommet” tour, with Fillactive."]),
         video="emma-teaser", youtube="n5O5qZLPawM", button="play_ep", labels=("play_ep", "teaser")),
]
BY = {f["slug"]: f for f in FILMS}


def url(l, slug=None):
    base = "/" if l == "fr" else "/en/"
    if slug == "@work":
        return base + ("realisations/" if l == "fr" else "work/")
    if slug == "@about":
        return base + ("a-propos/" if l == "fr" else "about/")
    if slug == "@contact":
        return base + "contact/"
    return base + (f"films/{slug}/" if slug else "")


def scene(s, cls=""):
    """Extrait plein écran : version verticale sur téléphone, chargé seulement à l'approche."""
    return (f'<div class="bg {cls}"><picture><source media="(max-width: 760px) and (orientation: portrait)" srcset="/media/scenes/{s}-m.jpg">'
            f'<img src="/media/scenes/{s}.jpg" alt="" loading="lazy"></picture>'
            f'<video muted playsinline loop preload="none" data-src="/media/scenes/{s}.mp4" data-m="/media/scenes/{s}-m.mp4" aria-hidden="true" tabindex="-1"></video></div>')


def contact(l):
    """La page contact : à qui on écrit, puis « Parlons-en » et le formulaire ; la ligne et le cercle du portrait se remplissent avec les champs."""
    t = T[l]
    a = t["ask"]
    js = lambda x: escape(json.dumps(x, ensure_ascii=False))
    field = lambda n, tag, extra="", cls="": (f'<div class="field rise{cls}"><label><{tag} name="{n}" id="f-{n}" placeholder=" " required aria-describedby="e-{n}" {extra}>{"</textarea>" if tag == "textarea" else ""}'
                                              f'<span>{a[n]}</span><i aria-hidden="true"></i></label><p class="err" id="e-{n}"></p></div>')
    body = f"""<section class="talk">
  <div class="person rise">
    <div class="portrait"><img src="/media/img/portrait.jpg" width="560" height="560" alt="{t['talk_alt']}" fetchpriority="high"></div>
    <p class="who-is"><strong>Sandrine Lessard</strong><span>{t['role']}</span></p>
    <p class="mail"><a href="mailto:{EMAIL}">{EMAIL}</a><button type="button" class="copy" data-copy="{EMAIL}" data-done="{t['copied']}">{t['copy']}</button></p>
  </div>
  <form id="form" action="{FORM_ENDPOINT or 'mailto:' + EMAIL}" method="post" data-endpoint="{FORM_ENDPOINT}" data-to="{EMAIL}" data-subject="{t['subject']}" data-need="{js(t['need'])}" data-status="{js(t['status'])}" data-topics="{js(t['topics'])}" data-fail="{t['fail']}">
    <div class="talk-head rise">
      <div><h1>{t['start']}<span class="comma" aria-hidden="true">,</span><span class="to" aria-hidden="true"></span></h1>
      <p class="rule" aria-hidden="true"><span>{t['rule'][0]}</span><i></i><span>{t['rule'][1]}</span></p></div>
    </div>
    <div class="fields">
      {field("first", "input", 'autocomplete="given-name"')}
      {field("last", "input", 'autocomplete="family-name"')}
      {field("email", "input", 'type="email" autocomplete="email" inputmode="email"', " wide")}
      {field("message", "textarea", 'rows="5"', " wide")}
    </div>
    <p class="status" role="status"><i aria-hidden="true"></i><span>{t['status'][4]}</span></p>
    <button type="submit" class="btn">{t['send']}</button>
    <div class="sent" hidden>
      <h2 tabindex="-1" data-thanks="{t['thanks']}"></h2>
      <p data-mail="{t['mail_note']}" data-ok="{t['sent']}"></p>
      <div><button type="button" class="btn" data-copy="" data-done="{t['copied']}">{t['copy_msg']}</button> <button type="button" class="edit">{t['edit']}</button></div>
    </div>
  </form>
</section>"""
    page(l, url(l, "@contact")[1:] + "index.html", f"{t['contact']} | SAND Productions", t["desc"], body, slug="@contact", cls="talk-page")


def finale(l, s):
    t = T[l]
    return f"""<section class="contact" id="contact" data-track>
  {scene(s)}
  <div class="contact-text">
    <h2 class="rise">{t['contact_h']}</h2>
    <a class="btn rise" href="{url(l, '@contact')}">{t['start']}</a>
  </div>
</section>"""


def ver(f):
    """Change l'adresse du fichier à chaque modification, pour que personne ne garde une vieille version."""
    return hashlib.md5((ROOT / "assets" / f).read_bytes()).hexdigest()[:8]


def page(l, path, title, desc, body, slug=None, image="noemie-bouchard", cls=""):
    t = T[l]
    alt = url(t["other"], slug)
    home = t["home"]
    cur = lambda x: ' aria-current="page"' if slug == x else ""
    html = f"""<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<link rel="canonical" href="{DOMAIN}{url(l, slug)}">
<link rel="alternate" hreflang="{l}" href="{DOMAIN}{url(l, slug)}">
<link rel="alternate" hreflang="{t['other']}" href="{DOMAIN}{alt}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:image" content="{DOMAIN}/media/img/{image}.jpg">
<meta name="theme-color" content="#283323">
<meta name="version" content="@@VERSION@@">
<link rel="icon" href="/assets/icon-beige.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/DMSans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v={ver("style.css")}">
<script>document.documentElement.classList.add("js")</script>
</head>
<body class="{cls}">
<a class="skip" href="#main">{t['skip']}</a>
<header class="top">
  <a class="mark" href="{home}"><img src="/assets/logo-beige.svg" alt="SAND Productions" width="200" height="59"></a>
  <button type="button" class="burger" aria-expanded="false" aria-controls="menu" aria-label="{t['menu']}"><i></i></button>
  <nav id="menu">
    <a href="{url(l, '@work')}"{cur('@work')}>{t['work']}</a>
    <a href="{url(l, '@about')}"{cur('@about')}>{t['about']}</a>
    <a href="{url(l, '@contact')}"{cur('@contact')}>{t['contact']}</a>
    <a href="{alt}" hreflang="{t['other']}" lang="{t['other']}">{t['other_label']}</a>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer>
  <a class="foot-logo" href="{home}"><img src="/assets/logo-beige.svg" alt="SAND Productions" width="200" height="59"></a>
  <nav aria-label="{t['foot']}">
    <div>
    <a href="{url(l, '@work')}"{cur('@work')}>{t['work']}</a>
    <a href="{url(l, '@about')}"{cur('@about')}>{t['about']}</a>
    <a href="{url(l, '@contact')}"{cur('@contact')}>{t['contact']}</a>
    <a href="{INSTAGRAM}">Instagram</a>
    </div>
  </nav>
  <p><span>© {YEAR}</span> <span>SAND Productions,</span> <span>Montréal</span></p>
</footer>
<script src="/assets/site.js?v={ver("site.js")}" defer></script>
</body>
</html>
"""
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    if l == "fr":  # espace insécable avant : ? ! ; pour ne jamais les laisser seuls en début de ligne
        html = re.sub(r">[^<]+<", lambda m: re.sub(r"(?<=\S) (?=[:?!;](?:\s|<|$))", "\u00a0", m[0]), html)
    html = html.replace("@@VERSION@@", hashlib.md5(html.encode()).hexdigest()[:8])  # voir refresh() dans site.js
    out.write_text(html, encoding="utf-8")


def strip(s):
    """Une bande verticale du mur final, toujours avec la version verticale."""
    v = f"/media/scenes/{s}-m"
    return (f'<div class="bg"><img src="{v}.jpg" alt="" loading="lazy">'
            f'<video muted playsinline loop preload="none" data-src="{v}.mp4" data-m="{v}.mp4" tabindex="-1"></video></div>')


LOGOS = [("northface", "The North Face", 127), ("arcteryx", "Arc’teryx", 127), ("workleap", "Workleap", 168), ("borealys", "Boréalys Mont-Tremblant by UTMB", 127),
         ("harricana", "Événements Harricana", 183), ("tremblant", "Tremblant", 161), ("matelibre", "Mate Libre", 112), ("idolem", "Idolem", 127)]


def home(l):
    t = T[l]
    chapters = "\n".join(
        f'      <li><button type="button" data-start="{start}">{BY[s]["name"]}</button></li>'
        for s, start in CHAPTERS)
    logos = "\n".join(f'    <li><img src="/media/logos/{f}.png" alt="{n}" style="--w:{w}px"></li>' for f, n, w in LOGOS)
    ghost = re.sub(r'alt="[^"]*"', 'alt=""', logos)
    does = "\n".join(
        f'  <article class="svc">\n    {scene(s)}\n    <div class="svc-text"><h3>{a}</h3><p>{b}</p></div>\n  </article>\n  <div class="hold"></div>'
        for s, (a, b) in zip(("workleap", "emma-deguara", "borealys-nuit"), t["do"]))
    body = f"""<section class="hero">
  <video id="hero" muted playsinline loop autoplay preload="auto" poster="/media/img/hero-harricana.jpg" data-end="{HERO_END}" aria-hidden="true" tabindex="-1">
    <source src="/media/hero-harricana-mobile.mp4" type="video/mp4" media="(max-width: 760px) and (orientation: portrait)">
    <source src="/media/hero-harricana.mp4" type="video/mp4">
  </video>
  <div class="hero-text">
    <h1>{t['h1']}</h1>
    <a class="btn" href="{url(l, '@work')}">{t['see']}</a>
  </div>
  <div class="reel">
    <ol id="chapters" aria-label="{t['chapters']}">
{chapters}
    </ol>
    <button type="button" id="toggle" data-pause="{t['pause']}" data-play="{t['play']}" aria-label="{t['pause']}"><i></i></button>
  </div>
</section>

<section class="clients" aria-label="{t['clients']}">
  <div class="belt">
  <ul>
{logos}
  </ul>
  <ul aria-hidden="true">
{ghost}
  </ul>
  <ul aria-hidden="true">
{ghost}
  </ul>
  </div>
</section>

<section class="story" data-track>
  <div class="pin">
    {scene("noemie-bouchard")}
    <h2><span>{t['story'][0]}</span> <span>{t['story'][1]}</span></h2>
  </div>
</section>

<section class="do">
  <div class="svc-name"><h2>{t['do_label']}</h2></div>
{does}
</section>

{finale(l, "hawaii")}"""
    page(l, "index.html" if l == "fr" else "en/index.html", t["title"], t["desc"], body, cls="home")


# Page À propos : Sandrine en action. (fichier, vidéo ou photo, légende, description)
ACTION = [
    ("foret", True, dict(fr="En forêt", en="In the woods"), dict(fr="Sandrine court dans une pinède, caméra en main, à côté d’un coureur", en="Sandrine running through a pine forest, camera in hand, beside a runner")),
    ("gym", True, dict(fr="Au gym", en="At the gym"), dict(fr="Sandrine filme un entraînement, debout sur des caissons de bois", en="Sandrine filming a workout, standing on stacked wooden boxes")),
    ("arrivee", True, dict(fr="À la ligne d’arrivée", en="At the finish line"), dict(fr="Sandrine attend une athlète à l’arrivée de l’Ironman 70.3", en="Sandrine waiting for an athlete at the Ironman 70.3 finish")),
    ("route", True, dict(fr="Sur la route", en="On the road"), dict(fr="Sandrine, accroupie sur la route, filme une cycliste qui passe", en="Sandrine crouching on the road, filming a passing cyclist")),
    ("piste", True, dict(fr="Sur la piste", en="On the track"), dict(fr="Sandrine court sur une piste d’athlétisme en filmant un coureur", en="Sandrine running on a track while filming a runner")),
    ("entrevue", True, dict(fr="En entrevue", en="During an interview"), dict(fr="Sandrine mène une entrevue, assise près des caméras", en="Sandrine leading an interview, seated beside the cameras")),
    ("bateau", True, dict(fr="En mer", en="At sea"), dict(fr="Sandrine filme à bord d’un bateau lancé à pleine vitesse, lunettes de protection sur les yeux", en="Sandrine shooting aboard a speeding boat, goggles on")),
]


def action(l):
    """Bande verticale 9:16 : elle glisse avec le défilement sur ordi, avec le doigt sur écran tactile."""
    t = T[l]
    shots = "".join(
        f'\n      <figure><div class="{"bg" if v else "still"}"><img src="/media/action/{n}.jpg" alt="{alt[l]}" loading="lazy" width="720" height="1280">'
        + (f'<video muted playsinline loop preload="none" data-src="/media/action/{n}.mp4" data-m="/media/action/{n}.mp4" aria-hidden="true" tabindex="-1"></video>' if v else "")
        + f'</div><figcaption>{cap[l]}</figcaption></figure>' for n, v, cap, alt in ACTION)
    return f"""<section class="act" data-track>
  <div class="act-pin">
    <div class="act-move">
      <div class="act-head"><h2>{t['act_h']}</h2><p>{t['act_p']}</p></div>
      <div class="act-row" role="group" aria-label="{t['act_h']}">{shots}
      </div>
    </div>
  </div>
</section>"""


def wordmark():
    """Le logo officiel « SAND » sans symbole (assets/wordmark-beige.svg), une lettre par tracé pour les faire monter une à une."""
    paths = re.findall(r'<path[^>]* d="([^"]+)"', (ROOT / "assets/wordmark-beige.svg").read_text())
    a, s, d, n = paths  # ordre des lettres dans le fichier d'origine
    return ('<svg viewBox="100 98 1802 320" role="img" aria-label="SAND Productions">'
            + "".join(f'<path style="--i:{i}" d="{p}"/>' for i, p in enumerate((s, a, n, d))) + "</svg>")


def about(l):
    t = T[l]
    words = t["us"][0].split()
    line = " ".join(f'<span style="--i:{i / len(words):.3f}">{w}</span>' for i, w in enumerate(words))
    panes = "\n".join(
        f"""      <li class="pane{' on' if i == 0 else ''}" style="--x:{x}">
        {scene(s)}
        <div class="pane-text"><h3><button type="button" aria-expanded="{'true' if i == 0 else 'false'}">{a}</button></h3>
          <div class="pane-more"><div><p>{p}</p><a class="btn" href="{url(l, '@contact')}?projet={k}">{ask}</a></div></div></div>
      </li>""" for i, (s, x, (a, p), ask, k) in enumerate(zip(("harricana", "emma-deguara", "arcteryx"), ("54%", "18%", "72%"), t["do"], t["do_ask"], t["topics"])))
    body = f"""<section class="who" data-track>
  <div class="who-pin">
    {scene("sandrine").replace('alt="" loading="lazy"', f'alt="{t["about_alt"]}" fetchpriority="high"')}
    <div class="who-text">
      <h1>{wordmark()}</h1>
      <p class="who-line">{line}</p>
      <p class="who-place">{t['us'][1]}</p>
    </div>
  </div>
</section>

<section class="offer" data-track>
  <div class="offer-pin">
    <h2>{t['do_label']}</h2>
    <ul class="panes">
{panes}
    </ul>
  </div>
</section>

{action(l)}

{finale(l, "aventure")}"""
    page(l, url(l, "@about")[1:] + "index.html", f"{t['about']} | SAND Productions", t["about_desc"], body, slug="@about", image="founder", cls="about-page")


def reel(l, f):
    """Ce qui joue dans le cinéma quand on clique sur « Voir le film »."""
    t = T[l]
    out = []
    full, short = f.get("labels", ("watch", "recap"))
    if f.get("youtube"):
        out.append(dict(yt=f["youtube"], label=t[full]))
    if f.get("video"):
        out.append(dict(src=f["video"], label=t[short] if f.get("youtube") else f["name"]))
    out += [dict(src=v, label=fr if l == "fr" else en) for v, fr, en in f.get("videos", [])]
    out += [dict(src=v, label=f"{t['clip']} {n}") for n, v in enumerate(f.get("loops", []), 1)]
    return out


def work(l):
    t = T[l]
    rows = []
    for f in FILMS:
        s, films = f["slug"], reel(l, f)
        label = t[f.get("button") or ("play_clips" if f.get("videos") or f.get("loops") else "play_film")]
        first = films[0]  # sans JavaScript, le bouton mène directement à la vidéo
        href = f"https://www.youtube.com/watch?v={first['yt']}" if "yt" in first else f"/media/films/{first['src']}.mp4"
        acts = f'<a class="btn" href="{href}" data-films="{escape(json.dumps(films, ensure_ascii=False))}" data-title="{f["name"]}">{label}</a>'
        rows.append(f"""<section class="work" id="{s}" data-track>
  {scene(s)}
  <div class="work-text">
    <p class="kind">{f['kind'][l]}</p>
    <h2>{f['name']}</h2>
    <p class="line">{f['line'][l]}</p>
    <p class="acts">{acts}</p>
  </div>
</section>""")
    index = "".join(f'<li><a href="#{f["slug"]}">{f["name"]}</a></li>' for f in FILMS)
    body = f"""<nav class="index" aria-label="{t['work']}"><h1>{t['work']}</h1><ol>{index}</ol></nav>
{chr(10).join(rows)}
<section class="end">
  <div class="strips" aria-hidden="true">{"".join(strip(f["slug"]) for f in FILMS)}</div>
  <div class="end-text">
    <h2><span>{t['story'][0]}</span> <span>{t['story'][1]}</span></h2>
    <a class="btn" href="{url(l, '@contact')}">{t['cta']}</a>
  </div>
</section>
<dialog class="cinema" id="cinema"><button type="button" class="x" aria-label="{t['close']}"></button><div class="screen"></div><div class="tabs"></div></dialog>"""
    page(l, url(l, "@work")[1:] + "index.html", f"{t['work']} | SAND Productions", t["desc"], body, slug="@work", cls="works")


def moved(l, f):
    """Les anciennes pages de projet renvoient à la réalisation correspondante."""
    to = f"{url(l, '@work')}#{f['slug']}"
    out = ROOT / ("" if l == "fr" else "en") / "films" / f["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"""<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<title>{f['name']} | SAND Productions</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{DOMAIN}{url(l, '@work')}">
<meta http-equiv="refresh" content="0; url={to}">
</head>
<body><p><a href="{to}">{f['name']}</a></p></body>
</html>
""", encoding="utf-8")


for lang in T:
    home(lang)
    work(lang)
    about(lang)
    contact(lang)
    for fl in FILMS:
        moved(lang, fl)

t = T["fr"]
page("fr", "404.html", "SAND Productions", t["notfound"],
     f'<section class="lost"><h1>{t["notfound"]}</h1><p lang="en">{T["en"]["notfound"]}</p><p><a class="btn" href="/">{t["gohome"]}</a></p></section>', cls="inner")
urls = [url(l, x) for l in T for x in (None, "@work", "@about", "@contact")]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + "".join(f"  <url><loc>{DOMAIN}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
print(len(urls) + 1, "pages")
