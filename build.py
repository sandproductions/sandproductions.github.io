#!/usr/bin/env python3
"""Génère les pages du site SAND Productions (français à la racine, anglais dans /en/).

Modifier les textes ici, puis lancer :  python3 build.py
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
DOMAIN = "https://sandproductions.com"
EMAIL = "hello@sandproductions.com"
INSTAGRAM = "https://www.instagram.com/sandrine__lessard/"
# Adresse d'un service de formulaire (ex. Formspree). Vide = le bouton ouvre un courriel déjà rempli.
FORM_ENDPOINT = ""

# Moment (en secondes) où chaque projet commence dans media/hero.mp4
CHAPTERS = [("borealys", 0), ("workleap", 6.96), ("harricana", 10.88), ("noemie-bouchard", 14.79), ("arcteryx", 19.88), ("tremblant", 24.75), ("emma-deguara", 28.67)]
HERO_END = 34.04

T = {
    "fr": dict(
        lang="fr", other="en", other_label="English", home="/", films="Films", about="À propos", contact="Contact",
        skip="Aller au contenu",
        title="SAND Productions | Documentaires de marque à Montréal",
        desc="Sandrine Lessard réalise des documentaires de marque sur des athlètes, des équipes et des entreprises. SAND Productions, Montréal.",
        h1="Des documentaires de marque, tournés au cœur de l’action.",
        cta="Parle-moi de ton projet", pause="Mettre la vidéo en pause", play="Lire la vidéo",
        chapters="Projets dans la vidéo",
        films_h="Films",
        films_p="Des athlètes, des équipes et des événements, suivis de près.",
        soon_h="Bientôt : Erika Drolet",
        soon_p="Une nouvelle athlète à suivre. Le film est en préparation.",
        do_h="Ta marque a une histoire. Allons la filmer.",
        do=[("Documentaire de marque", "Un film sur une personne, une équipe, une athlète ou un défi qui montre ce que ta marque défend. Je mène les entrevues, je tourne sur le terrain et je monte le film."),
            ("Série et épisodes", "Une histoire racontée en plusieurs épisodes, pour que les gens s’attachent à ton univers et veuillent voir la suite."),
            ("Couverture d’événements sportifs", "Des capsules tournées, montées et livrées pendant que la course se déroule encore.")],
        about_h="Je m’appelle Sandrine. SAND, c’est moi derrière la caméra.",
        about_p=["Je suis filmmaker à Montréal. Je travaille avec des athlètes et avec des marques qui veulent raconter une vraie histoire plutôt qu’une publicité de plus.",
                 "Mon point de départ, c’est la connexion : comprendre ton univers, bâtir la confiance et te rejoindre là où tu es dans ton élément. Quand un projet demande une plus grande équipe, je m’entoure d’autres vidéastes."],
        about_alt="Sandrine Lessard filme une athlète à la ligne d’arrivée de l’Ironman 70.3 Mont-Tremblant",
        contact_h="Parle-moi de ton projet",
        contact_p="Quelques lignes suffisent. Tu peux aussi m’écrire directement à",
        name="Nom", email="Courriel", kind="Type de projet", message="Ton projet",
        kinds=["Documentaire de marque", "Série et épisodes", "Couverture d’événement sportif", "Autre"],
        hint="Qui on filme, où, et vers quelle date ?",
        send="Envoyer", mail_note="Le bouton ouvre ton application de courriel, avec ton message déjà écrit.",
        sent="Merci, ton message est envoyé.", fail="Le message n’est pas parti. Écris-moi à " + EMAIL + ".",
        next="Film suivant", back="Tous les films", watch="Voir le documentaire", photo="",
        subject="Projet de film", notfound="Cette page n’existe pas.", gohome="Retour à l’accueil"),
    "en": dict(
        lang="en", other="fr", other_label="Français", home="/en/", films="Films", about="About", contact="Contact",
        skip="Skip to content",
        title="SAND Productions | Branded documentaries in Montreal",
        desc="Sandrine Lessard directs branded documentaries about athletes, teams and companies. SAND Productions, Montreal.",
        h1="Branded documentaries, shot in the middle of the action.",
        cta="Tell me about your project", pause="Pause video", play="Play video",
        chapters="Projects in the video",
        films_h="Films",
        films_p="Athletes, teams and events, followed up close.",
        soon_h="Coming soon: Erika Drolet",
        soon_p="A new athlete to follow. The film is in the works.",
        do_h="Your brand has a story. Let’s go film it.",
        do=[("Branded documentary", "A film about a person, a team, an athlete or a challenge that shows what your brand stands for. I run the interviews, shoot in the field and edit the film."),
            ("Series and episodes", "One story told over several episodes, so people get attached to your world and want to see what happens next."),
            ("Sports event coverage", "Short films shot, edited and delivered while the race is still running.")],
        about_h="I’m Sandrine. SAND is me, behind the camera.",
        about_p=["I’m a filmmaker based in Montreal. I work with athletes, and with brands that would rather tell a true story than make another ad.",
                 "I start with connection: understanding your world, building trust and meeting you where you’re in your element. When a project needs a bigger crew, I bring in other filmmakers."],
        about_alt="Sandrine Lessard filming an athlete at the Ironman 70.3 Mont-Tremblant finish line",
        contact_h="Tell me about your project",
        contact_p="A few lines are enough. You can also write to me directly at",
        name="Name", email="Email", kind="Type of project", message="Your project",
        kinds=["Branded documentary", "Series and episodes", "Sports event coverage", "Other"],
        hint="Who are we filming, where, and around what date?",
        send="Send", mail_note="The button opens your email app with your message already written.",
        sent="Thank you, your message was sent.", fail="The message did not go through. Write to me at " + EMAIL + ".",
        next="Next film", back="All films", watch="Watch the documentary", photo="",
        subject="Film project", notfound="This page doesn’t exist.", gohome="Back to home"),
}

# shape : "wide" (16:9) ou "tall" (vertical)
FILMS = [
    dict(slug="borealys", name="Boréalys by UTMB", shape="wide",
         kind=dict(fr="Événement sportif", en="Sports event"),
         line=dict(fr="Du départ dans le noir à la ligne d’arrivée en plein jour.",
                   en="From a start in the dark to the finish line in broad daylight."),
         body=dict(fr=["Pour Boréalys by UTMB, à Mont-Tremblant, j’ai tourné pendant trois jours. Il fait encore nuit quand les coureurs du 100 km se rassemblent sous l’arche, lampe frontale sur la tête. Je les retrouve ensuite au sommet, puis à l’arrivée.",
                       "Les capsules ont été tournées, montées et livrées en quelques heures, pour que le public suive l’aventure pendant qu’elle se déroulait."],
                   en=["For Boréalys by UTMB, in Mont-Tremblant, I filmed for three days. It is still night when the 100 km runners gather under the arch, headlamps on. I meet them again at the summit, then at the finish.",
                       "The short films were shot, edited and delivered within hours, so the public could follow the adventure as it unfolded."]),
         videos=[("borealys-depart", "Le départ", "The start"), ("borealys-parcours", "Au sommet", "At the summit"), ("borealys-arrivee", "L’arrivée", "The finish")]),
    dict(slug="workleap", name="Workleap", shape="wide",
         kind=dict(fr="Documentaire de marque", en="Branded documentary"),
         line=dict(fr="Une invitation du patron, et toute une équipe au Marathon de Montréal.",
                   en="One invitation from the boss, and a whole team at the Montreal Marathon."),
         body=dict(fr=["Une invitation lancée par Simon De Baene devient un mouvement collectif : courir le Marathon de Montréal.",
                       "Le film raconte l’aventure humaine derrière le défi et ce qu’elle révèle de la culture de Workleap : l’entraide, le dépassement de soi et la force du groupe."],
                   en=["An invitation from Simon De Baene turns into a collective movement: running the Montreal Marathon.",
                       "The film tells the human story behind the challenge and what it reveals about Workleap’s culture: people helping each other go further than they thought they could."]),
         video="workleap"),
    dict(slug="harricana", name="Ultra-Trail Harricana", shape="wide",
         kind=dict(fr="Documentaire", en="Documentary"),
         line=dict(fr="Une journée avec l’équipe médicale qui veille sur les coureurs.",
                   en="A day with the medical team watching over the runners."),
         body=dict(fr=["À l’Ultra-Trail Harricana, dans Charlevoix, j’ai suivi les interventions de Montagne Explore sur le terrain : une piqûre de guêpe, un genou à bander, un coude disloqué au bas d’un pont.",
                       "Le film montre une expertise essentielle à travers les gestes et les gens qui la portent."],
                   en=["At Ultra-Trail Harricana, in Charlevoix, I followed the Montagne Explore team on call: a wasp sting, a knee to wrap, a dislocated elbow at the bottom of a bridge.",
                       "The film shows an essential expertise through the hands and the people behind it."]),
         video="harricana"),
    dict(slug="noemie-bouchard", name="Noémie Bouchard", shape="wide",
         kind=dict(fr="Documentaire", en="Documentary"),
         line=dict(fr="Son Ironman 70.3 à Tremblant, de la préparation aux bras de sa famille.",
                   en="Her Ironman 70.3 in Tremblant, from training to her family’s arms."),
         body=dict(fr=["J’ai suivi l’athlète Noémie Bouchard dans son parcours vers l’Ironman 70.3 de Tremblant, de sa préparation à la ligne d’arrivée, entourée de sa famille.",
                       "Le projet comprend un documentaire publié sur YouTube et deux courtes vidéos récapitulatives pour ses réseaux sociaux."],
                   en=["I followed athlete Noémie Bouchard on her way to the Ironman 70.3 in Tremblant, from training to the finish line, surrounded by her family.",
                       "The project includes a documentary published on YouTube and two short recap videos for her social media."]),
         video="noemie-bouchard", youtube="7lxmwqhYYbE"),
    dict(slug="arcteryx", name="Arc’teryx", shape="tall",
         kind=dict(fr="Événement sportif", en="Sports event"),
         line=dict(fr="La Classique, à Mont-Tremblant, de l’automne au village à la neige au sommet.",
                   en="La Classique in Mont-Tremblant, from autumn in the village to snow at the summit."),
         body=dict(fr=["Au départ de La Classique, le village est encore aux couleurs de l’automne. Au sommet, les coureurs traversent la neige.",
                       "J’ai suivi la course à pied et en mouvement, avec des plans verticaux pensés pour les réseaux sociaux."],
                   en=["At the start of La Classique, the village is still in autumn colours. At the summit, runners are crossing snow.",
                       "I followed the race on foot and on the move, with vertical shots made for social media."]),
         loops=["arcteryx-08", "arcteryx-12", "arcteryx-10"]),
    dict(slug="tremblant", name="Tremblant", shape="tall",
         kind=dict(fr="Événement sportif", en="Sports event"),
         line=dict(fr="Du village aux sentiers, une course d’échauffement au pied de la montagne.",
                   en="From the village to the trails, a warm-up run at the foot of the mountain."),
         body=dict(fr=["À Mont-Tremblant, j’ai suivi les coureurs du shakeout run de Boréalys : le départ au village, les sentiers en forêt, les rires et les accolades.",
                       "Un récapitulatif vertical d’une trentaine de secondes, pensé pour les réseaux sociaux."],
                   en=["In Mont-Tremblant, I followed the runners of the Boréalys shakeout run: the start in the village, the forest trails, the laughs and the hugs.",
                       "A vertical recap of about thirty seconds, made for social media."]),
         video="tremblant"),
    dict(slug="emma-deguara", name="Emma Deguara", shape="wide",
         kind=dict(fr="Série documentaire", en="Documentary series"),
         line=dict(fr="Après l’Everest, elle va à la rencontre des filles dans les écoles.",
                   en="After Everest, she goes to meet girls in their schools."),
         body=dict(fr=["Emma Deguara a atteint le sommet de l’Everest. Avec la tournée « À chacune son sommet » et Fillactive, elle va maintenant dans les écoles parler de défis, de peur et de confiance.",
                       "Je la suis au quotidien : la course du matin dans la neige, la route, puis la scène devant les élèves."],
                   en=["Emma Deguara has stood on the summit of Everest. With Fillactive and the “À chacune son sommet” tour, she now visits schools to talk about challenge, fear and confidence.",
                       "I follow her through the day: a morning run in the snow, the drive, then the stage in front of the students."]),
         stills=["emma-deguara", "emma-conference"]),
]
BY = {f["slug"]: f for f in FILMS}


def url(l, slug=None):
    base = "/" if l == "fr" else "/en/"
    return base + (f"films/{slug}/" if slug else "")


def page(l, path, title, desc, body, slug=None, image="noemie-bouchard", cls=""):
    t = T[l]
    alt = url(t["other"], slug)
    home = t["home"]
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
<link rel="icon" href="/assets/icon-beige.svg" type="image/svg+xml">
<link rel="preload" href="/assets/fonts/DMSans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
</head>
<body class="{cls}">
<a class="skip" href="#main">{t['skip']}</a>
<header class="top">
  <a class="mark" href="{home}"><img src="/assets/logo-beige.svg" alt="SAND Productions" width="200" height="59"></a>
  <nav>
    <a href="{home}#films">{t['films']}</a>
    <a href="{home}#about">{t['about']}</a>
    <a href="{home}#contact">{t['contact']}</a>
    <a href="{alt}" hreflang="{t['other']}" lang="{t['other']}">{t['other_label']}</a>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer>
  <img src="/assets/logo-primary-beige.svg" alt="SAND" width="150" height="110">
  <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p><a href="{INSTAGRAM}">Instagram</a></p>
  <p>Montréal, Québec</p>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def card(l, f):
    s = f["slug"]
    start = dict(CHAPTERS)[s]
    keys = [c[1] for c in CHAPTERS] + [HERO_END]
    end = keys[keys.index(start) + 1]
    return f"""    <li class="film {f['shape']} f-{s}">
      <a href="{url(l, s)}">
        <span class="frame"><img src="/media/img/{s}.jpg" alt="" loading="lazy"><video muted playsinline loop preload="none" data-src="/media/clips/{s}.mp4"></video></span>
        <h3>{f['name']}</h3>
        <p>{f['line'][l]}</p>
      </a>
    </li>"""


def home(l):
    t = T[l]
    chapters = "\n".join(
        f'      <li><button type="button" data-start="{start}" data-href="{url(l, s)}">{BY[s]["name"]}</button></li>'
        for s, start in CHAPTERS)
    does = "\n".join(f"    <div><h3>{a}</h3><p>{b}</p></div>" for a, b in t["do"])
    opts = "".join(f"<option>{k}</option>" for k in t["kinds"])
    body = f"""<section class="hero">
  <video id="hero" muted playsinline loop autoplay preload="auto" poster="/media/img/hero.jpg" data-end="{HERO_END}" aria-hidden="true" tabindex="-1">
    <source src="/media/hero-mobile.mp4" type="video/mp4" media="(max-width: 760px) and (orientation: portrait)">
    <source src="/media/hero.mp4" type="video/mp4">
  </video>
  <div class="hero-text">
    <h1>{t['h1']}</h1>
    <a class="btn" href="#contact">{t['cta']}</a>
  </div>
  <div class="reel">
    <ol id="chapters" aria-label="{t['chapters']}">
{chapters}
    </ol>
    <button type="button" id="toggle" data-pause="{t['pause']}" data-play="{t['play']}" aria-label="{t['pause']}"><i></i></button>
  </div>
