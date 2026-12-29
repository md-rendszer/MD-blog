"""A négy nyelvű kezdőoldal (/, /ro/, /sk/, /en/) és az idegen nyelvű írások listái.

A kinézet az mdmegvalositorendszer.hu kezdőoldalát követi, a szöveg Máté Domokos személyes
oldaláé (jóváhagyva: 2026. december 25.). A számok és a kártyák minden építéskor frissülnek.
A build_site.py hívja; a `b` paraméter maga a build_site modul.
"""
import hashlib
import html
import math
from pathlib import Path

import filmek_forditas
import kereso
import temak_forditas

LISTAK = {"hu": "/blog/", "ro": "/ro/scrieri/", "sk": "/sk/texty/", "en": "/en/writings/"}
KEZDOLAPOK = {"hu": "/", "ro": "/ro/", "sk": "/sk/", "en": "/en/"}
# A központi oldal Fogalomtára az adott nyelven; a Gyakori kérdések oldal is.
FOGALOMTAR = {"ro": ("ro/glosar/", "Glosar MD"), "sk": ("sk/slovnik-pojmov/", "Slovník pojmov MD"), "en": ("en/glossary/", "MD Glossary")}
GYIK = {"ro": ("ro/intrebari-frecvente/", "Întrebări frecvente"), "sk": ("sk/caste-otazky/", "Časté otázky"), "en": ("en/faq/", "FAQ")}
# Oldalak, amelyeknek van saját nyelvű változata (CONTENT/forditasok/<slug>.<nyelv>.md).
OLDALAK = {
    "/rolam/": {"hu": "/rolam/", "ro": "/ro/despre-mine/", "sk": "/sk/o-mne/", "en": "/en/about-me/"},
    "/kapcsolat/": {"hu": "/kapcsolat/", "ro": "/ro/contact/", "sk": "/sk/kontakt/", "en": "/en/contact/"},
    "/filmek/": {"hu": "/filmek/", "ro": "/ro/filme/", "sk": "/sk/filmy/", "en": "/en/films/"},
    "/adatkezelesi-tajekoztato/": {
        "hu": "/adatkezelesi-tajekoztato/", "ro": "/ro/date-personale/", "sk": "/sk/ochrana-osobnych-udajov/", "en": "/en/privacy/",
    },
    "/kereses/": kereso.UTAK,
    **temak_forditas.cimek(),
}
UTAM = "ujrakezdes-66-evesen-abbol-amim-van"  # a „Ki vagyok?” rész végén ajánlott írás
OLDALANKENT = 20
LAPOZO = {
    "ro": ("← Scrieri mai noi", "Scrieri mai vechi →", "pagina {n}"),
    "sk": ("← Novšie texty", "Staršie texty →", "strana {n}"),
    "en": ("← Newer writings", "Older writings →", "page {n}"),
}
HONAPOK = {
    "ro": "ianuarie februarie martie aprilie mai iunie iulie august septembrie octombrie noiembrie decembrie".split(),
    "sk": "januára februára marca apríla mája júna júla augusta septembra októbra novembra decembra".split(),
    "en": "January February March April May June July August September October November December".split(),
}
# `*` = az adott nyelvű írások listája; a `hu` kulcs a csak magyarul meglévő oldalak jelölése.
SZOVEGEK = {
'hu':dict(sub='Személyes oldal · Írások',menu=[('Írások','/blog/'),('Témák','/temak/'),('Filmek','/filmek/'),('Rólam','/rolam/'),('Online közösségeim','/online-kozossegeim/'),('Ajánlott','/ajanlott/'),('Kapcsolat','/kapcsolat/')],hu='',
 cta='Olvass bele',eye='SZEMÉLYES OLDAL',tag='Írások az útról, hazafelé.',btn='Olvasd el a legfrissebb írást',
 neye='MILYEN NYELVEN OLVASHATSZ?',note='Minden írás magyarul születik. A fordítás román, szlovák és angol nyelvre folyamatosan halad. Köszönjük a türelmedet!',cnt='Eddig {n} írás olvasható magyarul, ebből {t} románul, szlovákul és angolul is.',
 h1='Ismerős?',p1=['Lehet, hogy egy bukás után vagy. Lehet, hogy azt hiszed, neked már késő. Vagy csak annyit érzel, hogy valami nincs a helyén, és nincs kivel beszélned róla.','Én is álltam ott. Ezért írok: hogy legyen mibe kapaszkodnod, amikor te állsz ott.'],
 h2='Ki vagyok?',p2=['Máté Domokos vagyok. Nyugdíjas, aki teljes munkaidőben személy- és vagyonőrként dolgozik. Férj, apa és ötszörös nagyapa.','Harminc éven át olvastam az emberről, a lélekről és a siker törvényeiről. Volt nagy bukásom is, annak minden tanulságával. Semmi nem veszett el belőle: mind anyag lett ahhoz, amit most építek.','Nem vagyok tanító, sem mester, sem guru. Nem fentről beszélek, hanem melletted megyek.'],l2='Olvasd el az utamat: Újrakezdés 66 évesen →',
 q='Tedd meg, amit itt és most képes vagy megtenni.',h3='Miről írok?',p3='Olyan kérdésekről, amelyekkel a mindennapokban találkozol. Válaszd azt, amelyik most a tiéd.',
 topics=[('Ego, elme, belső hang','ha a fejedben szóló hang nem hagy nyugodni.','ego-es-elme'),('Önismeret és jelenlét','ha azt kérdezed, ki vagy valójában.','onismeret-es-jelenlet'),('Méltóság és újrakezdés','ha hibát cipelsz, vagy szégyent érzel.','meltosag-es-ujrakezdes'),('Kapcsolatok és konfliktusok','ha haraggal, vitával vagy magánnyal küzdesz.','kapcsolatok-es-konfliktusok'),('Felelősség és napi gyakorlat','ha tudod, mi lenne jó, mégsem teszed.','felelosseg-es-napi-gyakorlat'),('Társadalom, pénz, technológia','ha tisztábban szeretnéd látni a világot.','tarsadalom-penz-technologia')],l3='Nézd meg az összes témát →',
 h4='Filmek, amelyek megtartanak',p4='Filmek és sorozatok a tisztességről, a méltóságról és a hazatalálásról. Mindegyikhez írást is találsz.',l4='Válassz a filmek közül →',
 h5='Az út, amelyet összegyűjtöttem',p5='Az írások mögött egy egész út áll: az MD Megvalósító Rendszer – Újjászületési és Helyreállítási Program. Nem én találtam ki. Összegyűjtöttem és rendszereztem, amit az előttünk járt emberek leírtak arról, hogyan élhet az ember a REND szerint.',l5='Ismerd meg az MD Megvalósító Rendszert →',
 h6='Legfrissebb írások',p6='Amit útközben lejegyzek: kérdések, felismerések, történetek.',all='Minden írás →',
 close='Itt vagyok. Írj, ha szólnál hozzám.',cb='Írj nekem',foot='Személyes oldal és írások',fl=[('Rólam','/rolam/'),('Kapcsolat','/kapcsolat/')],prog='MD Megvalósító Rendszer',priv='Adatkezelési tájékoztató',rights='Minden jog fenntartva.',m='Menü'),
'ro':dict(sub='Pagină personală · Scrieri',menu=[('Scrieri','*'),('Teme','/temak/'),('Filme','/filmek/'),('Despre mine','/rolam/'),('Contact','/kapcsolat/')],hu=' (HU)',
 cta='Citește',eye='PAGINĂ PERSONALĂ',tag='Scrieri de pe drumul spre casă.',btn='Citește cea mai nouă scriere',
 neye='ÎN CE LIMBĂ POȚI CITI?',note='Toate scrierile se nasc în limba maghiară. Traducerea lor în română, slovacă și engleză continuă permanent. Îți mulțumim pentru răbdare!',cnt='Până acum poți citi {t} de scrieri în limba română.',
 h1='Îți sună cunoscut?',p1=['Poate că ai trecut printr-un eșec. Poate crezi că pentru tine e prea târziu. Sau simți doar că ceva nu e la locul lui și nu ai cu cine să vorbești despre asta.','Și eu am stat acolo. De aceea scriu: ca să ai de ce te ține atunci când tu ești cel care stă acolo.'],
 h2='Cine sunt?',p2=['Sunt Máté Domokos. Pensionar care lucrează cu normă întreagă ca agent de pază și protecție. Soț, tată și bunic a cinci nepoți.','Timp de treizeci de ani am citit despre om, despre suflet și despre legile succesului. Am avut și un mare eșec, cu toate învățămintele lui. Nimic nu s-a pierdut: totul a devenit material pentru ceea ce construiesc acum.','Nu sunt învățător, nu sunt maestru, nu sunt guru. Nu vorbesc de sus, ci merg alături de tine.'],l2='Citește drumul meu: Un nou început la 66 de ani →',
 q='Fă ceea ce ești în stare să faci aici și acum.',h3='Despre ce scriu?',p3='Despre întrebări pe care le întâlnești în fiecare zi.',
 topics=[('Ego, minte, voce interioară','dacă vocea din mintea ta nu-ți dă pace.','ego-es-elme'),('Cunoaștere de sine și prezență','dacă te întrebi cine ești cu adevărat.','onismeret-es-jelenlet'),('Demnitate și un nou început','dacă porți o greșeală sau simți rușine.','meltosag-es-ujrakezdes'),('Relații și conflicte','dacă te lupți cu mânia, cearta sau singurătatea.','kapcsolatok-es-konfliktusok'),('Responsabilitate și practică zilnică','dacă știi ce ar fi bine, dar nu faci.','felelosseg-es-napi-gyakorlat'),('Societate, bani, tehnologie','dacă vrei să vezi lumea mai limpede.','tarsadalom-penz-technologia')],l3='Vezi toate temele →',
 h4='Filme care te țin',p4='Filme și seriale despre cinste, demnitate și întoarcerea acasă. Scrierile despre filme sunt deocamdată în limba maghiară.',l4='Vezi filmele →',
 h5='Drumul pe care l-am adunat',p5='În spatele scrierilor stă un drum întreg: Sistemul de Realizare MD – Programul de Renaștere și Restaurare. Nu eu l-am inventat. Am adunat și am rânduit ceea ce au scris oamenii care au mers înaintea noastră despre cum poate trăi omul după ORDINE.',l5='Descoperă Sistemul de Realizare MD →',
 h6='Cele mai noi scrieri',p6='Ce notez pe drum: întrebări, recunoașteri, povești.',all='Toate scrierile →',
 close='Sunt aici. Scrie-mi dacă vrei să-mi spui ceva.',cb='Scrie-mi',foot='Pagină personală și scrieri',fl=[('Despre mine','/rolam/'),('Contact','/kapcsolat/')],prog='Sistemul de Realizare MD',priv='Informare privind datele personale',rights='Toate drepturile rezervate.',m='Meniu'),
'sk':dict(sub='Osobná stránka · Texty',menu=[('Texty','*'),('Témy','/temak/'),('Filmy','/filmek/'),('O mne','/rolam/'),('Kontakt','/kapcsolat/')],hu=' (HU)',
 cta='Začítaj sa',eye='OSOBNÁ STRÁNKA',tag='Texty z cesty domov.',btn='Prečítaj si najnovší text',
 neye='V AKOM JAZYKU MÔŽEŠ ČÍTAŤ?',note='Všetky texty vznikajú v maďarčine. Ich preklad do rumunčiny, slovenčiny a angličtiny priebežne pokračuje. Ďakujeme ti za trpezlivosť!',cnt='Počet textov, ktoré si už môžeš prečítať po slovensky: {t}.',
 h1='Je ti to povedomé?',p1=['Možno máš za sebou krach. Možno si myslíš, že pre teba je už neskoro. Alebo len cítiš, že niečo nie je na svojom mieste, a nemáš sa o tom s kým porozprávať.','Aj ja som tam stál. Preto píšem: aby si sa mal čoho zachytiť, keď tam stojíš ty.'],
 h2='Kto som?',p2=['Som Máté Domokos. Dôchodca, ktorý na plný úväzok pracuje ako strážnik osôb a majetku. Manžel, otec a starý otec piatich vnúčat.','Tridsať rokov som čítal o človeku, o duši a o zákonoch úspechu. Zažil som aj veľký krach so všetkými jeho poučeniami. Nič sa nestratilo: všetko sa stalo materiálom pre to, čo teraz budujem.','Nie som učiteľ, ani majster, ani guru. Nehovorím zhora, ale kráčam vedľa teba.'],l2='Prečítaj si moju cestu: Nový začiatok v 66 rokoch →',
 q='Urob to, čo tu a teraz dokážeš urobiť.',h3='O čom píšem?',p3='O otázkach, s ktorými sa stretávaš každý deň.',
 topics=[('Ego, myseľ, vnútorný hlas','ak ti hlas v hlave nedá pokoj.','ego-es-elme'),('Sebapoznanie a prítomnosť','ak sa pýtaš, kto naozaj si.','onismeret-es-jelenlet'),('Dôstojnosť a nový začiatok','ak nesieš chybu alebo cítiš hanbu.','meltosag-es-ujrakezdes'),('Vzťahy a konflikty','ak zápasíš s hnevom, hádkou alebo samotou.','kapcsolatok-es-konfliktusok'),('Zodpovednosť a každodenná prax','ak vieš, čo by bolo dobré, a predsa to nerobíš.','felelosseg-es-napi-gyakorlat'),('Spoločnosť, peniaze, technológie','ak chceš vidieť svet jasnejšie.','tarsadalom-penz-technologia')],l3='Pozri si všetky témy →',
 h4='Filmy, ktoré ťa podržia',p4='Filmy a seriály o slušnosti, dôstojnosti a návrate domov. Texty o filmoch sú zatiaľ v maďarčine.',l4='Pozri si filmy →',
 h5='Cesta, ktorú som zozbieral',p5='Za textami stojí celá cesta: Realizačný systém MD – Program znovuzrodenia a obnovy. Nevymyslel som ho ja. Zozbieral a usporiadal som to, čo ľudia, ktorí kráčali pred nami, zapísali o tom, ako môže človek žiť podľa PORIADKU.',l5='Spoznaj Realizačný systém MD →',
 h6='Najnovšie texty',p6='Čo si cestou zapisujem: otázky, poznania, príbehy.',all='Všetky texty →',
 close='Som tu. Napíš mi, ak mi chceš niečo povedať.',cb='Napíš mi',foot='Osobná stránka a texty',fl=[('O mne','/rolam/'),('Kontakt','/kapcsolat/')],prog='Realizačný systém MD',priv='Ochrana osobných údajov',rights='Všetky práva vyhradené.',m='Menu'),
'en':dict(sub='Personal site · Writings',menu=[('Writings','*'),('Topics','/temak/'),('Films','/filmek/'),('About me','/rolam/'),('Contact','/kapcsolat/')],hu=' (HU)',
 cta='Start reading',eye='PERSONAL SITE',tag='Writings from the road home.',btn='Read the latest post',
 neye='WHICH LANGUAGE CAN YOU READ IN?',note='Every post is first written in Hungarian. Translation into Romanian, Slovak and English is ongoing. Thank you for your patience!',cnt='So far you can read {t} posts in English.',
 h1='Does this sound familiar?',p1=['Perhaps you have been through a failure. Perhaps you think it is too late for you. Or you simply feel that something is out of place, and you have no one to talk to about it.','I have stood there too. That is why I write: so that you have something to hold on to when you are the one standing there.'],
 h2='Who am I?',p2=['I am Máté Domokos. A pensioner who works full-time as a personal and property security guard. A husband, a father and a grandfather of five.','For thirty years I read about the human being, the soul and the laws of success. I have had a big failure too, with every lesson it brought. Nothing was lost: all of it became material for what I am building now.','I am not a teacher, not a master, not a guru. I do not speak from above; I walk beside you.'],l2='Read my story: Starting over at 66 →',
 q='Do what you are able to do here and now.',h3='What do I write about?',p3='About questions you meet every day.',
 topics=[('Ego, mind, inner voice','if the voice in your head gives you no peace.','ego-es-elme'),('Self-knowledge and presence','if you are asking who you really are.','onismeret-es-jelenlet'),('Dignity and starting over','if you carry a mistake or feel shame.','meltosag-es-ujrakezdes'),('Relationships and conflict','if you struggle with anger, arguments or loneliness.','kapcsolatok-es-konfliktusok'),('Responsibility and daily practice','if you know what would be good, yet do not do it.','felelosseg-es-napi-gyakorlat'),('Society, money, technology','if you want to see the world more clearly.','tarsadalom-penz-technologia')],l3='See all topics →',
 h4='Films that hold you up',p4='Films and series about decency, dignity and finding the way home. The posts about films are in Hungarian for now.',l4='See the films →',
 h5='The path I gathered',p5='Behind the writings stands a whole path: the MD Implementation System – Rebirth and Restoration Programme. I did not invent it. I gathered and put in order what the people who walked before us wrote down about how a person can live according to the ORDER.',l5='Discover the MD Implementation System →',
 h6='Latest writings',p6='What I note down along the way: questions, recognitions, stories.',all='All writings →',
 close='I am here. Write to me if there is something you want to say.',cb='Write to me',foot='Personal site and writings',fl=[('About me','/rolam/'),('Contact','/kapcsolat/')],prog='MD Implementation System',priv='Privacy notice',rights='All rights reserved.',m='Menu')}


