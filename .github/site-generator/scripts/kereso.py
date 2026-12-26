"""Kereső a matedomokos.hu-hoz: űrlap a fejlécben, találati oldal és szójegyzék nyelvenként.

A keresés teljesen az olvasó böngészőjében fut (assets/kereso.js), külső szolgáltatás nélkül.
A szójegyzék (dist/assets/kereso/<nyelv>.json) minden építéskor újra elkészül, így az új
írások maguktól bekerülnek. A böngésző csak a találati oldalon tölti le.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path

UTAK = {"hu": "/kereses/", "ro": "/ro/cautare/", "sk": "/sk/hladanie/", "en": "/en/search/"}
FELIRAT = {
    "hu": {
        "cim": "Keresés", "mezo": "Mit keresel?", "gomb": "Keresés",
        "leiras": "Keress Máté Domokos írásai és oldalai között: írd be a szót vagy a kérdésedet.",
        "ures": "Írj be egy-két szót, például: harag, megbocsátás, önbizalom. Az ékezetek elhagyhatók.",
        "tolt": "Keresek…", "db": "{n} találat erre: „{q}”", "egy": "1 találat erre: „{q}”",
        "reszben": "Olyan írás nincs, amelyben minden szó szerepel. Ezekben megvan valamelyik:",
        "nincs": "Erre most nincs találat: „{q}”. Próbáld rövidebb vagy másik szóval, vagy nézz szét a témák között.",
        "hiba": "A kereső most nem töltődött be. Frissítsd az oldalt, vagy nézz szét a témák között.",
        "tobb": "További találatok", "temak": "Minden téma →", "js": "A keresőhöz engedélyezd a JavaScriptet a böngésződben.",
    },
    "ro": {
        "cim": "Căutare", "mezo": "Ce cauți?", "gomb": "Caută",
        "leiras": "Caută printre scrierile și paginile lui Máté Domokos: scrie cuvântul sau întrebarea ta.",
        "ures": "Scrie unul sau două cuvinte, de exemplu: furie, iertare, încredere. Poți scrie și fără diacritice.",
        "tolt": "Caut…", "db": "{n} rezultate pentru „{q}”", "egy": "1 rezultat pentru „{q}”",
        "reszben": "Nu există nicio scriere cu toate cuvintele. Acestea conțin cel puțin unul dintre ele:",
        "nincs": "Niciun rezultat pentru „{q}”. Încearcă un cuvânt mai scurt sau altul ori răsfoiește temele.",
        "hiba": "Căutarea nu s-a încărcat. Reîncarcă pagina sau răsfoiește temele.",
        "tobb": "Mai multe rezultate", "temak": "Toate temele →", "js": "Pentru căutare, activează JavaScript în browser.",
    },
    "sk": {
        "cim": "Hľadanie", "mezo": "Čo hľadáš?", "gomb": "Hľadať",
        "leiras": "Hľadaj v textoch a na stránkach Máté Domokosa: napíš slovo alebo svoju otázku.",
        "ures": "Napíš jedno či dve slová, napríklad: hnev, odpustenie, sebadôvera. Môžeš písať aj bez diakritiky.",
        "tolt": "Hľadám…", "db": "Počet výsledkov pre „{q}“: {n}", "egy": "1 výsledok pre „{q}“",
        "reszben": "Nijaký text neobsahuje všetky slová. V týchto je aspoň jedno z nich:",
        "nincs": "Pre „{q}“ sa nič nenašlo. Skús kratšie alebo iné slovo, prípadne si pozri témy.",
        "hiba": "Vyhľadávanie sa nenačítalo. Obnov stránku alebo si pozri témy.",
        "tobb": "Ďalšie výsledky", "temak": "Všetky témy →", "js": "Na hľadanie povoľ v prehliadači JavaScript.",
    },
    "en": {
        "cim": "Search", "mezo": "What are you looking for?", "gomb": "Search",
        "leiras": "Search Máté Domokos's writings and pages: type a word or your question.",
        "ures": "Type a word or two, for example: anger, forgiveness, confidence.",
        "tolt": "Searching…", "db": "{n} results for “{q}”", "egy": "1 result for “{q}”",
        "reszben": "No writing contains all the words. These contain at least one of them:",
        "nincs": "Nothing found for “{q}”. Try a shorter or different word, or browse the topics.",
        "hiba": "The search did not load. Refresh the page or browse the topics.",
        "tobb": "More results", "temak": "All topics →", "js": "Please enable JavaScript in your browser to search.",
    },
}


def e(value: str) -> str:
    return html.escape(value, quote=True)


def urlap(b, lang: str) -> str:
    """A fejléc keresőmezője; az egyéb nyelvű írásokon a magyar."""
    lang = lang if lang in UTAK else "hu"
    f = FELIRAT[lang]
    return (
        f'<form class="kereso" role="search" action="{b.href(UTAK[lang])}" method="get">'
        f'<input type="search" name="q" required placeholder="{e(f["mezo"])}" aria-label="{e(f["mezo"])}">'
        f'<button type="submit">{e(f["gomb"])}</button></form>'
    )


def _sima(text: str) -> str:
    """Kisbetűs, ékezet nélküli alak; a kereso.js `sima` függvényével azonos."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def _szavak(body: str) -> str:
    text = re.sub(r"\]\([^)]*\)|<[^>]+>|https?://\S+", " ", body)
    return " ".join(sorted({w for w in re.findall(r"[^\W_]+", _sima(html.unescape(text))) if len(w) > 1}))