</section>

<section class="films" id="films">
  <div class="intro"><h2>{t['films_h']}</h2><p>{t['films_p']}</p></div>
  <ul>
{chr(10).join(card(l, f) for f in FILMS)}
    <li class="soon"><h3>{t['soon_h']}</h3><p>{t['soon_p']}</p></li>
  </ul>
</section>

<section class="do">
  <h2>{t['do_h']}</h2>
  <div class="do-list">
{does}
  </div>
</section>

<section class="about" id="about">
  <img src="/media/img/sandrine.jpg" alt="{t['about_alt']}" loading="lazy">
  <div>
    <h2>{t['about_h']}</h2>
    {''.join(f'<p>{p}</p>' for p in t['about_p'])}
  </div>
</section>

<section class="contact" id="contact">
  <div>
    <h2>{t['contact_h']}</h2>
    <p>{t['contact_p']} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </div>
  <form id="form" action="{FORM_ENDPOINT or 'mailto:' + EMAIL}" method="post" data-endpoint="{FORM_ENDPOINT}" data-to="{EMAIL}" data-subject="{t['subject']}" data-sent="{t['sent']}" data-fail="{t['fail']}">
    <label>{t['name']}<input name="name" autocomplete="name" required></label>
    <label>{t['email']}<input name="email" type="email" autocomplete="email" required></label>
    <label>{t['kind']}<select name="kind">{opts}</select></label>
    <label>{t['message']}<textarea name="message" rows="5" placeholder="{t['hint']}" required></textarea></label>
    <button class="btn" type="submit">{t['send']}</button>
    <p class="note" role="status">{'' if FORM_ENDPOINT else t['mail_note']}</p>
  </form>