def e(value: str) -> str:
    return html.escape(value, quote=True)


def datum(b, lang: str, value: str) -> str:
    if lang == "hu":
        return b.date_label(value)
    year, month, day = value[:10].split("-")
    return f"{int(day)}{'.' if lang == 'sk' else ''} {HONAPOK[lang][int(month) - 1]} {year}"


def link(b, lang: str, url: str, text: str, css: str = "") -> str:
    if url == "*":
        url = LISTAK[lang]
    url = OLDALAK.get(url, {}).get(lang, url)
    kulso = url.startswith("http")
    return (
        f'<a{f' class="{css}"' if css else ""} href="{e(url if kulso else b.href(url))}">{text}</a>'
    )


def kartyak(b, lang: str, posts: list, elso: bool = False) -> str:
    out = []
    for index, post in enumerate(posts):
        image = b.featured_image(post, "post-card-image", index if elso else None).replace(
            f'alt="{e(post.image_alt or post.title)}"', 'alt=""', 1
        )
        out.append(
            f'<article class="card"><a href="{b.post_href(post)}">{image}<h3>{html.escape(post.title)}</h3></a>'
            f"<p>{html.escape(post.lead or b.plain_excerpt(post, 220))}</p>"
            f'<time datetime="{e(b.datetime_attribute(post.date))}">{html.escape(datum(b, lang, post.date))}</time></article>'
        )
    return f'<div class="grid">{"".join(out)}</div>'