def _tetel(b, doc, url: str, datum: str) -> dict:
    return {
        "t": html.unescape(doc.title), "u": b.href(url), "l": doc.lead or b.plain_excerpt(doc, 200), "d": datum,
        "k": _sima(" ".join([*doc.kereses, doc.kinek, doc.kerdes])), "s": _szavak(doc.body),
    }


def ir(b, kezdolap, pages: list, osszes: list) -> int:
    """Kiírja a négy szójegyzéket és a négy találati oldalt; visszaadja a darabszámot."""
    forditasok = [b.load_document(p) for p in sorted((b.CONTENT / "forditasok").glob("*.md"))]
    mappa = b.OUTPUT / "assets" / "kereso"
    mappa.mkdir(parents=True, exist_ok=True)
    js = hashlib.sha256((Path(__file__).resolve().parents[1] / "assets" / "kereso.js").read_bytes()).hexdigest()[:10]
    for lang, ut in UTAK.items():
        f = FELIRAT[lang]
        tetelek = [
            _tetel(b, p, f"/blog/{p.slug}/", kezdolap.datum(b, lang, p.date))
            for p in osszes if p.lang == lang and not p.noindex
        ]
        if lang == "hu":
            tetelek += [_tetel(b, p, f"/{p.slug}/", "") for p in pages if p.slug != "blog"]
        else:
            tetelek += [_tetel(b, d, kezdolap.OLDALAK[f"/{d.eredeti}/"][lang], "") for d in forditasok if d.lang == lang]
        adat = json.dumps(tetelek, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        (mappa / f"{lang}.json").write_bytes(adat)
        index = f"{b.href(f'/assets/kereso/{lang}.json')}?v={hashlib.sha256(adat).hexdigest()[:10]}"
        temak = b.href(kezdolap.OLDALAK["/temak/"][lang])
        szovegek = json.dumps({k: f[k] for k in ("ures", "tolt", "db", "egy", "reszben", "nincs", "hiba", "tobb")}, ensure_ascii=False)
        main = (
            f'<section class="talalatok" data-index="{e(index)}" data-szoveg="{e(szovegek)}" data-nyelv="{lang}">'
            f'<h1>{e(f["cim"])}</h1>{urlap(b, lang)}'
            f'<p class="allapot" role="status">{e(f["ures"])}</p><noscript><p>{e(f["js"])}</p></noscript>'
            f'<ol></ol><button class="tobb" type="button" hidden>{e(f["tobb"])}</button>'
            f'<p><a href="{temak}">{e(f["temak"])}</a></p></section>'
            f'<script src="{b.href("/assets/kereso.js").split("?")[0]}?v={js}" defer></script>'
        )
        fej = '<meta name="robots" content="noindex, follow">'
        cel = b.OUTPUT / ut.strip("/") / "index.html"
        if lang == "hu":
            b.write_page(cel, f["cim"], main, f["leiras"], head_extra=fej)
        else:
            friss = next(f"/blog/{p.slug}/" for p in osszes if p.lang == lang and not p.film)
            oldal = kezdolap.keret(b, lang, f"{f['cim']} · Máté Domokos", f["leiras"], ut, {}, main, friss, UTAK)
            cel = b.filesystem_path(cel)
            cel.parent.mkdir(parents=True, exist_ok=True)
            cel.write_text(oldal.replace("</head>", f"  {fej}\n</head>", 1), encoding="utf-8")
    return len(UTAK)