</section>"""
    page(l, "index.html" if l == "fr" else "en/index.html", t["title"], t["desc"], body, cls="home")


def film(l, i, f):
    t, s = T[l], f["slug"]
    nxt = FILMS[(i + 1) % len(FILMS)]
    media = ""
    if f.get("youtube"):
        media += f'<div class="embed"><iframe src="https://www.youtube-nocookie.com/embed/{f["youtube"]}?rel=0" title="{t["watch"]}: {f["name"]}" loading="lazy" allow="fullscreen; picture-in-picture" allowfullscreen></iframe></div>\n'
    if f.get("video"):
        media += f'<video class="player {f["shape"]}" controls playsinline preload="none" poster="/media/img/{s}.jpg" src="/media/films/{f["video"]}.mp4"></video>\n'
    if f.get("videos"):
        media += '<div class="trio">' + "".join(
            f'<figure><video controls playsinline preload="none" poster="/media/img/{v}.jpg" src="/media/films/{v}.mp4" aria-label="{fr if l == "fr" else en}"></video><figcaption>{fr if l == "fr" else en}</figcaption></figure>' for v, fr, en in f["videos"]) + "</div>\n"
    if f.get("loops"):
        media += '<div class="loops">' + "".join(
            f'<video class="loop" muted playsinline loop preload="none" poster="/media/img/{v}.jpg" src="/media/films/{v}.mp4" aria-hidden="true"></video>' for v in f["loops"]) + "</div>\n"
    if f.get("stills"):
        media += f'<video class="player wide loop" muted playsinline loop preload="none" poster="/media/img/{f["stills"][0]}.jpg" src="/media/clips/{s}.mp4" aria-hidden="true"></video>\n'
        media += "".join(f'<img class="still" src="/media/img/{x}.jpg" alt="{f["name"]}" loading="lazy">' for x in f["stills"][1:])
    body = f"""<article class="film-page">
  <div class="film-head">
    <h1>{f['name']}</h1>
    <p class="lead">{f['line'][l]}</p>
  </div>
  <div class="media {f['shape']}">
{media}  </div>
  <div class="film-body">
    <p class="kind">{f['kind'][l]}</p>
    <div>{''.join(f'<p>{p}</p>' for p in f['body'][l])}
    <p><a class="btn" href="{t['home']}#contact">{t['cta']}</a></p></div>
  </div>
</article>
<nav class="next">
  <a class="next-film" href="{url(l, nxt['slug'])}"><img src="/media/img/{nxt['slug']}.jpg" alt="" loading="lazy"><span>{t['next']}<strong>{nxt['name']}</strong></span></a>
  <a class="all" href="{t['home']}#films">{t['back']}</a>
</nav>"""
    page(l, ("" if l == "fr" else "en/") + f"films/{s}/index.html", f"{f['name']} | SAND Productions", f["line"][l], body, slug=s, image=s, cls="inner")


for lang in T:
    home(lang)
    for n, fl in enumerate(FILMS):
        film(lang, n, fl)

t = T["fr"]
page("fr", "404.html", "SAND Productions", t["notfound"],
     f'<section class="lost"><h1>{t["notfound"]}</h1><p lang="en">{T["en"]["notfound"]}</p><p><a class="btn" href="/">{t["gohome"]}</a></p></section>', cls="inner")
urls = [url(l) for l in T] + [url(l, f["slug"]) for l in T for f in FILMS]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + "".join(f"  <url><loc>{DOMAIN}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
print(len(urls) + 1, "pages")