def keret(b, lang: str, title: str, description: str, path: str, valtozatok: dict, main: str, legfrissebb: str, valto: dict | None = None) -> str:
    t = SZOVEGEK[lang]
    sav = b.MAIN_SITE_BAR[lang]
    css = (Path(__file__).resolve().parents[1] / "assets" / "kezdolap.css").read_bytes()
    url = f"{b.SITE_URL}{b.BASE_PATH}{path}"
    alternates = "".join(
        f'\n  <link rel="alternate" hreflang="{l}" href="{e(b.SITE_URL + b.BASE_PATH + p)}">' for l, p in valtozatok.items()
    )
    if valtozatok:
        alternates += f'\n  <link rel="alternate" hreflang="x-default" href="{e(b.SITE_URL + b.BASE_PATH + valtozatok["hu"])}">'
    meta = b.social_meta({
        "url": url, "title": title, "description": description, "image": f"{b.SITE_URL}{b.BASE_PATH}/assets/og-default.jpg",
        "locale": b.ui_labels(lang)["locale"],
    }).replace('content="article"', 'content="website"', 1)
    nyelvek = "".join(
        f'<a href="{b.href(p)}" hreflang="{l}" lang="{l}"{" aria-current=true" if l == lang else ""}>{l.upper()}</a>'
        for l, p in (valto or KEZDOLAPOK).items()
    )
    menu = "".join(link(b, lang, u, html.escape(n) + ("" if u == "*" or u in OLDALAK else t["hu"])) for n, u in t["menu"])
    fonts = "".join(
        f'\n  <link rel="preload" href="{b.href("/assets/fonts/" + f)}" as="font" type="font/woff2" crossorigin>'
        for f in ("gelasio-latin-wght-normal.woff2", "playfair-display-latin-wght-normal.woff2")
    )
    lablec = "".join(f"<p>{link(b, lang, u, html.escape(n))}</p>" for n, u in t["fl"])
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{e(description)}">
  <title>{html.escape(title)}</title>
  {meta}{alternates}{fonts}
  <link rel="stylesheet" href="{b.href('/assets/site.css')}">
  <link rel="stylesheet" href="{b.href('/assets/kezdolap.css')}?v={hashlib.sha256(css).hexdigest()[:10]}">
  <link rel="icon" href="{b.href('/assets/favicon.svg')}" type="image/svg+xml">
  <link rel="alternate" type="application/rss+xml" title="{e(b.SITE_NAME)}" href="{b.SITE_URL}/feed.xml">
</head>
<body class="kezdo">
<div class="topbar"><a href="{e(sav[0])}"><span>{html.escape(sav[1])}</span> <span class="tb">{html.escape(sav[2])} →</span></a></div>
<header><div class="fej"><a class="name" href="{b.href(KEZDOLAPOK[lang])}">Máté Domokos</a><span class="sub">{html.escape(t["sub"])}</span><nav class="langs" aria-label="HU RO SK EN">{nyelvek}</nav></div>
<button class="mb" type="button" aria-expanded="false" aria-controls="menu">{t["m"]}</button><nav class="menu" id="menu" aria-label="{t["m"]}">{menu}{link(b, lang, legfrissebb, html.escape(t["cta"]), "gold")}</nav>{kereso.urlap(b, lang)}</header>
<main id="content">{main}</main>
<footer><div class="cols"><div><p class="fn">Máté Domokos</p><p><em>{html.escape(t["foot"])}</em></p></div><div>{lablec}<p>{link(b, lang, sav[0], html.escape(t["prog"]))}</p><p><a href="https://www.facebook.com/mate.domokos/">Facebook</a> · <a href="https://www.youtube.com/@MD_Megvalosito_Rendszer">YouTube</a> · <a href="https://www.linkedin.com/in/mate-domokos-31204060/">LinkedIn</a> · <a href="https://www.instagram.com/domokos.mate/">Instagram</a> · <a href="https://www.tiktok.com/@133matedomokos">TikTok</a></p></div></div><hr><p class="c">© Máté Domokos 2026 – MD. {html.escape(t["rights"])} · {link(b, lang, "/adatkezelesi-tajekoztato/", html.escape(t["priv"]))}</p></footer>
<script>{{const g=document.querySelector(".mb");g.onclick=()=>g.setAttribute("aria-expanded",g.nextElementSibling.classList.toggle("open"))}}</script>
</body>
</html>
"""


def oldal_valtozatok(b, path: str) -> dict:
    """Egy magyar oldal címei nyelvenként."""
    cimek = LISTAK if path.startswith("/blog/") else OLDALAK.get(path, {})
    return {l: b.href(p) for l, p in {**cimek, "hu": path}.items()}


def nyelvvalaszto(b, lang: str, valtozatok: dict) -> str:
    """A fejléc nyelvválasztója: az oldal fordítására visz, ha az még nincs, a nyelv kezdőoldalára."""
    nyelvek = "".join(
        f'<a href="{valtozatok.get(l) or b.href(p)}" hreflang="{l}" lang="{l}"{" aria-current=true" if l == lang else ""}>{l.upper()}</a>'
        for l, p in KEZDOLAPOK.items()
    )
    return f'<nav class="header-langs" aria-label="HU RO SK EN">{nyelvek}</nav>'


def iras_keret(b, lang: str, valtozatok: dict) -> tuple[str, str]:
    """Egy lefordított írás fejléce és lábléce a saját nyelvén; a nyelvválasztó ugyanarra az írásra visz."""
    t = SZOVEGEK[lang]
    menu = "".join(link(b, lang, u, html.escape(n) + ("" if u == "*" or u in OLDALAK else t["hu"])) for n, u in t["menu"])
    lablec = "".join(link(b, lang, u, html.escape(n)) for n, u in t["fl"])
    header = f"""<header class="site-header">
    <div class="brand-wrap">
      <a class="brand" href="{b.href(KEZDOLAPOK[lang])}"><span class="brand-name">Máté Domokos</span><span class="brand-sub">{html.escape(t["sub"])}</span></a>
      {nyelvvalaszto(b, lang, valtozatok)}
    </div>
    <nav aria-label="{t["m"]}">{menu}</nav>
    {kereso.urlap(b, lang)}
  </header>"""
    footer = f"""<footer class="site-footer">
    <a class="footer-brand" href="{b.href(KEZDOLAPOK[lang])}">Máté Domokos</a>
    <nav>{link(b, lang, b.MAIN_SITE_BAR[lang][0], html.escape(t["prog"]))}{link(b, lang, b.MAIN_SITE_URL + FOGALOMTAR[lang][0], FOGALOMTAR[lang][1])}{link(b, lang, b.MAIN_SITE_URL + GYIK[lang][0], GYIK[lang][1])}{link(b, lang, "*", html.escape(t["menu"][0][0]))}{lablec}{link(b, lang, "/adatkezelesi-tajekoztato/", html.escape(t["priv"]))}<a href="https://www.facebook.com/mate.domokos/">Facebook</a><a href="https://www.youtube.com/@MD_Megvalosito_Rendszer">YouTube</a><a href="https://www.linkedin.com/in/mate-domokos-31204060/">LinkedIn</a><a href="https://www.instagram.com/domokos.mate/">Instagram</a><a href="https://www.tiktok.com/@133matedomokos">TikTok</a></nav>
    <span>© Máté Domokos 2026 – MD. {html.escape(t["rights"])}</span>
  </footer>"""
    return header, footer


def kezdolap(b, lang: str, posts: list, osszes: list) -> str:
    t = SZOVEGEK[lang]
    sav = b.MAIN_SITE_BAR[lang]
    elso = f"/blog/{posts[0].slug}/"
    magyar = sum(p.lang == "hu" for p in osszes)
    # A magyar oldalon az az írás számít lefordítottnak, amely mindhárom nyelven megvan.
    kesz = set.intersection(*({p.eredeti for p in osszes if p.lang == l} for l in ("ro", "sk", "en")))
    forditott = len(kesz) if lang == "hu" else sum(p.lang == lang for p in osszes)
    utam = next((p.slug for p in osszes if p.lang == lang and (p.eredeti or p.slug) == UTAM), UTAM)
    bek = lambda items: "".join(f"<p>{html.escape(i)}</p>" for i in items)
    temak = "".join(
        "<li>"
        + (link(b, lang, f"/tema/{s}/", f"<strong>{html.escape(n)}</strong>") if s else f"<strong>{html.escape(n)}</strong>")
        + f": {html.escape(d)}</li>"
        for n, d, s in t["topics"]
    )
    L = lambda url, key, css="": link(b, lang, url, html.escape(t[key]), css)
    main = f"""<section class="hero"><p class="eye">{t["eye"]}</p><h1>Máté Domokos</h1><p class="tag">{html.escape(t["tag"])}</p>{L(elso, "btn", "gold")}</section>
<section class="note"><p class="eye">{t["neye"]}</p><p>{html.escape(t["note"])}</p><p class="cnt">{html.escape(t["cnt"].format(n=magyar, t=forditott))}</p>{L("*", "all", "line")}</section>
<section class="text"><h2>{t["h1"]}</h2>{bek(t["p1"])}<h2>{t["h2"]}</h2><div class="who"><img src="{b.href("/images/rolam/mate-domokos-portre.jpg")}" alt="Máté Domokos" width="180" height="180" loading="lazy"><div>{bek(t["p2"])}<p>{L(f"/blog/{utam}/", "l2")}</p></div></div></section>
<section class="quote"><i>✦</i><p>{html.escape(t["q"])}</p><i>✦</i></section>
<section class="fresh"><h2>{t["h6"]}</h2><p>{html.escape(t["p6"])}</p>{kartyak(b, lang, posts[:6])}{L("*", "all", "dark")}</section>
<section class="text"><h2>{t["h3"]}</h2><p>{html.escape(t["p3"])}</p><ul>{temak}</ul><p>{L("/temak/", "l3")}</p><h2>{t["h4"]}</h2><p>{html.escape(t["p4"])}</p><p>{L("/filmek/", "l4")}</p><h2>{t["h5"]}</h2><p>{html.escape(t["p5"])}</p><p>{L(sav[0], "l5")}</p></section>
<section class="quote"><p>{html.escape(t["close"])}</p>{L("/kapcsolat/", "cb", "gold")}<i>✦</i></section>"""
    description = b.ARCHIVE_DESCRIPTION if lang == "hu" else b.meta_description(f"{t['tag']} {t['p3']} {t['p2'][0]}")
    return keret(b, lang, f"Máté Domokos – {t['tag'].rstrip('.')}", description, KEZDOLAPOK[lang], KEZDOLAPOK, main, elso)


def lista(b, lang: str, posts: list, oldal: int, ossz: int) -> str:
    t = SZOVEGEK[lang]
    ujabb, regebbi, sorszam = LAPOZO[lang]
    cim = lambda n: LISTAK[lang] if n == 1 else f"{LISTAK[lang]}page/{n}/"
    szamok = "".join(
        f'<span class="current-page" aria-current="page">{n}</span>' if n == oldal else f'<a href="{b.href(cim(n))}">{n}</a>'
        for n in range(1, ossz + 1)
    )
    elozo = f'<a class="page-direction" rel="prev" href="{b.href(cim(oldal - 1))}">{ujabb}</a>' if oldal > 1 else ""
    kovetkezo = f'<a class="page-direction" rel="next" href="{b.href(cim(oldal + 1))}">{regebbi}</a>' if oldal < ossz else ""
    lapozo = f'<nav class="pagination">{elozo}<span class="page-numbers">{szamok}</span>{kovetkezo}</nav>' if ossz > 1 else ""
    nev = t["all"].removesuffix(" →")
    reszlet = posts[(oldal - 1) * OLDALANKENT : oldal * OLDALANKENT]
    main = f'<section class="fresh lista"><h1>{nev}</h1><p>{html.escape(t["note"])}</p>{kartyak(b, lang, reszlet, True)}{lapozo}</section>'
    title = f"{nev} · Máté Domokos" if oldal == 1 else f"{nev} – {sorszam.format(n=oldal)} · Máté Domokos"
    return keret(
        b, lang, title, b.meta_description(f"{t['p6']} {t['note']}"), cim(oldal), LISTAK if oldal == 1 else {}, main, f"/blog/{posts[0].slug}/"
    )


def forditott_oldal(b, doc, legfrissebb: str) -> tuple[str, str]:
    """Egy önálló oldal (Rólam, Kapcsolat) fordítása: a címe és a kész HTML."""
    lang, valtozatok = doc.lang, OLDALAK[f"/{doc.eredeti}/"]
    path = valtozatok[lang]
    if path.strip("/").split("/")[-1] != doc.slug.rsplit(".", 1)[0]:
        raise ValueError(f"A fordítás fájlneve nem egyezik a címével: {doc.path}")
    main = f'<section class="hero kis"><h1>{html.escape(doc.title)}</h1></section><section class="text oldal">{b.document_body(doc)}</section>'
    first = b.plain_excerpt(doc, 155)
    return path, keret(b, lang, f"{doc.title} · Máté Domokos", first, path, valtozatok, main, legfrissebb, valtozatok)


def filmoldal(b, lang: str, osszes: list) -> tuple[str, str, list]:
    """A Filmek oldal egy nyelven: (cím, HTML, a rajta lévő írások)."""
    f = filmek_forditas.FELIRAT[lang]
    posts = [p for p in osszes if p.lang == lang and not p.film]
    forditas = {p.eredeti: p for p in osszes if p.lang == lang}
    magyar = [p for p in osszes if p.lang == "hu"]
    csoport, mind = {"sorozat": [], "film": []}, []
    for slug, film in b.FILMS.items():
        reszek = b.film_parts(slug, magyar)
        if not reszek:
            continue
        mind += reszek
        cim, bev, hol = filmek_forditas.FILMEK[slug][lang]
        if film.get("tipus") == "sorozat":
            linkek = (
                f'<p><a href="{e(b.film_list_url(slug))}" rel="noopener">{f["teljes"]}</a></p>'
                f'<p><a href="{b.href("/filmek/")}#{slug}">{f["reszek"].format(n=len(reszek))}</a></p>'
            )
        else:
            felirat = f["holuk"] if "/uk/" in hol else f["hol"]
            irasok = "".join(
                f'<li><a href="{b.post_href(forditas.get(p.slug, p))}">{html.escape(forditas.get(p.slug, p).title)}</a>'
                f'{"" if p.slug in forditas else " (HU)"}</li>'
                for p in reszek
            )
            linkek = f'<p><a href="{e(hol)}" rel="noopener">{felirat}</a></p><p>{f["iras"]}</p><ul>{irasok}</ul>'
        csoport["sorozat" if film.get("tipus") == "sorozat" else "film"].append(
            f'<section id="{slug}"><h3>{html.escape(cim)}</h3><p>{html.escape(bev)}</p>{linkek}</section>'
        )
    program = f'<a href="{e(b.MAIN_SITE_BAR[lang][0])}">{html.escape(f["program"])}</a>'
    blokkok = "".join(f'<h2>{f[k]}</h2>{"".join(v)}' for k, v in csoport.items() if v)
    main = (
        f'<section class="hero kis"><h1>{f["cim"]}</h1></section>'
        f'<section class="text oldal filmek"><p>{html.escape(f["bev"]).replace("{program}", program)}</p>{blokkok}'
        f'<p class="jegyzet">{f["jegyzet"]}</p></section>'
    )
    cimek = OLDALAK["/filmek/"]
    return cimek[lang], keret(b, lang, f"{f['cim']} · Máté Domokos", b.meta_description(f["leiras"]), cimek[lang], cimek, main, f"/blog/{posts[0].slug}/", cimek), mind


def temaoldalak(b, lang: str, osszes: list) -> list[tuple[str, str, list]]:
    """A Témák oldal és a témaoldalak egy nyelven: (cím, HTML, a rajta lévő írások)."""
    f, t = temak_forditas.FELIRAT[lang], SZOVEGEK[lang]
    posts = [p for p in osszes if p.lang == lang and not p.film]
    friss = f"/blog/{posts[0].slug}/"
    out, sorok = [], []
    for slug in b.TOPICS:
        _, nev, bev = temak_forditas.TEMAK[slug][lang]
        ide = [p for p in posts if p.tema == slug]
        if not ide:
            raise ValueError(f"Nincs {lang} írás ebben a témában: {slug}")
        cimek = OLDALAK[f"/tema/{slug}/"]
        sorok.append(
            f'<li><a href="{b.href(cimek[lang])}"><strong>{html.escape(nev)}</strong><span>{html.escape(bev)}</span>'
            f"<em>{temak_forditas.darab(lang, len(ide))}</em></a></li>"
        )
        main = (
            f'<section class="fresh lista"><p><a href="{b.href(OLDALAK["/temak/"][lang])}">{f["vissza"]}</a></p>'
            f"<h1>{html.escape(nev)}</h1><p>{html.escape(bev)}</p>{kartyak(b, lang, ide, True)}</section>"
        )
        out.append((cimek[lang], keret(b, lang, f"{nev} · Máté Domokos", b.meta_description(bev), cimek[lang], cimek, main, friss, cimek), ide))
    cimek = OLDALAK["/temak/"]
    main = (
        f'<section class="hero kis"><h1>{html.escape(f["cim"])}</h1><p class="tag">{html.escape(f["bev"])}</p></section>'
        f'<section class="fresh lista"><ul class="topic-list">{"".join(sorok)}</ul><p class="jegyzet">{html.escape(t["note"])}</p></section>'
    )
    out.append((cimek[lang], keret(b, lang, f"{f['rovid']} · Máté Domokos", b.meta_description(f["leiras"]), cimek[lang], cimek, main, friss, cimek), posts))
    return out


def write_all(b, osszes: list) -> tuple[list[tuple[str, list]], int]:
    """Kiírja az oldalakat; visszaadja az oldaltérképbe kerülő címeket (a rajtuk lévő írásokkal) és a darabszámot."""
    cimek, darab = [], 0

    def ment(path: str, text: str) -> None:
        target = b.filesystem_path(b.OUTPUT / path.strip("/") / "index.html")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    for lang, path in KEZDOLAPOK.items():
        posts = [p for p in osszes if p.lang == lang and not p.film]
        ment(path, kezdolap(b, lang, posts, osszes))
        cimek.append((path, posts))
        darab += 1
        if lang != "hu":
            ossz = math.ceil(len(posts) / OLDALANKENT)
            for oldal in range(1, ossz + 1):
                ment(LISTAK[lang] if oldal == 1 else f"{LISTAK[lang]}page/{oldal}/", lista(b, lang, posts, oldal, ossz))
            darab += ossz
        cimek.append((LISTAK[lang], posts))
    for lang in temak_forditas.UT:
        for cim, text, ide in [*temaoldalak(b, lang, osszes), filmoldal(b, lang, osszes)]:
            ment(cim, text)
            cimek.append((cim, ide))
            darab += 1
    for path in sorted((b.CONTENT / "forditasok").glob("*.md")):
        doc = b.load_document(path)
        cim, text = forditott_oldal(b, doc, next(f"/blog/{p.slug}/" for p in osszes if p.lang == doc.lang and not p.film))
        ment(cim, text)
        cimek.append((cim, [doc]))
        darab += 1
    return cimek, darab
