from __future__ import annotations

import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.parse
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import markdown
from PIL import Image

import kereso
import kezdolap
import konyv_doboz


ROOT = Path(__file__).resolve().parents[3]
CONTENT = ROOT / "CONTENT"
OUTPUT = ROOT / "dist"
BASE_PATH = os.environ.get("SITE_BASE_PATH", "").rstrip("/")
SITE_URL = os.environ.get("SITE_URL", "https://matedomokos.hu").rstrip("/")
# Az általam alkotott rendszer (WordPress) – a felső sáv és a lábléc linkje ide mutat.
MAIN_SITE_URL = "https://mdmegvalositorendszer.hu/"
# A felső sáv szövege nyelvenként: cím, bevezető szöveg, a gomb felirata.
MAIN_SITE_BAR = {
    "hu": (MAIN_SITE_URL, "Az általam összegyűjtött és rendszerezett út:", "MD Megvalósító Rendszer"),
    "ro": (f"{MAIN_SITE_URL}ro/", "Calea adunată și rânduită de mine:", "Sistemul de Realizare MD"),
    "sk": (f"{MAIN_SITE_URL}sk/", "Cesta, ktorú som zostavil a usporiadal:", "Realizačný systém MD"),
    "en": (f"{MAIN_SITE_URL}en/", "The path I gathered and organised:", "MD Implementation System"),
}
SITE_NAME = "Máté Domokos"
# Az Írások (kezdőlap és lapozóoldalak) keresőtalálat-leírása.
ARCHIVE_DESCRIPTION = (
    "Máté Domokos írásai önismeretről, az ego és az elme működéséről, hitről, felelősségről "
    "és a REND-ről – kérdések és válaszok a mindennapi életből."
)
# A matedomokos.hu Domi személyes oldala (Rólam, Írások, közösségek, ajánlott,
# kapcsolat). A rendszerhez tartozó oldalak a központi WordPress-oldalon élnek;
# a régi címük oda irányít. A többi önálló oldal itt épül (CONTENT/*.md).
MOVED_PAGES = {
    "alap": f"{MAIN_SITE_URL}alap/",
    "alapozas": f"{MAIN_SITE_URL}alap/",
    "miert-jott-letre-az-md-megvalosito-rendszer": f"{MAIN_SITE_URL}miert-jott-letre-az-md-megvalosito-rendszer/",
    "mdhu-megvalosito-rendszer": MAIN_SITE_URL,
    "mdhu_megvalosito_rendszer": MAIN_SITE_URL,
}
FEED_SIZE = 20
# Témakörök: minden bejegyzés frontmatterében `tema:` jelöli, melyikbe tartozik.
# A témaoldalak (/tema/<slug>/) abban segítenek, hogy az olvasó a neki szóló
# írásokat egy helyen találja; a cikkek végén ugyanebből jön a „Neked ajánlom még”.
TOPICS: dict[str, tuple[str, str]] = {
    "felelosseg-es-napi-gyakorlat": ("Felelősség és napi gyakorlat", "Ha tudod, mi lenne jó, mégsem teszed; ha halogatsz, vagy azt keresed, mi múlik valóban rajtad – itt a következő lépésed."),
    "ego-es-elme": ("Ego, elme, belső hang", "Ha a fejedben szóló hang nem hallgat el, ítél, aggódik és rágódik – ezek az írások abban segítenek, hogy újra te vezess."),
    "onismeret-es-jelenlet": ("Önismeret és jelenlét", "Ha azt kérdezed, ki vagy valójában, és hogyan találhatsz haza önmagadhoz – itt kezdd."),
    "meltosag-es-ujrakezdes": ("Méltóság és újrakezdés", "Ha hibát cipelsz, szégyent érzel, vagy úgy érzed, elvesztetted a méltóságodat – ezek az írások a visszautat mutatják."),
    "kapcsolatok-es-konfliktusok": ("Kapcsolatok és konfliktusok", "Harag, vita, cserbenhagyás, indulat, magány – ha a kapcsolataidban keresel kapaszkodót, ezek neked szólnak."),
    "hit-es-biblia": ("Hit és Biblia", "Ha a Biblia üzenetét a mai életedre fordítanád le – a méltóságról, a kegyelemről, a hazatérésről."),
    "meditacio-es-joga": ("Meditáció, jóga, mesterek", "Krija-jóga, Transzcendentális Meditáció, Bábádzsí és Jógánanda – ha befelé vezető utat és gyakorlatot keresel."),
    "tanitok-es-tisztanlatas": ("Tanítók és tisztánlátás", "Ha egy tanító, egy videó vagy egy „most vagy soha” üzenet hatása alatt vagy, és szűrőt keresel, mielőtt rábíznád magad."),
    "tarsadalom-penz-technologia": ("Társadalom, pénz, technológia", "Kényelem, képernyő, mesterséges intelligencia, életszínvonal, közös döntések – ha a világ működését szeretnéd tisztábban látni."),
    "magyarsag-es-tortenelem": ("Magyarság és történelem", "Himnusz, székelyek, Trianon, a Kárpát-medence népei – ha fontosak a gyökereid, és igazul szeretnéd szeretni a múltunkat."),
    "egeszseg-es-termeszet": ("Egészség és természet", "Sejtek, mikrobiom, öregkor, víz és föld – ha a tested és a ránk bízott világ egészsége foglalkoztat."),
    "konyvek-es-filmek": ("Könyvek és filmek", "Ha jó könyvet, hangoskönyvet vagy elgondolkodtató filmet keresel a belső úthoz."),
    "md-megvalosito-rendszer": ("Az MD Megvalósító Rendszer", "Ha az MD Megvalósító Rendszer – Újjászületési és Helyreállítási Program érdekel: mi ez, hogyan épül fel, és hol kezdheted."),
    "domi-utja": ("Domi útja – személyes írások", "Ha szeretnéd tudni, ki ír neked: Máté Domokos személyes vallomásai és életútja."),
}
# Filmek (2026. december): a „Filmek a tisztességről” sorozatok. Nem részei az MD
# Megvalósító Rendszernek, hanem kísérő anyagok mellette. Egy bejegyzés fejlécében
# `film: <slug>` és `resz: <szám>` jelöli, melyik film hányadik részéről szól; a /filmek/
# oldal és a bejegyzések végi „A sorozat részei” doboz ebből épül.
FILMS: dict[str, dict[str, str]] = {
    "egy-csodalatos-asszony": {
        "name": "Egy csodálatos asszony (Kadın)",
        "intro": "Török drámasorozat magyar szinkronnal. Egy kétgyermekes anya története, aki a szegénység és a veszteség közepette sem alkuszik a tisztességével – és akinek a környezetében a tisztesség és a tiszteletlenség minden apró formája megjelenik.",
        "url": "https://www.youtube.com/@Kad%C4%B1nHungary",
        # A 32 részes lejátszási lista. A lista sorrendje NEM egyezik a részek sorrendjével,
        # ezért minden rész a saját `video: <YouTube-azonosító>` sorával mutat a videójára.
        "playlist": "PLrIKkCKyyupiFl9BkXm4iSR62o3fHvRuu",
        # `tipus`: "sorozat" a Sorozatok alá kerül (epizódlistával), minden más az Egyedi filmek alá.
        "tipus": "sorozat",
    },
    # Egyrészes filmek (2026. december): jogszerűen nézhető filmek erősségi sorrendben.
    # A `url` a JustWatch magyarországi oldalára mutat, ahol a jogszerű elérhetőség látszik.
    "egy-rejtett-elet": {
        "name": "Egy rejtett élet (A Hidden Life, 2019)",
        "intro": "Terrence Malick filmje igaz történet alapján: egy osztrák földműves, aki nem hajlandó hűséget esküdni Hitlerre. Az alapvető tisztesség filmje – arról, hogy van, ami nem alku tárgya.",
        "url": "https://www.justwatch.com/hu/film/egy-rejtett-elet",
        "link_label": "Hol nézheted jogszerűen? →",
    },
    "idetlen-idokig": {
        "name": "Idétlen időkig (Groundhog Day, 1993)",
        "intro": "Egy önző tévés újra és újra ugyanazt a napot éli – amíg meg nem változik. Az újjászületés és a napi gyakorlás filmje.",
        "url": "https://www.justwatch.com/hu/film/idetlen-idokig",
        "link_label": "Hol nézheted jogszerűen? →",
    },
    "a-remeny-rabjai": {
        "name": "A remény rabjai (The Shawshank Redemption, 1994)",
        "intro": "Egy ártatlanul elítélt ember a börtönben is megőrzi a méltóságát és a reményét. A belső szabadság filmje.",
        "url": "https://www.justwatch.com/hu/film/a-remeny-rabjai",
        "link_label": "Hol nézheted jogszerűen? →",
    },
    "tokeletes-nap": {
        "name": "Tökéletes nap (A Perfect Day, 2006)",
        "intro": "Egy író, akit a siker elszakít a családjától, és egy idegen, aki ráébreszti, mi a legfontosabb. A legfontosabb dolgok elsőbbségének filmje.",
        "url": "https://www.justwatch.com/hu/film/tokeletes-nap",
        "link_label": "Hol nézheted jogszerűen? →",
    },
    "forrest-gump": {
        "name": "Forrest Gump (1994)",
        "intro": "Egy egyszerű ember, aki megtartja a szavát, és nem engedi, hogy a világ zaja elsodorja. A megtartó viselkedés egyszerűségének filmje.",
        "url": "https://www.justwatch.com/hu/film/forrest-gump",
        "link_label": "Hol nézheted jogszerűen? →",
    },
    # Egyrészes film: nincs YouTube-lejátszási lista, ezért a `url` a film magyar
    # adatlapjára mutat, a `link_label` pedig ezt a linket nevezi meg.
    "tokeletes-napok": {
        "name": "Tökéletes napok (Perfect Days)",
        "intro": "Wim Wenders 2023-as japán–német filmje egy tokiói mosdótakarító csendes, rendben tartott napjairól. A NAPI REND, a jelenlét és a hála filmje: arról szól, hogy a legszerényebbnek látszó élet is lehet teljes.",
        "url": "https://mafab.hu/movies/perfect-days-626471.html",
        "link_label": "A film adatlapja és előzetese →",
    },
}
# Hozzászólások: Hyvor Talk (talk.hyvor.com). Üresen hagyva nincs hozzászólás-mező.
# A Website ID nem titkos, a Hyvor Talk konzoljában látható.
HYVOR_WEBSITE_ID = os.environ.get("HYVOR_WEBSITE_ID", "").strip()
# Korábbi visszajelzési cím (a SalesAutopilot-űrlap óta nem használt).
FEEDBACK_EMAIL = os.environ.get("FEEDBACK_EMAIL", "kapcsolat@mdmegvalositorendszer.hu").strip()
MD = markdown.Markdown(extensions=["extra", "sane_lists", "smarty"])
IMAGE_MANIFEST_PATH = CONTENT / "images" / "_manifest.json"
IMAGE_MANIFEST: dict[str, dict] = {}
BLOG_SLUGS: set[str] = set()
PAGE_SLUGS: set[str] = set()
BLOG_ALIASES: dict[str, str] = {}
PAGE_ALIASES: dict[str, str] = {}
MISSING_LOCAL_IMAGE_SOURCES: set[str] = set()


@dataclass
class Document:
    title: str
    date: str
    body: str
    slug: str
    image: str
    image_alt: str
    path: Path
    alias: str
    lead: str = ""
    kerdes: str = ""
    kinek: str = ""
    tema: str = ""
    image_caption: str = ""
    kereses: tuple[str, ...] = ()
    lang: str = "hu"
    eredeti: str = ""
    film: str = ""
    resz: int = 0
    video: str = ""
    noindex: bool = False


# Nyelvi változatok (2026. november): egy magyar bejegyzés fordításai a Kárpát-medence
# népeinek nyelvén. A fordítás fejlécében `lang: <kód>` és `eredeti: <magyar slug>` áll.
# A fordítások saját címen jelennek meg, de nem kerülnek az Írások listába, a témákba
# és a hírcsatornába; a magyar eredeti és a fordítások nyelvválasztóval kapcsolódnak.
HU_LABELS = {
    "name": "Magyar", "locale": "hu_HU",
    "kinek_label": "Kinek szól?", "kinek_prefix": "Neked, ha",
    "question": "Kérdés hozzád",
    "fb": "Megosztom a Facebookon", "more": "További megosztás ↓",
    "share_title": "Ha ez az írás megszólított benned valamit…",
    "follow": "Kövesd:", "share": "Oszd meg:", "copy": "Link másolása", "copied": "Kimásolva ✓",
    "fb_page": "Facebook-oldal", "yt": "YouTube-csatorna", "li_page": "LinkedIn-oldal",
    "others": "Olvasd el más nyelven is:",
    "notice": "",
}
LANGS: dict[str, dict[str, str]] = {
    "hu": HU_LABELS,
    "ro": {
        "name": "Română", "locale": "ro_RO",
        "kinek_label": "Cui i se adresează?", "kinek_prefix": "Ție, dacă",
        "question": "O întrebare pentru tine",
        "fb": "Distribui pe Facebook", "more": "Alte opțiuni de distribuire ↓",
        "share_title": "Dacă acest articol a atins ceva în tine…",
        "follow": "Urmărește:", "share": "Distribuie:", "copy": "Copiază linkul", "copied": "Copiat ✓",
        "fb_page": "Pagina de Facebook", "yt": "Canalul YouTube", "li_page": "Pagina de LinkedIn",
        "others": "Citește și în alte limbi:",
        "notice": "Traducere realizată de Claude (Anthropic) după originalul maghiar. Corecturile vorbitorilor nativi sunt binevenite.",
    },
    "sk": {
        "name": "Slovenčina", "locale": "sk_SK",
        "kinek_label": "Komu je určený?", "kinek_prefix": "Tebe, ak",
        "question": "Otázka pre teba",
        "fb": "Zdieľať na Facebooku", "more": "Ďalšie zdieľanie ↓",
        "share_title": "Ak ťa tento článok v niečom oslovil…",
        "follow": "Sleduj:", "share": "Zdieľaj:", "copy": "Kopírovať odkaz", "copied": "Skopírované ✓",
        "fb_page": "Stránka na Facebooku", "yt": "Kanál YouTube", "li_page": "Stránka na LinkedIne",
        "others": "Čítaj aj v iných jazykoch:",
        "notice": "Preklad vytvoril Claude (Anthropic) z maďarského originálu. Opravy od rodených hovoriacich sú vítané.",
    },
    "cs": {
        "name": "Čeština", "locale": "cs_CZ",
        "kinek_label": "Komu je určen?", "kinek_prefix": "Tobě, pokud",
        "question": "Otázka pro tebe",
        "fb": "Sdílet na Facebooku", "more": "Další možnosti sdílení ↓",
        "share_title": "Pokud tě tento článek v něčem oslovil…",
        "follow": "Sleduj:", "share": "Sdílej:", "copy": "Kopírovat odkaz", "copied": "Zkopírováno ✓",
        "fb_page": "Stránka na Facebooku", "yt": "Kanál YouTube",
        "others": "Čti i v jiných jazycích:",
        "notice": "Překlad vytvořil Claude (Anthropic) z maďarského originálu. Opravy od rodilých mluvčích jsou vítány.",
    },
    "pl": {
        "name": "Polski", "locale": "pl_PL",
        "kinek_label": "Dla kogo?", "kinek_prefix": "Dla ciebie, jeśli",
        "question": "Pytanie do ciebie",
        "fb": "Udostępnij na Facebooku", "more": "Więcej sposobów udostępniania ↓",
        "share_title": "Jeśli ten tekst coś w tobie poruszył…",
        "follow": "Obserwuj:", "share": "Udostępnij:", "copy": "Kopiuj link", "copied": "Skopiowano ✓",
        "fb_page": "Strona na Facebooku", "yt": "Kanał YouTube",
        "others": "Czytaj także w innych językach:",
        "notice": "Tłumaczenie wykonał Claude (Anthropic) z węgierskiego oryginału. Poprawki od rodzimych użytkowników języka są mile widziane.",
    },
    "sr": {
        "name": "Српски", "locale": "sr_RS",
        "kinek_label": "Коме је намењено?", "kinek_prefix": "Теби, ако",
        "question": "Питање за тебе",
        "fb": "Подели на Фејсбуку", "more": "Још дељења ↓",
        "share_title": "Ако те је овај текст у нечему дотакао…",
        "follow": "Прати:", "share": "Подели:", "copy": "Копирај линк", "copied": "Копирано ✓",
        "fb_page": "Фејсбук страница", "yt": "Јутјуб канал",
        "others": "Читај и на другим језицима:",
        "notice": "Превод је урадио Claude (Anthropic) према мађарском оригиналу. Исправке изворних говорника су добродошле.",
    },
    "hr": {
        "name": "Hrvatski", "locale": "hr_HR",
        "kinek_label": "Kome je namijenjeno?", "kinek_prefix": "Tebi, ako",
        "question": "Pitanje za tebe",
        "fb": "Podijeli na Facebooku", "more": "Još dijeljenja ↓",
        "share_title": "Ako te ovaj tekst u nečemu dotaknuo…",
        "follow": "Prati:", "share": "Podijeli:", "copy": "Kopiraj poveznicu", "copied": "Kopirano ✓",
        "fb_page": "Facebook stranica", "yt": "YouTube kanal",
        "others": "Čitaj i na drugim jezicima:",
        "notice": "Prijevod je izradio Claude (Anthropic) prema mađarskom izvorniku. Ispravci izvornih govornika su dobrodošli.",
    },
    "sl": {
        "name": "Slovenščina", "locale": "sl_SI",
        "kinek_label": "Komu je namenjeno?", "kinek_prefix": "Tebi, če",
        "question": "Vprašanje zate",
        "fb": "Deli na Facebooku", "more": "Več možnosti deljenja ↓",
        "share_title": "Če te je ta zapis v čem nagovoril…",
        "follow": "Spremljaj:", "share": "Deli:", "copy": "Kopiraj povezavo", "copied": "Kopirano ✓",
        "fb_page": "Stran na Facebooku", "yt": "Kanal YouTube",
        "others": "Beri tudi v drugih jezikih:",
        "notice": "Prevod je pripravil Claude (Anthropic) po madžarskem izvirniku. Popravki naravnih govorcev so dobrodošli.",
    },
    "uk": {
        "name": "Українська", "locale": "uk_UA",
        "kinek_label": "Кому це адресовано?", "kinek_prefix": "Тобі, якщо",
        "question": "Питання до тебе",
        "fb": "Поділитися у Facebook", "more": "Інші способи поширення ↓",
        "share_title": "Якщо ця стаття чимось тебе зачепила…",
        "follow": "Стеж:", "share": "Поділися:", "copy": "Копіювати посилання", "copied": "Скопійовано ✓",
        "fb_page": "Сторінка у Facebook", "yt": "Канал YouTube",
        "others": "Читай також іншими мовами:",
        "notice": "Переклад виконав Claude (Anthropic) з угорського оригіналу. Виправлення від носіїв мови вітаються.",
    },
    "rue": {
        "name": "Русиньскый", "locale": "uk_UA",
        "kinek_label": "Кому є адресоване?", "kinek_prefix": "Тобі, кедь",
        "question": "Звідованя ку тобі",
        "fb": "Подїлити на Facebooku", "more": "Інакше подїлити ↓",
        "share_title": "Кедь тя тота статя дачым зачепила…",
        "follow": "Слїдуй:", "share": "Подїль ся:", "copy": "Копіровати одказ", "copied": "Скопіроване ✓",
        "fb_page": "Сторінка на Facebooku", "yt": "Канал YouTube",
        "others": "Чітай і на іншых языках:",
        "notice": "Переклад зробив Claude (Anthropic) з мадярьского оріґіналу. Поправкы од бесїдників русиньского языка суть вітаны.",
    },
    "de": {
        "name": "Deutsch", "locale": "de_DE",
        "kinek_label": "Für wen?", "kinek_prefix": "Für dich, wenn",
        "question": "Eine Frage an dich",
        "fb": "Auf Facebook teilen", "more": "Weitere Möglichkeiten zum Teilen ↓",
        "share_title": "Wenn dich dieser Beitrag berührt hat…",
        "follow": "Folge:", "share": "Teile:", "copy": "Link kopieren", "copied": "Kopiert ✓",
        "fb_page": "Facebook-Seite", "yt": "YouTube-Kanal",
        "others": "Auch in anderen Sprachen lesen:",
        "notice": "Übersetzt von Claude (Anthropic) aus dem ungarischen Original. Korrekturen von Muttersprachlern sind willkommen.",
    },
    "fr": {
        "name": "Français", "locale": "fr_FR",
        "kinek_label": "Pour qui ?", "kinek_prefix": "Pour toi, si",
        "question": "Une question pour toi",
        "fb": "Partager sur Facebook", "more": "Autres façons de partager ↓",
        "share_title": "Si cet article a touché quelque chose en toi…",
        "follow": "Suis :", "share": "Partage :", "copy": "Copier le lien", "copied": "Copié ✓",
        "fb_page": "Page Facebook", "yt": "Chaîne YouTube",
        "others": "Lis-le aussi dans d’autres langues :",
        "notice": "Traduit par Claude (Anthropic) à partir de l’original hongrois. Les corrections des locuteurs natifs sont les bienvenues.",
    },
    "ru": {
        "name": "Русский", "locale": "ru_RU",
        "kinek_label": "Для кого это?", "kinek_prefix": "Для тебя, если",
        "question": "Вопрос к тебе",
        "fb": "Поделиться в Facebook", "more": "Другие способы поделиться ↓",
        "share_title": "Если эта статья чем-то тебя задела…",
        "follow": "Следи:", "share": "Поделись:", "copy": "Копировать ссылку", "copied": "Скопировано ✓",
        "fb_page": "Страница в Facebook", "yt": "Канал YouTube",
        "others": "Читай также на других языках:",
        "notice": "Перевод выполнил Claude (Anthropic) с венгерского оригинала. Исправления от носителей языка приветствуются.",
    },
    "es": {
        "name": "Español", "locale": "es_ES",
        "kinek_label": "¿Para quién es?", "kinek_prefix": "Para ti, si",
        "question": "Una pregunta para ti",
        "fb": "Compartir en Facebook", "more": "Otras formas de compartir ↓",
        "share_title": "Si este artículo tocó algo en ti…",
        "follow": "Sigue:", "share": "Comparte:", "copy": "Copiar enlace", "copied": "Copiado ✓",
        "fb_page": "Página de Facebook", "yt": "Canal de YouTube",
        "others": "Léelo también en otros idiomas:",
        "notice": "Traducido por Claude (Anthropic) del original húngaro. Las correcciones de hablantes nativos son bienvenidas.",
    },
    "pt": {
        "name": "Português", "locale": "pt_PT",
        "kinek_label": "Para quem é?", "kinek_prefix": "Para ti, se",
        "question": "Uma pergunta para ti",
        "fb": "Partilhar no Facebook", "more": "Outras formas de partilhar ↓",
        "share_title": "Se este artigo tocou algo em ti…",
        "follow": "Segue:", "share": "Partilha:", "copy": "Copiar ligação", "copied": "Copiado ✓",
        "fb_page": "Página do Facebook", "yt": "Canal do YouTube",
        "others": "Lê também noutras línguas:",
        "notice": "Traduzido por Claude (Anthropic) a partir do original húngaro. Correções de falantes nativos são bem-vindas.",
    },
    "zh": {
        "name": "中文", "locale": "zh_CN",
        "kinek_label": "这篇文章写给谁？", "kinek_prefix": "写给你，如果",
        "question": "给你的一个问题",
        "fb": "分享到 Facebook", "more": "更多分享方式 ↓",
        "share_title": "如果这篇文章触动了你……",
        "follow": "关注：", "share": "分享：", "copy": "复制链接", "copied": "已复制 ✓",
        "fb_page": "Facebook 主页", "yt": "YouTube 频道",
        "others": "也可以用其他语言阅读：",
        "notice": "本文由 Claude（Anthropic）根据匈牙利语原文翻译。欢迎母语读者指正。",
    },
    "ar": {
        "name": "العربية", "locale": "ar_AR",
        "kinek_label": "لمن هذا المقال؟", "kinek_prefix": "لك، إذا",
        "question": "سؤال لك",
        "fb": "شارك على فيسبوك", "more": "طرق أخرى للمشاركة ↓",
        "share_title": "إذا لمس هذا المقال شيئًا فيك…",
        "follow": "تابع:", "share": "شارك:", "copy": "انسخ الرابط", "copied": "تم النسخ ✓",
        "fb_page": "صفحة فيسبوك", "yt": "قناة يوتيوب",
        "others": "اقرأه أيضًا بلغات أخرى:",
        "notice": "ترجمة Claude (Anthropic) عن الأصل المجري. نرحّب بتصحيحات الناطقين باللغة.",
    },
    "hi": {
        "name": "हिन्दी", "locale": "hi_IN",
        "kinek_label": "यह किसके लिए है?", "kinek_prefix": "तुम्हारे लिए, अगर",
        "question": "तुमसे एक सवाल",
        "fb": "Facebook पर साझा करो", "more": "साझा करने के और तरीके ↓",
        "share_title": "अगर इस लेख ने तुम्हारे भीतर कुछ छुआ…",
        "follow": "फ़ॉलो करो:", "share": "साझा करो:", "copy": "लिंक कॉपी करो", "copied": "कॉपी हो गया ✓",
        "fb_page": "Facebook पेज", "yt": "YouTube चैनल",
        "others": "दूसरी भाषाओं में भी पढ़ो:",
        "notice": "हंगेरियन मूल से Claude (Anthropic) द्वारा अनूदित। मातृभाषी पाठकों के सुधारों का स्वागत है।",
    },
    "ja": {
        "name": "日本語", "locale": "ja_JP",
        "kinek_label": "誰のための記事？", "kinek_prefix": "あなたへ――もし",
        "question": "あなたへの問い",
        "fb": "Facebookでシェア", "more": "その他のシェア方法 ↓",
        "share_title": "この記事が心に触れたなら…",
        "follow": "フォロー：", "share": "シェア：", "copy": "リンクをコピー", "copied": "コピーしました ✓",
        "fb_page": "Facebookページ", "yt": "YouTubeチャンネル",
        "others": "他の言語でも読む：",
        "notice": "ハンガリー語の原文から Claude（Anthropic）が翻訳しました。ネイティブの方からの修正を歓迎します。",
    },
    "rom": {
        "name": "Romani", "locale": "hu_HU",
        "kinek_label": "Kaske si?", "kinek_prefix": "Tuke, te",
        "question": "Jekh pušipe tuke",
        "fb": "Ulav pe Facebook", "more": "Aver droma te ulaves ↓",
        "share_title": "Te kado lil astardas vareso ande tute…",
        "follow": "Dikh:", "share": "Ulav:", "copy": "Kopisar o link", "copied": "Kopisardo ✓",
        "fb_page": "Facebook rig", "yt": "YouTube kanalo",
        "others": "Ginav vi ande aver čhiba:",
        "notice": "Kado paruvipe kerdas o Claude (Anthropic) andar o ungrikano lil. Te žanes romanes, bahtales primisarasa ćire pravime.",
    },
    "en": {
        "name": "English", "locale": "en_GB",
        "kinek_label": "Who is this for?", "kinek_prefix": "For you, if",
        "question": "A question for you",
        "fb": "Share on Facebook", "more": "More ways to share ↓",
        "share_title": "If this article touched something in you…",
        "follow": "Follow:", "share": "Share:", "copy": "Copy link", "copied": "Copied ✓",
        "fb_page": "Facebook page", "yt": "YouTube channel", "li_page": "LinkedIn page",
        "others": "Read it in other languages too:",
        "notice": "Translated by Claude (Anthropic) from the Hungarian original. Corrections are welcome.",
    },
}


# Jobbról balra írt nyelvek: a cikk dir="rtl" jelölést kap.
RTL_LANGS = {"ar"}


def ui_labels(lang: str) -> dict[str, str]:
    return LANGS.get(lang, HU_LABELS)


def split_frontmatter(text: str, path: Path) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError(f"{path} has no YAML front matter")
    marker = text.find("\n---\n", 4)
    if marker == -1:
        raise ValueError(f"{path} has an unterminated YAML front matter block")
    values: dict[str, str] = {}
    for line in text[4:marker].splitlines():
        key, separator, value = line.partition(":")
        if not separator:
            raise ValueError(f"Invalid front matter in {path}: {line}")
        value = value.strip()
        values[key.strip()] = json.loads(value) if value.startswith('"') else value
    return values, text[marker + 5 :]


def load_document(path: Path) -> Document:
    metadata, body = split_frontmatter(
        filesystem_path(path).read_text(encoding="utf-8"), path
    )
    return Document(
        title=metadata["title"],
        date=metadata.get("date", ""),
        body=body,
        slug=urllib.parse.unquote(path.stem),
        image=""
        if metadata.get("image", "-") in {"-", "", "null", "None"}
        else metadata["image"],
        image_alt=metadata.get("image_alt", ""),
        image_caption=metadata.get("image_caption", ""),
        path=path,
        alias=metadata.get("alias", ""),
        lead=metadata.get("lead", ""),
        kerdes=metadata.get("kerdes", ""),
        kinek=metadata.get("kinek", ""),
        tema=metadata.get("tema", ""),
        kereses=tuple(
            part.strip() for part in metadata.get("kereses", "").split(";") if part.strip()
        ),
        lang=metadata.get("lang", "hu") or "hu",
        eredeti=metadata.get("eredeti", ""),
        film=metadata.get("film", ""),
        resz=int(metadata.get("resz", "0") or 0),
        video=metadata.get("video", ""),
        noindex=metadata.get("noindex", "").strip().casefold() in {"igen", "yes", "true", "1"},
    )


def documents() -> tuple[list[Document], list[Document], Document | None]:
    pages: list[Document] = []
    root_page = None
    for path in sorted(CONTENT.glob("*.md")):
        page = load_document(path)
        if path.name == "_index.md":
            root_page = page
        else:
            pages.append(page)
    posts = [
        load_document(path)
        for path in sorted((CONTENT / "blog").rglob("*.md"))
        if path.name != "blog.md"
    ]
    posts.sort(key=lambda item: (item.date, item.title.casefold()), reverse=True)
    return pages, posts, root_page


def prefixed_url(value: str) -> str:
    if BASE_PATH and value.startswith("/") and not value.startswith("//"):
        return f"{BASE_PATH}{value}"
    return value


def add_responsive_image_attributes(rendered: str) -> str:
    if not IMAGE_MANIFEST_PATH.exists():
        return rendered
    manifest = json.loads(IMAGE_MANIFEST_PATH.read_text(encoding="utf-8"))

    def enhance(match: re.Match) -> str:
        tag = match.group(0)
        src_match = re.search(r'\bsrc=["\']([^"\']+)["\']', tag)
        if not src_match:
            return tag
        info = manifest.get(src_match.group(1))
        if not info:
            return tag
        attributes = []
        if info.get("srcset"):
            attributes.append(f'srcset="{html.escape(info["srcset"], quote=True)}"')
            attributes.append('sizes="(max-width: 760px) 100vw, 900px"')
        if info.get("width") and not re.search(r"\bwidth=", tag):
            attributes.append(f'width="{info["width"]}"')
        if info.get("height") and not re.search(r"\bheight=", tag):
            attributes.append(f'height="{info["height"]}"')
        if attributes:
            tag = tag[:-1] + " " + " ".join(attributes) + ">"
        return tag

    return re.sub(r"<img\b[^>]*>", enhance, rendered)


def remove_missing_local_images(rendered: str) -> str:
    def replace(match: re.Match) -> str:
        tag = match.group(0)
        source_match = re.search(r'\bsrc=["\']([^"\']+)["\']', tag)
        if not source_match:
            return tag
        source = html.unescape(source_match.group(1))
        parsed = urllib.parse.urlsplit(source)
        if parsed.scheme or parsed.netloc or not parsed.path.startswith("/"):
            return tag
        path = urllib.parse.unquote(parsed.path)
        if BASE_PATH and path.startswith(f"{BASE_PATH}/"):
            path = path[len(BASE_PATH) :]
        if filesystem_path(CONTENT / path.lstrip("/")).is_file():
            return tag
        MISSING_LOCAL_IMAGE_SOURCES.add(source)
        alt_match = re.search(r'\balt=["\']([^"\']*)["\']', tag)
        return html.escape(html.unescape(alt_match.group(1))) if alt_match else ""

    return re.sub(r"<img\b[^>]*>", replace, rendered)


def rewrite_legacy_post_links(rendered: str) -> str:
    def replace(match: re.Match) -> str:
        raw = html.unescape(match.group(2))
        parsed = urllib.parse.urlsplit(raw)
        if parsed.scheme and (
            parsed.scheme not in {"http", "https"}
            or parsed.netloc.casefold() not in {"matedomokos.hu", "www.matedomokos.hu"}
        ):
            return match.group(0)
        if not parsed.scheme and parsed.netloc:
            return match.group(0)
        path_parts = [urllib.parse.unquote(part) for part in parsed.path.strip("/").split("/") if part]
        is_blog_path = len(path_parts) == 2 and path_parts[0].casefold() == "blog"
        if len(path_parts) != 1 and not is_blog_path:
            return match.group(0)

        route_slug = normalized_route_slug(path_parts[-1])
        key = route_slug.casefold()
        canonical_slug = ""
        route_prefix = ""
        if not is_blog_path and key in MOVED_PAGES:
            return f"{match.group(1)}{html.escape(MOVED_PAGES[key], quote=True)}{match.group(3)}"
        if is_blog_path:
            if key in BLOG_SLUGS:
                canonical_slug = route_slug
            else:
                canonical_slug = BLOG_ALIASES.get(key, "")
            route_prefix = "/blog/"
        elif key in PAGE_ALIASES:
            canonical_slug = PAGE_ALIASES[key]
            route_prefix = "/"
        elif key in PAGE_SLUGS:
            return match.group(0)
        elif key in BLOG_SLUGS:
            canonical_slug = route_slug
            route_prefix = "/blog/"
        else:
            canonical_slug = BLOG_ALIASES.get(key, "")
            route_prefix = "/blog/"
        if not canonical_slug:
            return match.group(0)
        target = urllib.parse.urlunsplit(
            (
                "",
                "",
                f"{route_prefix}{urllib.parse.quote(canonical_slug, safe='-_.~')}/",
                parsed.query,
                parsed.fragment,
            )
        )
        return f"{match.group(1)}{html.escape(target, quote=True)}{match.group(3)}"

    return re.sub(r'(href=["\'])([^"\']+)(["\'])', replace, rendered)


def render_markdown(text: str) -> str:
    rendered = MD.convert(text)
    MD.reset()
    rendered = remove_missing_local_images(rendered)
    rendered = add_responsive_image_attributes(rendered)
    rendered = rewrite_legacy_post_links(rendered)
    if BASE_PATH:
        rendered = re.sub(
            r'((?:href|src)=["\'])/(?!/)',
            lambda match: f"{match.group(1)}{BASE_PATH}/",
            rendered,
        )
        rendered = re.sub(
            r'(srcset=["\'])([^"\']+)(["\'])',
            lambda match: match.group(1)
            + ", ".join(
                f"{prefixed_url(part.strip().rsplit(' ', 1)[0])} "
                f"{part.strip().rsplit(' ', 1)[1]}"
                for part in match.group(2).split(",")
                if part.strip()
            )
            + match.group(3),
            rendered,
        )
    return rendered


def href(path: str) -> str:
    return f"{BASE_PATH}{path}"


def social_meta(meta: dict | None) -> str:
    """Előnézeti adatok a Facebooknak és más megosztó oldalaknak."""
    if not meta:
        return ""
    attr = lambda value: html.escape(str(value), quote=True)
    lines = [
        f'<link rel="canonical" href="{attr(meta["url"])}">',
        '<meta property="og:type" content="article">',
        f'<meta property="og:locale" content="{attr(meta.get("locale", "hu_HU"))}">',
        f'<meta property="og:site_name" content="{attr(SITE_NAME)}">',
        f'<meta property="og:url" content="{attr(meta["url"])}">',
        f'<meta property="og:title" content="{attr(meta["title"])}">',
        f'<meta property="og:description" content="{attr(meta["description"])}">',
        f'<meta property="og:image" content="{attr(meta["image"])}">',
        '<meta property="og:image:type" content="image/jpeg">',
        f'<meta property="og:image:alt" content="{attr(meta.get("image_alt") or meta["title"])}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{attr(meta["title"])}">',
        f'<meta name="twitter:description" content="{attr(meta["description"])}">',
        f'<meta name="twitter:image" content="{attr(meta["image"])}">',
    ]
    if meta.get("width") and meta.get("height"):
        lines.insert(8, f'<meta property="og:image:width" content="{meta["width"]}">')
        lines.insert(9, f'<meta property="og:image:height" content="{meta["height"]}">')
    if meta.get("published"):
        lines.append(f'<meta property="article:published_time" content="{attr(meta["published"])}">')
    return "\n  ".join(lines)


def meta_description(text: str, limit: int = 155) -> str:
    """Keresőtalálat-leírás: legfeljebb ~155 karakter, szóhatáron vágva (a Google a hosszabbat levágja)."""
    return share_excerpt(text, limit)


def layout(title: str, content: str, description: str = "", meta: dict | None = None, head_extra: str = "", lang: str = "hu", versions: dict | None = None) -> str:
    versions = versions or (meta or {}).get("versions", {})
    if lang != "hu" and lang in kezdolap.KEZDOLAPOK:
        # Román, szlovák és angol írások: a fejléc és a lábléc is az írás nyelvén (2026. december).
        header, footer = kezdolap.iras_keret(sys.modules[__name__], lang, versions)
    else:
        header = f"""<header class="site-header">
    <div class="brand-wrap">
      <a class="brand" href="{href('/')}"><span class="brand-name">Máté Domokos</span><span class="brand-sub">Személyes oldal · Írások</span></a>
      {kezdolap.nyelvvalaszto(sys.modules[__name__], lang, versions)}
    </div>
    <nav aria-label="Fő navigáció">
      <a href="{href('/blog/')}">Írások</a>
      <a href="{href('/temak/')}">Témák</a>
      <a href="{href('/filmek/')}">Filmek</a>
      <a href="{href('/rolam/')}">Rólam</a>
      <a href="{href('/online-kozossegeim/')}">Online közösségeim</a>
      <a href="{href('/ajanlott/')}">Ajánlott</a>
      <a href="{href('/kapcsolat/')}">Kapcsolat</a>
    </nav>
    {kereso.urlap(sys.modules[__name__], lang)}
  </header>"""
        footer = f"""<footer class="site-footer">
    <a class="footer-brand" href="{href('/')}">Máté Domokos</a>
    <nav aria-label="Lábléc navigáció">
      <a href="{MAIN_SITE_URL}">MD Megvalósító Rendszer</a>
      <a href="{MAIN_SITE_URL}fogalomtar/">MD Fogalomtár</a>
      <a href="{MAIN_SITE_URL}gyik/">MD Gyakori kérdések</a>
      <a href="{href('/kapcsolat/')}">Kapcsolat</a>
      <a href="{href('/adatkezelesi-tajekoztato/')}">Adatkezelési tájékoztató</a>
      <a href="https://www.facebook.com/mate.domokos/">Facebook</a>
      <a href="https://www.youtube.com/@MD_Megvalosito_Rendszer">YouTube</a>
      <a href="https://www.linkedin.com/in/mate-domokos-31204060/">LinkedIn</a>
      <a href="https://www.instagram.com/domokos.mate/">Instagram</a>
      <a href="https://www.tiktok.com/@133matedomokos">TikTok</a>
    </nav>
    <span>© Máté Domokos 2026 – MD. Minden jog fenntartva.</span>
  </footer>"""
    main_site = MAIN_SITE_BAR.get(lang, MAIN_SITE_BAR["hu"])
    safe_title = html.escape(title)
    safe_description = html.escape(meta_description(description or title), quote=True)
    return f"""<!doctype html>
<html lang="{html.escape(lang, quote=True)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{safe_description}">
  <title>{safe_title if len(title) + len(SITE_NAME) + 3 > TITLE_LIMIT else f"{safe_title} · {html.escape(SITE_NAME)}"}</title>
  {social_meta(meta)}
  {head_extra}
  <link rel="preload" href="{href('/assets/fonts/gelasio-latin-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{href('/assets/fonts/gelasio-latin-ext-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{href('/assets/fonts/playfair-display-latin-wght-normal.woff2')}" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{href('/assets/site.css')}">
  <link rel="icon" href="{href('/assets/favicon.svg')}" type="image/svg+xml">
  <link rel="alternate" type="application/rss+xml" title="{html.escape(SITE_NAME, quote=True)}" href="{SITE_URL}/feed.xml">
</head>
<body>
  <div class="topbar">
    <a href="{main_site[0]}"><span class="topbar-lead">{main_site[1]}</span> <span class="topbar-btn">{main_site[2]} →</span></a>
  </div>
  {header}
  <main id="content">{content}</main>
  {footer}
</body>
</html>
"""


def document_body(document: Document) -> str:
    rendered = render_markdown(document.body)
    if document.lang in kezdolap.FOGALOMTAR:  # a saját nyelvű Fogalomtárra mutasson
        rendered = rendered.replace(
            f'href="{MAIN_SITE_URL}fogalomtar/"',
            f'href="{MAIN_SITE_URL}{kezdolap.FOGALOMTAR[document.lang][0]}"',
        )
    return rendered


def date_label(value: str) -> str:
    match = re.match(r"(\d{4})-(\d{2})-(\d{2})", value)
    if not match:
        return value
    year, month, day = map(int, match.groups())
    months = (
        "január", "február", "március", "április", "május", "június",
        "július", "augusztus", "szeptember", "október", "november", "december",
    )
    if not 1 <= month <= 12 or not 1 <= day <= 31:
        return value
    return f"{year}. {months[month - 1]} {day}."


def datetime_attribute(value: str) -> str:
    return value.replace(" ", "T", 1)


def normalized_route_slug(value: str) -> str:
    value = urllib.parse.unquote(value)
    value = "".join(
        character
        for character in value
        if unicodedata.category(character) not in {"So", "Sk", "Cf"}
        and character != "\u20e3"
        and not "\ufe00" <= character <= "\ufe0f"
    )
    return re.sub(r"-{2,}", "-", value).strip("-") or "content"


def image_element(
    source: str,
    alt: str,
    width: int = 0,
    height: int = 0,
    srcset: str = "",
    sizes: str = "(max-width: 760px) 100vw, 900px",
    loading: str = "lazy",
    priority: bool | None = None,
) -> str:
    attributes = [
        f'src="{html.escape(prefixed_url(source), quote=True)}"',
        f'alt="{html.escape(alt, quote=True)}"',
        f'loading="{loading}"',
        'decoding="async"',
    ]
    if priority if priority is not None else loading == "eager":
        attributes.append('fetchpriority="high"')
    if width:
        attributes.append(f'width="{width}"')
    if height:
        attributes.append(f'height="{height}"')
    if srcset:
        prefixed_srcset = ", ".join(
            f"{prefixed_url(candidate.strip().rsplit(' ', 1)[0])} "
            f"{candidate.strip().rsplit(' ', 1)[1]}"
            for candidate in srcset.split(",")
            if candidate.strip()
        )
        attributes.append(f'srcset="{html.escape(prefixed_srcset, quote=True)}"')
        attributes.append(f'sizes="{html.escape(sizes, quote=True)}"')
    return f"<img {' '.join(attributes)}>"


def featured_image(document: Document, class_name: str, position: int | None = None) -> str:
    if not document.image:
        return ""
    image_path = filesystem_path(CONTENT / "images" / document.image)
    if not image_path.is_file():
        raise FileNotFoundError(f"Featured image not found: {image_path}")
    source = f"/images/{document.image}"
    image_info = IMAGE_MANIFEST.get(source, {})
    image = image_element(
        source,
        document.image_alt or document.title,
        image_info.get("width", 0),
        image_info.get("height", 0),
        image_info.get("srcset", ""),
        "(max-width: 699px) 100vw, (max-width: 1399px) 46vw, 640px"
        if class_name == "post-card-image"
        else "(max-width: 760px) 100vw, 900px",
        # Az első sor kártyaképei azonnal látszanak: nem lustán töltjük őket,
        # és a legelső kapja a legnagyobb prioritást (gyorsabb első megjelenés).
        "eager" if class_name == "featured-image" or (position is not None and position < 3) else "lazy",
        True if class_name == "featured-image" or position == 0 else (False if position is not None else None),
    )
    caption = ""
    if class_name == "featured-image" and document.image_caption:
        # Képaláírás: csak a bejegyzés saját oldalán, a kártyákon nem.
        caption_html = markdown.markdown(document.image_caption)
        caption_html = re.sub(r"^<p>(.*)</p>$", r"\1", caption_html.strip(), flags=re.S)
        caption = f"<figcaption>{caption_html}</figcaption>"
    return f'<figure class="{class_name}">{image}{caption}</figure>'


def post_card(post: Document, position: int | None = None) -> str:
    # A kártyán a kép díszítő: a cím ugyanabban a linkben áll, ezért üres alt,
    # különben a képleírás a cikk-kivonat elé kerülne (Google, felolvasók).
    image = featured_image(post, "post-card-image", position).replace(
        f'alt="{html.escape(post.image_alt or post.title, quote=True)}"', 'alt=""', 1
    )
    post_url = href(f"/blog/{urllib.parse.quote(post.slug, safe='-_.~')}/")
    lead = post.lead or plain_excerpt(post, 220)
    return f"""<article class="post-card">
  <a class="post-card-link" href="{post_url}">{image}<h2>{html.escape(post.title)}</h2></a>
  <p class="post-card-lead">{html.escape(lead)}</p>
  <time datetime="{html.escape(datetime_attribute(post.date))}">{html.escape(date_label(post.date))}</time>
</article>"""


OG_WIDTH = 1200


def share_excerpt(rendered: str, limit: int = 200) -> str:
    text = re.sub(r"<[^>]+>", " ", rendered)
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:–-")
    return cut + "…"


def share_image(post: Document, rendered: str) -> tuple[str, int, int]:
    """JPG előnézeti kép a megosztáshoz (a Facebook az AVIF-et nem mindig mutatja)."""
    candidates = []
    if post.image:
        candidates.append(CONTENT / "images" / post.image)
    for source in re.findall(r'<img[^>]+src="([^"]+)"', rendered):
        path = urllib.parse.unquote(urllib.parse.urlsplit(source).path)
        if BASE_PATH and path.startswith(BASE_PATH):
            path = path[len(BASE_PATH):]
        if path.startswith("/images/"):
            candidates.append(CONTENT / path.lstrip("/"))
    for candidate in candidates:
        source_path = filesystem_path(candidate)
        if not source_path.is_file():
            continue
        try:
            with Image.open(source_path) as picture:
                picture = picture.convert("RGB")
                if picture.width > OG_WIDTH:
                    picture = picture.resize(
                        (OG_WIDTH, round(picture.height * OG_WIDTH / picture.width)),
                        Image.LANCZOS,
                    )
                target = filesystem_path(OUTPUT / "images" / "megosztas" / f"{post.slug}.jpg")
                target.parent.mkdir(parents=True, exist_ok=True)
                picture.save(target, "JPEG", quality=82, optimize=True)
                url = f"{SITE_URL}{BASE_PATH}/images/megosztas/{urllib.parse.quote(post.slug, safe='-_.~')}.jpg"
                return url, picture.width, picture.height
        except (OSError, ValueError):
            continue
    return f"{SITE_URL}{BASE_PATH}/assets/og-default.jpg", 1200, 630


def share_links(url: str, title: str) -> dict[str, str]:
    q = lambda value: urllib.parse.quote(value, safe="")
    both = f"{title} {url}"
    return {
        "facebook": f"https://www.facebook.com/sharer/sharer.php?u={q(url)}",
        "whatsapp": f"https://wa.me/?text={q(both)}",
        "viber": f"viber://forward?text={q(both)}",
        "telegram": f"https://t.me/share/url?url={q(url)}&text={q(title)}",
        "x": f"https://x.com/intent/post?url={q(url)}&text={q(title)}",
        "linkedin": f"https://www.linkedin.com/sharing/share-offsite/?url={q(url)}",
        "email": f"mailto:?subject={q(title)}&body={q(both)}",
    }


def share_top(url: str, title: str, lang: str = "hu") -> str:
    links = share_links(url, title)
    lab = ui_labels(lang)
    return (
        '<div class="share-top">'
        f'<a class="share-btn share-facebook" href="{html.escape(links["facebook"], quote=True)}" '
        f'target="_blank" rel="noopener">{html.escape(lab["fb"])}</a>'
        f'<a class="share-more" href="#megosztas">{html.escape(lab["more"])}</a>'
        + ('<a class="share-more" href="#hozzaszolasok">Hozzászólások ↓</a>' if HYVOR_WEBSITE_ID and lang == "hu" else "")
        + "</div>"
    )


HU_SHARE_INVITE = '<p class="share-invite">Kövesd és oszd meg – nem kötelességből, hanem igazodásból. Ami a REND-ből a tiéd lett, az akkor marad élő, ha továbbadod. Lehet, hogy valakinek épp ez a néhány sor nyitja meg a saját világos pillanatát.</p>'


def share_bar(url: str, title: str, lang: str = "hu") -> str:
    lab = ui_labels(lang)
    links = share_links(url, title)
    labels = [
        ("facebook", "Facebook"),
        ("whatsapp", "WhatsApp"),
        ("viber", "Viber"),
        ("telegram", "Telegram"),
        ("x", "X (Twitter)"),
        ("linkedin", "LinkedIn"),
        ("email", "E-mail"),
    ]
    buttons = "".join(
        f'<a class="share-btn share-{key}" href="{html.escape(links[key], quote=True)}"'
        + ("" if key in {"viber", "email"} else ' target="_blank" rel="noopener"')
        + f">{label}</a>"
        for key, label in labels
    )
    safe_url = html.escape(url, quote=True)
    safe_title = html.escape(title, quote=True)
    invite = HU_SHARE_INVITE if lang == "hu" else ""
    return f"""<section class="share" id="megosztas" aria-label="Megosztás">
  <p class="share-title">{html.escape(lab["share_title"])}</p>
  {invite}
  <p class="share-label">{html.escape(lab["follow"])}</p>
  <div class="share-buttons follow-buttons"><a class="share-btn share-facebook" href="https://www.facebook.com/MDMegvalositoRendszer/" target="_blank" rel="noopener">{html.escape(lab["fb_page"])}</a><a class="share-btn share-youtube" href="https://www.youtube.com/@MD_Megvalosito_Rendszer?sub_confirmation=1" target="_blank" rel="noopener">{html.escape(lab["yt"])}</a><a class="share-btn share-linkedin" href="https://www.linkedin.com/company/145388523/" target="_blank" rel="noopener">{html.escape(lab.get("li_page", "LinkedIn"))}</a></div>
  <p class="share-label">{html.escape(lab["share"])}</p>
  <div class="share-buttons">{buttons}<button type="button" class="share-btn share-copy" data-url="{safe_url}" data-done="{html.escape(lab["copied"], quote=True)}">{html.escape(lab["copy"])}</button><button type="button" class="share-btn share-native" data-url="{safe_url}" data-title="{safe_title}" hidden>Továbbiak (Messenger, Instagram…)</button></div>
</section>
<script>
document.querySelectorAll('.share-copy').forEach(function (b) {{
  b.addEventListener('click', function () {{
    var done = function () {{ b.textContent = b.dataset.done || 'Kimásolva ✓'; }};
    if (navigator.clipboard) {{ navigator.clipboard.writeText(b.dataset.url).then(done, function () {{ window.prompt('Másold ki a linket:', b.dataset.url); }}); }}
    else {{ window.prompt('Másold ki a linket:', b.dataset.url); }}
  }});
}});
if (navigator.share) {{
  document.querySelectorAll('.share-native').forEach(function (b) {{
    b.hidden = false;
    b.addEventListener('click', function () {{ navigator.share({{ title: b.dataset.title, url: b.dataset.url }}).catch(function () {{}}); }});
  }});
}}
</script>"""


def image_lightbox() -> str:
    """Kattintásra teljes képernyős nézet a bejegyzés képeihez (borító és szövegközi képek)."""
    return """<div class="lightbox" id="kepnagyito" role="dialog" aria-modal="true" aria-label="Kép teljes képernyőn" hidden>
  <button type="button" class="lightbox-close" aria-label="Bezárás">×</button>
  <div class="lightbox-stage"><img class="lightbox-img" alt=""></div>
  <p class="lightbox-hint">Koppints a képre a nagyításhoz · Esc vagy × a bezáráshoz</p>
</div>
<script>
(function () {
  var box = document.getElementById('kepnagyito');
  if (!box) return;
  var big = box.querySelector('.lightbox-img');
  var closeBtn = box.querySelector('.lightbox-close');
  var opener = null;
  function largest(img) {
    var best = img.currentSrc || img.src, bestW = 0;
    (img.getAttribute('srcset') || '').split(',').forEach(function (part) {
      var bits = part.trim().split(/\\s+/);
      var w = parseInt(bits[1], 10) || 0;
      if (bits[0] && w > bestW) { bestW = w; best = bits[0]; }
    });
    return best;
  }
  function open(img) {
    opener = img;
    big.src = largest(img);
    big.alt = img.alt || '';
    box.classList.remove('is-zoomed');
    box.hidden = false;
    document.documentElement.classList.add('lightbox-open');
    closeBtn.focus();
  }
  function close() {
    box.hidden = true;
    box.classList.remove('is-zoomed');
    big.removeAttribute('src');
    document.documentElement.classList.remove('lightbox-open');
    if (opener) opener.focus();
  }
  document.querySelectorAll('.article .featured-image img, .article .prose img').forEach(function (img) {
    if (img.closest('a')) return;
    img.classList.add('zoomable');
    img.setAttribute('tabindex', '0');
    img.setAttribute('role', 'button');
    img.setAttribute('title', 'Kattints a teljes képernyős nézethez');
    img.addEventListener('click', function () { open(img); });
    img.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(img); }
    });
  });
  big.addEventListener('click', function (e) { e.stopPropagation(); box.classList.toggle('is-zoomed'); });
  closeBtn.addEventListener('click', close);
  box.addEventListener('click', function (e) { if (e.target === box || e.target.classList.contains('lightbox-stage')) close(); });
  document.addEventListener('keydown', function (e) { if (!box.hidden && e.key === 'Escape') close(); });
})();
</script>"""


# MD-ajánló doboz (2026. december 14., Domi kérése): minden bejegyzés végén – a záró kérdés
# előtt – a bejegyzés saját „kinek” mondatából kiindulva a Programra mutat, mint lehetséges
# megoldásra. Nem sürget és nem ígér: a REND szerint csak megmutatja az utat.
MD_PROGRAM_URL = "https://mdmegvalositorendszer.hu/"
MD_BOX: dict[str, dict[str, str]] = {
    "hu": {"label": "Egy út, ami segíthet",
           "text": "Ha {kinek}: az {program} lépésről lépésre, napi gyakorlatokkal segít abban, hogy a felismerésből tartós változás legyen. Kötelezettség nélkül megismerheted.",
           "program": "MD Megvalósító Rendszer – Újjászületési és Helyreállítási Program",
           "link": "Ismerd meg a Programot →", "note": ""},
    "en": {"label": "A path that can help",
           "text": "If {kinek}: the {program} helps you, step by step and with daily practice, to turn insight into lasting change. You can explore it with no obligation.",
           "program": "MD Implementation System – Rebirth and Restoration Programme",
           "link": "Discover the Programme →", "note": "(Hungarian-language site)"},
    "ro": {"label": "O cale care te poate ajuta",
           "text": "Dacă {kinek}: {program} te ajută pas cu pas, cu exerciții zilnice, să transformi înțelegerea într-o schimbare durabilă. Îl poți cunoaște fără nicio obligație.",
           "program": "Sistemul de Realizare MD – Programul de Renaștere și Restaurare",
           "link": "Descoperă Programul →", "note": "(site în limba maghiară)"},
    "sk": {"label": "Cesta, ktorá môže pomôcť",
           "text": "Ak {kinek}: {program} ti krok za krokom a každodenným nácvikom pomáha premeniť poznanie na trvalú zmenu. Môžeš ho spoznať bez akéhokoľvek záväzku.",
           "program": "Realizačný systém MD – Program znovuzrodenia a obnovy",
           "link": "Spoznaj Program →", "note": "(stránka v maďarčine)"},
    "cs": {"label": "Cesta, která může pomoci",
           "text": "Pokud {kinek}: {program} ti krok za krokem a každodenním cvičením pomáhá proměnit poznání v trvalou změnu. Můžeš ho poznat bez jakéhokoli závazku.",
           "program": "Realizační systém MD – Program znovuzrození a obnovy",
           "link": "Poznej Program →", "note": "(stránka v maďarštině)"},
    "pl": {"label": "Droga, która może pomóc",
           "text": "Jeśli {kinek}: {program} krok po kroku, dzięki codziennej praktyce, pomaga zamienić zrozumienie w trwałą zmianę. Możesz go poznać bez żadnych zobowiązań.",
           "program": "System Realizacji MD – Program Odrodzenia i Odnowy",
           "link": "Poznaj Program →", "note": "(strona w języku węgierskim)"},
    "sr": {"label": "Пут који може да помогне",
           "text": "Ако {kinek}: {program} ти корак по корак, свакодневном праксом, помаже да увид претвориш у трајну промену. Можеш да га упознаш без икакве обавезе.",
           "program": "MD систем остварења – Програм поновног рођења и обнове",
           "link": "Упознај Програм →", "note": "(страница на мађарском)"},
    "hr": {"label": "Put koji može pomoći",
           "text": "Ako {kinek}: {program} ti korak po korak, svakodnevnom praksom, pomaže da uvid pretvoriš u trajnu promjenu. Možeš ga upoznati bez ikakve obveze.",
           "program": "MD sustav ostvarenja – Program ponovnog rođenja i obnove",
           "link": "Upoznaj Program →", "note": "(stranica na mađarskom)"},
    "sl": {"label": "Pot, ki lahko pomaga",
           "text": "Če {kinek}: {program} ti korak za korakom, z vsakodnevno vadbo, pomaga, da spoznanje spremeniš v trajno spremembo. Spoznaš ga lahko brez kakršne koli obveznosti.",
           "program": "Sistem uresničevanja MD – Program ponovnega rojstva in obnove",
           "link": "Spoznaj Program →", "note": "(stran v madžarščini)"},
    "uk": {"label": "Шлях, який може допомогти",
           "text": "Якщо {kinek}: {program} крок за кроком, щоденною практикою допомагає перетворити усвідомлення на тривку зміну. Ти можеш ознайомитися з нею без жодних зобов’язань.",
           "program": "Система втілення MD – Програма відродження і відновлення",
           "link": "Дізнайся про Програму →", "note": "(сторінка угорською)"},
    "rue": {"label": "Путь, котрый може помочі",
            "text": "Кедь {kinek}: {program} крок за кроком, каждоденнов практиков помагать, обы з познаня была тырвала зміна. Можеш ся з нёв познакомити без жадного обовязку.",
            "program": "Сістема реалізації MD – Проґрама новонародженя і обновы",
            "link": "Спознай Проґраму →", "note": "(сторінка по мадярськы)"},
    "de": {"label": "Ein Weg, der helfen kann",
           "text": "Wenn {kinek}: {program} hilft dir Schritt für Schritt und mit täglicher Übung, aus Einsicht eine dauerhafte Veränderung werden zu lassen. Du kannst es unverbindlich kennenlernen.",
           "program": "Das MD-Verwirklichungssystem – Programm der Wiedergeburt und Wiederherstellung",
           "link": "Lerne das Programm kennen →", "note": "(ungarischsprachige Seite)"},
    "fr": {"label": "Un chemin qui peut aider",
           "text": "Si {kinek} : le {program} t’aide, pas à pas et par une pratique quotidienne, à transformer la prise de conscience en changement durable. Tu peux le découvrir sans aucun engagement.",
           "program": "Système de réalisation MD – Programme de renaissance et de restauration",
           "link": "Découvre le Programme →", "note": "(site en hongrois)"},
    "ru": {"label": "Путь, который может помочь",
           "text": "Если {kinek}: {program} шаг за шагом, ежедневной практикой помогает превратить осознание в прочную перемену. Ты можешь познакомиться с ней без каких-либо обязательств.",
           "program": "Система воплощения MD – Программа возрождения и восстановления",
           "link": "Узнай о Программе →", "note": "(страница на венгерском)"},
    "es": {"label": "Un camino que puede ayudar",
           "text": "Si {kinek}: el {program} te ayuda, paso a paso y con práctica diaria, a convertir la comprensión en un cambio duradero. Puedes conocerlo sin ningún compromiso.",
           "program": "Sistema de Realización MD – Programa de Renacimiento y Restauración",
           "link": "Conoce el Programa →", "note": "(sitio en húngaro)"},
    "pt": {"label": "Um caminho que pode ajudar",
           "text": "Se {kinek}: o {program} ajuda-te, passo a passo e com prática diária, a transformar a compreensão numa mudança duradoura. Podes conhecê-lo sem qualquer compromisso.",
           "program": "Sistema de Realização MD – Programa de Renascimento e Restauração",
           "link": "Conhece o Programa →", "note": "(site em húngaro)"},
    "zh": {"label": "一条可以帮助你的路",
           "text": "如果{kinek}：{program}通过每日练习，一步一步帮助你把领悟变成持久的改变。你可以毫无负担地去了解它。",
           "program": "MD实现体系——重生与修复计划",
           "link": "了解这个计划 →", "note": "（匈牙利语网站）"},
    "ar": {"label": "طريق يمكن أن يساعد",
           "text": "إذا {kinek}: فإن {program} يساعدك خطوة بخطوة، وبممارسة يومية، على تحويل الفهم إلى تغيير دائم. يمكنك التعرّف عليه دون أي التزام.",
           "program": "نظام التحقيق MD – برنامج الولادة الجديدة والاستعادة",
           "link": "تعرّف على البرنامج ←", "note": "(موقع باللغة المجرية)"},
    "hi": {"label": "एक राह जो मदद कर सकती है",
           "text": "अगर {kinek}: तो {program} रोज़ के अभ्यास से, कदम-दर-कदम, समझ को स्थायी बदलाव में बदलने में तुम्हारी मदद करता है। तुम इसे बिना किसी बाध्यता के जान सकते हो।",
           "program": "MD साकार प्रणाली – पुनर्जन्म और पुनर्स्थापना कार्यक्रम",
           "link": "कार्यक्रम को जानो →", "note": "(हंगेरियन भाषा की साइट)"},
    "ja": {"label": "助けになりうる道",
           "text": "もし{kinek}なら――{program}は、日々の実践を通して一歩ずつ、気づきを長続きする変化へと変える手助けをします。義務なしで知ることができます。",
           "program": "MD実現システム――再生と回復のプログラム",
           "link": "プログラムを知る →", "note": "（ハンガリー語のサイト）"},
    "rom": {"label": "Jekh drom, so šaj te žutil",
            "text": "Te {kinek}: {program} žutil tut pas pas, sakodivesutne butjasa, te ačhol andar o haljaripe jekh zurali paruvipe. Šaj prinžanes les bi nisavo phandlipe.",
            "program": "O MD Sistemo – O Programo le Nevo Biandipnasqo thaj le Kerdipnasqo Pale",
            "link": "Prinžan o Programo →", "note": "(ungrikane čhibaqi sajta)"},
}


def md_program_box(post: Document) -> str:
    """A Programra mutató doboz a bejegyzés végén, a bejegyzés saját „kinek” mondatával."""
    lab = MD_BOX.get(post.lang) or MD_BOX["en"]
    program = f'<strong>{html.escape(lab["program"])}</strong>'
    if post.kinek:
        text = html.escape(lab["text"]).replace("{program}", program).replace(
            "{kinek}", html.escape(post.kinek.rstrip(". ")))
    else:
        first = html.escape(lab["text"]).split(":", 1)[1].strip()
        text = first.replace("{program}", program)
        text = text[0].upper() + text[1:] if not text.startswith("<") else text
    # Ahol a központi oldalnak van saját nyelvű kezdőlapja, oda visz, megjegyzés nélkül.
    program_url = MAIN_SITE_BAR[post.lang][0] if post.lang in MAIN_SITE_BAR else MD_PROGRAM_URL
    if post.lang in MAIN_SITE_BAR:
        lab = {**lab, "note": ""}
    note = f' <span class="md-program-note">{html.escape(lab["note"])}</span>' if lab["note"] else ""
    return f"""<aside class="md-program" aria-label="{html.escape(lab['label'], quote=True)}">
  <p class="md-program-label">{html.escape(lab['label'])}</p>
  <p class="md-program-text">{text}</p>
  <p class="md-program-cta"><a href="{program_url}">{html.escape(lab['link'])}</a>{note}</p>
</aside>"""


# Tisztázási kérés minden bejegyzés végén (Domi kérése, 2026-12-17): ami meg nem értett
# marad, elhomályosítja azt is, ami utána jön. A Fogalomtár magyar nyelvű.
CLARIFY_NOTE: dict[str, tuple[str, str]] = {
    "hu": ("Ha valamit nem értettél, ne lépj tovább rajta: tisztázd. Egy meg nem értett szó elhomályosíthatja mindazt, ami utána jön.", "MD Fogalomtár →"),
    "en": ("If something was unclear to you, do not move on past it: clear it up. One misunderstood word can cloud everything that follows.", "MD Glossary (in Hungarian) →"),
    "ro": ("Dacă ceva nu ți-a fost clar, nu trece mai departe: lămurește-l. Un singur cuvânt neînțeles poate întuneca tot ce urmează.", "Glosarul MD (în limba maghiară) →"),
    "sk": ("Ak ti niečo nebolo jasné, neprechádzaj ďalej: objasni si to. Jediné nepochopené slovo môže zatemniť všetko, čo nasleduje.", "Slovník pojmov MD (v maďarčine) →"),
    "cs": ("Pokud ti něco nebylo jasné, nepokračuj dál: vyjasni si to. Jediné nepochopené slovo může zatemnit vše, co následuje.", "Slovník pojmů MD (v maďarštině) →"),
    "pl": ("Jeśli coś było dla ciebie niejasne, nie idź dalej: wyjaśnij to. Jedno niezrozumiane słowo może zaciemnić wszystko, co następuje.", "Słownik pojęć MD (po węgiersku) →"),
    "de": ("Wenn dir etwas unklar war, geh nicht darüber hinweg: kläre es. Ein einziges unverstandenes Wort kann alles trüben, was danach kommt.", "MD-Glossar (auf Ungarisch) →"),
    "fr": ("Si quelque chose n’était pas clair pour toi, ne passe pas outre : éclaircis-le. Un seul mot mal compris peut obscurcir tout ce qui suit.", "Glossaire MD (en hongrois) →"),
    "es": ("Si algo no te quedó claro, no sigas adelante: acláralo. Una sola palabra no entendida puede nublar todo lo que viene después.", "Glosario MD (en húngaro) →"),
    "pt": ("Se algo não ficou claro para ti, não passes à frente: esclarece-o. Uma única palavra mal compreendida pode turvar tudo o que vem depois.", "Glossário MD (em húngaro) →"),
    "ru": ("Если тебе что-то было непонятно, не иди дальше: проясни это. Одно непонятое слово может затуманить всё, что следует за ним.", "Глоссарий MD (на венгерском) →"),
    "uk": ("Якщо тобі щось було незрозуміло, не йди далі: проясни це. Одне незрозуміле слово може затьмарити все, що йде після нього.", "Глосарій MD (угорською) →"),
    "zh": ("如果有什么地方你没有弄懂，不要跳过它：先把它弄清楚。一个没有理解的词，可能会让后面的一切都变得模糊。", "MD 术语表（匈牙利语）→"),
    "ja": ("わからないところがあったら、そのまま先へ進まず、はっきりさせてください。理解されないまま残った一語が、その後に続くすべてを曇らせることがあります。", "MD用語集（ハンガリー語）→"),
    "ar": ("إذا لم يكن شيء ما واضحًا لك، فلا تتجاوزه: وضّحه. كلمة واحدة لم تُفهم قد تحجب وضوح كل ما يأتي بعدها.", "مسرد مصطلحات MD (باللغة المجرية) ←"),
    "hi": ("अगर कोई बात तुम्हें स्पष्ट नहीं हुई, तो उसे छोड़कर आगे मत बढ़ो: उसे स्पष्ट करो। एक भी न समझा गया शब्द उसके बाद आने वाली हर बात को धुँधला कर सकता है।", "MD शब्दावली (हंगेरियन में) →"),
}


def clarify_note(post: Document) -> str:
    text, link = CLARIFY_NOTE.get(post.lang) or CLARIFY_NOTE["en"]
    path = "fogalomtar/"
    if post.lang in kezdolap.FOGALOMTAR:  # van saját nyelvű Fogalomtár
        path, name = kezdolap.FOGALOMTAR[post.lang]
        link = f"{name} →"
    return (f'<p class="clarify-note">{html.escape(text)} '
            f'<a href="{MAIN_SITE_URL}{path}">{html.escape(link)}</a></p>')


def closing_question(post: Document) -> str:
    if not post.kerdes:
        return ""
    if post.lang != "hu":
        label = html.escape(ui_labels(post.lang)["question"])
        return f"""<aside class="closing-question" aria-label="{label}">
  <p class="closing-question-label">{label}</p>
  <p class="closing-question-text">{html.escape(post.kerdes)}</p>
</aside>"""
    target = "#hozzaszolasok" if HYVOR_WEBSITE_ID else "#visszajelzes"
    return f"""<aside class="closing-question" aria-label="Kérdés hozzád">
  <p class="closing-question-label">Kérdés hozzád</p>
  <p class="closing-question-text">{html.escape(post.kerdes)}</p>
  <a class="closing-question-link" href="{target}">Írd meg a válaszodat ↓</a>
</aside>"""


# SalesAutopilot-űrlap (Domi által megadott beágyazó kód) – SZÓ SZERINT, változtatás nélkül.
SALESAUTOPILOT_FORM_EMBED = """<div id="mmform339223" class="mmform" style="position: relative; padding-bottom: 300px; height: 0; overflow: hidden; max-width: 100%;"></div>
<script type="text/javascript">
var uniqueId = 3392231794854362663,
	listId = 172831,
	formId = 339223,
	iwidth=420,
	mmDomain='salesautopilot.s3.amazonaws.com',
	secondMMDomain='sw.marketingszoftverek.hu',
	spancont=false,
	secure='https:' == (document.location.protocol)?true:false;
</script>
<script type="text/javascript" src="https://d1ursyhqs5x9h1.cloudfront.net/sw/scripts/mm-embed-iframe-1.19.min.js"></script>"""


def feedback_section(post: Document, url: str) -> str:
    # A korábbi „Tetszett ez az írás?” blokk helyén a SalesAutopilot-űrlap áll.
    return '<section class="feedback feedback-sa" id="visszajelzes" aria-label="Visszajelzés">\n' + SALESAUTOPILOT_FORM_EMBED + '\n</section>'


def comments_section(post: Document, url: str) -> str:
    if not HYVOR_WEBSITE_ID:
        return ""
    attr = lambda value: html.escape(value, quote=True)
    return f"""<section class="comments" id="hozzaszolasok" aria-label="Hozzászólások">
  <h2>Hozzászólások</h2>
  <p class="comments-note">Írd meg a gondolataidat! Regisztráció nem kell, elég egy név. A hozzászólások jóváhagyás után jelennek meg. Az adatkezelésről az <a href="{href('/adatkezelesi-tajekoztato/')}">adatkezelési tájékoztatóban</a> olvashatsz.</p>
  <hyvor-talk-comments website-id="{attr(HYVOR_WEBSITE_ID)}" page-id="{attr(post.slug)}" page-title="{attr(post.title)}" page-url="{attr(url)}" language="hu" loading="lazy"></hyvor-talk-comments>
  <script async src="https://talk.hyvor.com/embed/embed.js" type="module"></script>
</section>"""


def post_href(post: Document) -> str:
    return href(f"/blog/{urllib.parse.quote(post.slug, safe='-_.~')}/")


def clean_title(title: str) -> str:
    """Cím a keresőknek: a …(?)… jelzés, emojik és szélső idézőjelek nélkül."""
    text = re.sub(r"[.…]+\s*\(\?\)\s*[.…]*", "", title)
    text = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", text)
    text = text.strip().strip('"„”“').strip().rstrip(",:")
    return re.sub(r"\s+", " ", text) or title


TITLE_LIMIT = 65  # a Google kb. 60–65 karakter után levágja vagy átírja a találati címet


def search_title(post: Document) -> str:
    """A böngészőfül és a Google-találat címe, legfeljebb ~65 karakter.

    Sorrend: teljes cím + fő keresett kifejezés; a cím fő része (az első „ – ” előtt)
    + kifejezés; a teljes cím; végül csak a kifejezés. A teljes cím a H1-ben és a
    megosztási előnézetben változatlan marad.
    """
    base = clean_title(post.title)
    phrase = post.kereses[0] if post.kereses else ""
    phrase = f"{phrase[0].upper()}{phrase[1:]}" if phrase else ""
    if not phrase or (phrase.casefold() in base.casefold() and len(base) <= TITLE_LIMIT):
        return base
    head = re.split(r"\s[–—-]\s|(?<=[?!])\s", base, maxsplit=1)[0].strip()

    def stems(text: str) -> set[str]:
        return {w[:5] for w in re.findall(r"\w+", text.casefold()) if len(w) > 3}

    phrase_stems = stems(phrase)
    for part, candidate in ((base, f"{base} – {phrase}"), (head, f"{head} – {phrase}")):
        part_stems = stems(part)
        if part_stems and len(part_stems & phrase_stems) / len(part_stems) >= 0.5:
            continue  # a kifejezés csak megismételné a címet
        if len(candidate) <= TITLE_LIMIT:
            return candidate
    if len(base) <= TITLE_LIMIT:
        return base
    return phrase


def audience_box(post: Document) -> str:
    if not post.kinek:
        return ""
    if post.lang != "hu":
        lab = ui_labels(post.lang)
        return f"""<aside class="audience" aria-label="{html.escape(lab['kinek_label'], quote=True)}">
  <p class="audience-label">{html.escape(lab['kinek_label'])}</p>
  <p class="audience-text">{html.escape(lab['kinek_prefix'])} {html.escape(post.kinek)}.</p>
</aside>"""
    topic = ""
    if post.film in FILMS:
        topic = f'<a class="audience-topic" href="{href("/filmek/")}">Filmek a tisztességről →</a>'
    elif post.tema in TOPICS:
        topic = (
            f'<a class="audience-topic" href="{href(f"/tema/{post.tema}/")}">'
            f"Téma: {html.escape(TOPICS[post.tema][0])} →</a>"
        )
    return f"""<aside class="audience" aria-label="Kinek szól ez az írás">
  <p class="audience-label">Kinek szól?</p>
  <p class="audience-text">Neked, ha {html.escape(post.kinek)}.</p>
  {topic}
</aside>"""


def related_posts(post: Document, posts: list[Document], limit: int = 3) -> list[Document]:
    # A filmrészek írásai külön, a Filmek oldalon élnek (2026. december): nem ajánljuk
    # őket más írások alatt, és a filmrészek alatt a sorozat doboza ajánl helyettük.
    if post.film:
        return []
    same = [p for p in posts if p.tema == post.tema and p.slug != post.slug and not p.film]
    position = {p.slug: i for i, p in enumerate(posts)}
    me = position[post.slug]
    same.sort(key=lambda p: abs(position[p.slug] - me))
    return same[:limit]


def film_parts(slug: str, posts: list[Document]) -> list[Document]:
    return sorted((p for p in posts if p.film == slug and p.lang == "hu"), key=lambda p: (p.resz, p.date))


def film_part_url(post: Document) -> str:
    """A filmrész saját YouTube-címe a bejegyzés `video:` sorából; ha nincs, a teljes sorozat."""
    if post.video:
        return "https://www.youtube.com/watch?" + urllib.parse.urlencode({"v": post.video})
    return ""


def film_watch(post: Document) -> str:
    if post.film not in FILMS or post.lang != "hu" or not film_part_url(post):
        return ""
    # Névelő: „az” az 1., 5. (és pl. 50.) előtt, minden más rész előtt „a”.
    article = "Az" if post.resz and str(post.resz)[0] in "15" and len(str(post.resz)) in (1, 2) and not (10 <= post.resz <= 19) else "A"
    label = f"{article} {post.resz}. rész megtekintése a YouTube-on" if post.resz else "A film megtekintése a YouTube-on"
    return (
        f'<p class="film-watch"><a href="{html.escape(film_part_url(post), quote=True)}" rel="noopener">'
        f"▶ {html.escape(label)} →</a></p>"
    )


def film_box(post: Document, posts: list[Document]) -> str:
    if post.film not in FILMS or post.lang != "hu":
        return ""
    film = FILMS[post.film]
    items = []
    for p in film_parts(post.film, posts):
        label = p.title
        if p.slug == post.slug:
            items.append(f'<li><strong>{html.escape(label)}</strong> (ezt olvasod most)</li>')
        else:
            link = href("/blog/" + urllib.parse.quote(p.slug, safe="-_.~") + "/")
            items.append(f'<li><a href="{link}">{html.escape(label)}</a></li>')
    return f"""<aside class="related film-series" aria-label="A filmsorozat részei">
  <p class="related-title">Film a tisztességről: {html.escape(film["name"])}</p>
  <ul>{''.join(items)}</ul>
  {film_watch(post)}
  <p><a class="related-more" href="{html.escape(film_list_url(post.film), quote=True)}" rel="noopener">{html.escape(film.get("link_label", "A teljes sorozat a YouTube-on →"))}</a></p>
  <p><a class="related-more" href="{href('/filmek/')}">Minden film a tisztességről →</a></p>
</aside>"""


def film_list_url(slug: str) -> str:
    film = FILMS.get(slug, {})
    if film.get("playlist"):
        return "https://www.youtube.com/playlist?" + urllib.parse.urlencode({"list": film["playlist"]})
    return film.get("url", "")


def write_film_pages(posts: list[Document]) -> list[str]:
    # Felépítés (2026. december, Domi kérése): Filmek → Sorozatok (sorozatcím alatt az
    # epizódok) és Egyedi filmek (filmcím alatt a bemutató írások).
    series_blocks, film_blocks = [], []
    for slug, film in FILMS.items():
        parts = film_parts(slug, posts)
        if not parts:
            continue
        link = (
            f'<p><a class="related-more" href="{html.escape(film_list_url(slug), quote=True)}" rel="noopener">'
            f'{html.escape(film.get("link_label", "A teljes sorozat a YouTube-on →"))}</a></p>'
        )
        if film.get("tipus") == "sorozat":
            items = "".join(
                f'<li><a href="{href("/blog/" + urllib.parse.quote(p.slug, safe="-_.~") + "/")}">{html.escape(p.title)}</a></li>'
                for p in parts
            )
            series_blocks.append(f"""<section class="film-section" id="{html.escape(slug, quote=True)}">
  <h3>{html.escape(film["name"])}</h3>
  <p class="topic-intro">{html.escape(film["intro"])}</p>
  {link}
  <p class="film-count">Epizódok ({len(parts)}):</p>
  <ol class="film-episodes">{items}</ol>
</section>""")
        else:
            film_blocks.append(f"""<section class="film-section" id="{html.escape(slug, quote=True)}">
  <h3>{html.escape(film["name"])}</h3>
  <p class="topic-intro">{html.escape(film["intro"])}</p>
  {link}
  <div class="post-grid">{''.join(post_card(p, index) for index, p in enumerate(parts))}</div>
</section>""")
    if not series_blocks and not film_blocks:
        return []
    toc = []
    groups = []
    if series_blocks:
        toc.append(f'<a href="#sorozatok">Sorozatok ({len(series_blocks)})</a>')
        groups.append(f'<section class="film-group" id="sorozatok"><h2>Sorozatok</h2>{"".join(series_blocks)}</section>')
    if film_blocks:
        toc.append(f'<a href="#egyedi-filmek">Egyedi filmek ({len(film_blocks)})</a>')
        groups.append(f'<section class="film-group" id="egyedi-filmek"><h2>Egyedi filmek</h2>{"".join(film_blocks)}</section>')
    content = f"""<section class="blog-archive topic-page films">
  <h1>Filmek</h1>
  <p class="topic-intro">Ezek a filmek nem részei az <a href="{MAIN_SITE_URL}">MD Megvalósító Rendszer – Újjászületési és Helyreállítási Programnak</a>, hanem kísérői: élő, hétköznapi jeleneteken mutatják meg, hogyan működik a tisztesség és a tiszteletlenség, mit ad és mibe kerül. Minden filmhez tartozik írás, amely kiemeli belőle, ami a saját életedre lefordítható.</p>
  <nav class="film-toc" aria-label="Filmek csoportjai">{' · '.join(toc)}</nav>
  {''.join(groups)}
</section>"""
    write_page(
        OUTPUT / "filmek" / "index.html",
        "Filmek – sorozatok és egyedi filmek",
        content,
        "Filmek a tisztességről: sorozatok epizódonként és egyedi filmek ajánlói, amelyek élő példákon mutatják meg a tisztesség és a tiszteletlenség hatását – kísérő anyag az MD Megvalósító Rendszer mellé.",
        head_extra=page_alternates("/filmek/"),
    )
    return ["/filmek/"]


def related_section(post: Document, posts: list[Document]) -> str:
    related = related_posts(post, posts)
    if not related:
        return ""
    items = "".join(
        f'<li><a href="{post_href(p)}">{html.escape(p.title)}</a>'
        + (f'<span>Neked, ha {html.escape(p.kinek)}.</span>' if p.kinek else "")
        + "</li>"
        for p in related
    )
    more = ""
    if post.tema in TOPICS:
        more = (
            f'<a class="related-more" href="{href(f"/tema/{post.tema}/")}">'
            f"Minden írás ebben a témában: {html.escape(TOPICS[post.tema][0])} →</a>"
        )
    return f"""<section class="related" aria-label="Neked ajánlom még">
  <p class="related-title">Ha ez az írás neked szólt, ezeket is neked ajánlom:</p>
  <ul>{items}</ul>
  {more}
</section>"""


def article_jsonld(post: Document, url: str, description: str, image: str) -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": clean_title(post.title)[:110],
        "description": description,
        "url": url,
        "mainEntityOfPage": url,
        "image": image,
        "datePublished": datetime_attribute(post.date),
        "inLanguage": post.lang,
        "author": {"@type": "Person", "name": "Máté Domokos", "url": f"{SITE_URL}/rolam/"},
        "publisher": {"@type": "Person", "name": "Máté Domokos"},
    }
    if post.kereses:
        data["keywords"] = ", ".join(post.kereses)
    if post.tema in TOPICS:
        data["articleSection"] = TOPICS[post.tema][0]
    if post.kinek and post.lang == "hu":
        data["audience"] = {"@type": "Audience", "audienceType": f"Akinek: {post.kinek}"}
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{text}</script>'


def page_alternates(path: str) -> str:
    """A magyar oldal nyelvi változatainak jelölése a keresőknek."""
    return "\n  ".join(
        f'<link rel="alternate" hreflang="{lang}" href="{SITE_URL}{BASE_PATH}{url}">'
        for lang, url in kezdolap.OLDALAK.get(path, {}).items()
    )


def write_topic_pages(posts: list[Document]) -> list[str]:
    urls = []
    cards = []
    for slug, (name, intro) in TOPICS.items():
        topic_posts = [p for p in posts if p.tema == slug and not p.film]
        if not topic_posts:
            continue
        cards.append(
            f'<li><a href="{href(f"/tema/{slug}/")}"><strong>{html.escape(name)}</strong>'
            f"<span>{html.escape(intro)}</span><em>{len(topic_posts)} írás</em></a></li>"
        )
        content = f"""<section class="blog-archive topic-page">
  <p class="topic-back"><a href="{href('/temak/')}">← Minden téma</a></p>
  <h1>{html.escape(name)}</h1>
  <p class="topic-intro">{html.escape(intro)}</p>
  <div class="post-grid">{''.join(post_card(p, index) for index, p in enumerate(topic_posts))}</div>
</section>"""
        write_page(OUTPUT / "tema" / slug / "index.html", name, content, intro, head_extra=page_alternates(f"/tema/{slug}/"))
        urls.append(f"/tema/{slug}/")
    content = f"""<section class="page-content topics">
  <h1>Témák – mit keresel most?</h1>
  <p class="topic-intro">Válaszd ki, mi foglalkoztat most a leginkább: ott találod azokat az írásokat, amelyek neked szólnak.</p>
  <ul class="topic-list">{''.join(cards)}</ul>
</section>"""
    write_page(
        OUTPUT / "temak" / "index.html",
        "Témák",
        content,
        "Máté Domokos írásai témák szerint: önismeret, ego és elme, felelősség, kapcsolatok, hit, meditáció, magyarság és az MD Megvalósító Rendszer.",
        head_extra=page_alternates("/temak/"),
    )
    urls.append("/temak/")
    return urls


def modification_dates() -> dict[Path, str]:
    """A tartalomfájlok utolsó módosítási ideje a git-előzményekből, budapesti idő szerint
    (pl. 2026-12-17T15:57:15+01:00, ahogy a WordPress oldaltérképe is írja).

    Sekély klónban minden fájl a legutóbbi mentés idejét kapná, ezért ott (és git nélkül)
    üres; ilyenkor a fejléc dátuma marad az oldaltérképben.
    """
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", "-c", "core.quotePath=false", *args],
            cwd=CONTENT, capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout

    try:
        if git("rev-parse", "--is-shallow-repository").strip() == "true":
            print("Figyelem: sekély git-klón, az oldaltérkép a fejlécek dátumát használja.")
            return {}
        root = Path(git("rev-parse", "--show-toplevel").strip()).resolve()
        log = git("log", "--format=@%ct", "--name-only", "--no-renames", "--", ".")
    except (OSError, subprocess.CalledProcessError):
        return {}
    dates: dict[Path, str] = {}
    stamp = ""
    for line in log.splitlines():
        if line.startswith("@"):
            stamp = datetime.fromtimestamp(int(line[1:]), ZoneInfo("Europe/Budapest")).isoformat()
        elif line:
            dates.setdefault(root / line, stamp)
    return dates


def write_sitemap(paths: list[tuple[str, str]]) -> None:
    missing = [path for path, lastmod in paths if not lastmod]
    if missing:
        raise ValueError(f"Sitemap entries without modification date: {missing}")
    rows = "".join(
        f"  <url><loc>{html.escape(SITE_URL + href(path))}</loc>"
        + f"<lastmod>{html.escape(lastmod)}</lastmod></url>\n"
        for path, lastmod in paths
    )
    filesystem_path(OUTPUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + rows
        + "</urlset>\n",
        encoding="utf-8",
    )
    filesystem_path(OUTPUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}{BASE_PATH}/sitemap.xml\n",
        encoding="utf-8",
    )


def post_navigation(posts: list[Document], index: int) -> str:
    # Az előző/következő link a saját soron belül marad: filmrésznél ugyanannak a
    # filmnek a részei, más írásnál a filmrészek nélküli írások (2026. december).
    current = posts[index]
    posts = [p for p in posts if p.film == current.film]
    index = posts.index(current)
    links = []
    if index < len(posts) - 1:
        older = posts[index + 1]
        href_value = href(
            f"/blog/{urllib.parse.quote(older.slug, safe='-_.~')}/"
        )
        links.append(
            f'<a rel="prev" href="{href_value}">← {html.escape(older.title)}</a>'
        )
    if index > 0:
        newer = posts[index - 1]
        href_value = href(
            f"/blog/{urllib.parse.quote(newer.slug, safe='-_.~')}/"
        )
        links.append(
            f'<a rel="next" href="{href_value}">{html.escape(newer.title)} →</a>'
        )
    if not links:
        return ""
    return (
        '<nav class="post-navigation" aria-label="Bejegyzés navigáció">'
        + "".join(links)
        + "</nav>"
    )


def pagination(current_page: int, total_pages: int) -> str:
    if total_pages < 2:
        return ""
    links = []
    for number in range(1, total_pages + 1):
        target = "/blog/" if number == 1 else f"/blog/page/{number}/"
        if number == current_page:
            links.append(
                f'<span class="current-page" aria-current="page">{number}</span>'
            )
        else:
            links.append(f'<a href="{href(target)}">{number}</a>')
    previous = ""
    if current_page > 1:
        target = "/blog/" if current_page == 2 else f"/blog/page/{current_page - 1}/"
        previous = f'<a class="page-direction" rel="prev" href="{href(target)}">← Újabb bejegyzések</a>'
    following = ""
    if current_page < total_pages:
        following = (
            f'<a class="page-direction" rel="next" '
            f'href="{href(f"/blog/page/{current_page + 1}/")}">Régebbi bejegyzések →</a>'
        )
    return (
        '<nav class="pagination" aria-label="Blog oldalak">'
        f"{previous}<span class=\"page-numbers\">{''.join(links)}</span>{following}"
        "</nav>"
    )


def write_page(
    path: Path,
    title: str,
    content: str,
    description: str = "",
    meta: dict | None = None,
    head_extra: str = "",
    lang: str = "hu",
) -> None:
    versions = None
    if not (meta or {}).get("versions"):
        route = f"/{path.parent.relative_to(OUTPUT).as_posix()}/"
        versions = kezdolap.oldal_valtozatok(sys.modules[__name__], route)
        if not meta and "noindex" not in head_extra and 'rel="canonical"' not in head_extra:
            # Minden önálló, téma- és lapozóoldal megnevezi a saját hivatalos címét (2027. január):
            # enélkül a Google „párhuzamos oldal” hibát jelez, és maga választ címet.
            url = html.escape(f"{SITE_URL}{BASE_PATH}{urllib.parse.quote(route, safe='/-_.~')}", quote=True)
            head_extra = f'<link rel="canonical" href="{url}">\n  {head_extra}'.rstrip()
    path = filesystem_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(layout(title, content, description, meta, head_extra, lang, versions), encoding="utf-8")


def write_redirect(path: Path, title: str, target: str) -> None:
    target_url = target if target.startswith(("http://", "https://")) else href(target)
    safe_target = html.escape(target_url, quote=True)
    content = f"""<!doctype html>
<html lang="hu">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="refresh" content="0; url={safe_target}">
  <link rel="canonical" href="{safe_target}">
  <title>{html.escape(title)} · Máté Domokos</title>
</head>
<body>
  <p>Az oldal új címre költözött. <a href="{safe_target}">Tovább</a></p>
  <script>location.replace({json.dumps(target_url)});</script>
</body>
</html>
"""
    path = filesystem_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def filesystem_path(path: Path) -> Path:
    if os.name == "nt" and not str(path).startswith("\\\\?\\"):
        return Path("\\\\?\\" + str(path.resolve()))
    return path


def build_aliases(
    items: list[Document], canonical_slugs: set[str], label: str
) -> dict[str, str]:
    aliases: dict[str, str] = {}
    for item in items:
        if not item.alias:
            continue
        alias = normalized_route_slug(item.alias)
        key = alias.casefold()
        if key == item.slug.casefold():
            continue
        if key in canonical_slugs:
            raise ValueError(f"{label} alias {item.alias!r} collides with a canonical URL")
        if key in aliases:
            raise ValueError(f"Duplicate {label} alias: {item.alias!r}")
        aliases[key] = item.slug
    return aliases


def plain_excerpt(document: Document, limit: int = 280) -> str:
    text = re.sub(r"<[^>]+>", " ", render_markdown(document.body))
    text = html.unescape(re.sub(r"\s+", " ", text)).strip()
    if len(text) <= limit:
        return text
    return text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:–-") + "…"


def rfc822_date(value: str) -> str:
    from datetime import datetime
    from email.utils import format_datetime
    from zoneinfo import ZoneInfo

    try:
        moment = datetime.strptime(value[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        try:
            moment = datetime.strptime(value[:10], "%Y-%m-%d")
        except ValueError:
            return ""
    return format_datetime(moment.replace(tzinfo=ZoneInfo("Europe/Budapest")))


def write_feed(path: Path, posts: list[Document]) -> None:
    items = []
    for post in posts:
        link = f"{SITE_URL}/blog/{urllib.parse.quote(post.slug, safe='-_.~')}/"
        published = rfc822_date(post.date)
        items.append(
            "  <item>\n"
            f"    <title>{html.escape(post.title)}</title>\n"
            f"    <link>{html.escape(link)}</link>\n"
            f"    <guid isPermaLink=\"true\">{html.escape(link)}</guid>\n"
            + (f"    <pubDate>{published}</pubDate>\n" if published else "")
            + f"    <description>{html.escape(post.lead or plain_excerpt(post))}</description>\n"
            "  </item>"
        )
    last_build = rfc822_date(posts[0].date) if posts else ""
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "<channel>\n"
        f"  <title>{html.escape(SITE_NAME)}</title>\n"
        f"  <link>{SITE_URL}/blog/</link>\n"
        f'  <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        "  <description>Máté Domokos írásai az MD Megvalósító Rendszer útjáról.</description>\n"
        "  <language>hu</language>\n"
        + (f"  <lastBuildDate>{last_build}</lastBuildDate>\n" if last_build else "")
        + "\n".join(items)
        + "\n</channel>\n</rss>\n"
    )
    filesystem_path(path).write_text(feed, encoding="utf-8")


def post_url_for(post: Document) -> str:
    return f"{SITE_URL}{BASE_PATH}/blog/{urllib.parse.quote(post.slug, safe='-_.~')}/"


def language_versions(post: Document, groups: dict[str, list[Document]]) -> list[Document]:
    key = post.eredeti or post.slug
    return groups.get(key, [])


def language_switcher(post: Document, versions: list[Document]) -> str:
    if len(versions) < 2:
        return ""
    lab = ui_labels(post.lang)
    items = []
    for v in versions:
        name = html.escape(ui_labels(v.lang)["name"])
        if v.slug == post.slug:
            items.append(f'<li><strong aria-current="page">{name}</strong></li>')
        else:
            items.append(
                f'<li><a href="{post_href(v)}" hreflang="{html.escape(v.lang, quote=True)}" '
                f'lang="{html.escape(v.lang, quote=True)}">{name}</a></li>'
            )
    notice = (
        f'<p class="lang-notice">{html.escape(lab["notice"])}</p>' if lab["notice"] else ""
    )
    return f"""<nav class="lang-switch" aria-label="{html.escape(lab['others'], quote=True)}">
  <p class="lang-switch-label">{html.escape(lab['others'])}</p>
  <ul>{''.join(items)}</ul>
  {notice}
</nav>"""


def hreflang_links(versions: list[Document]) -> str:
    if len(versions) < 2:
        return ""
    lines = [
        f'<link rel="alternate" hreflang="{html.escape(v.lang, quote=True)}" href="{html.escape(post_url_for(v), quote=True)}">'
        for v in versions
    ]
    original = next((v for v in versions if v.lang == "hu"), versions[0])
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{html.escape(post_url_for(original), quote=True)}">')
    return "\n  ".join(lines)


def main() -> None:
    global BLOG_ALIASES, BLOG_SLUGS, IMAGE_MANIFEST, PAGE_ALIASES, PAGE_SLUGS
    if not CONTENT.is_dir():
        raise FileNotFoundError(f"Content directory not found: {CONTENT}")
    if filesystem_path(IMAGE_MANIFEST_PATH).exists():
        IMAGE_MANIFEST = json.loads(
            filesystem_path(IMAGE_MANIFEST_PATH).read_text(encoding="utf-8")
        )
    pages, posts, root_page = documents()
    BLOG_SLUGS = {post.slug.casefold() for post in posts}
    PAGE_SLUGS = {page.slug.casefold() for page in pages if page.slug != "blog"}
    BLOG_ALIASES = build_aliases(posts, BLOG_SLUGS, "Blog")
    PAGE_ALIASES = build_aliases(
        [page for page in pages if page.slug != "blog"], PAGE_SLUGS, "Page"
    )
    if not posts:
        raise FileNotFoundError(f"No blog posts found in {CONTENT / 'blog'}")
    all_posts = posts
    for post in all_posts:
        if post.lang not in LANGS:
            raise ValueError(f"Unknown lang '{post.lang}' in {post.path}")
        if post.lang != "hu" and post.eredeti.casefold() not in BLOG_SLUGS:
            raise ValueError(f"Translation {post.path} points to missing original '{post.eredeti}'")
    lang_groups: dict[str, list[Document]] = {}
    order = list(LANGS)
    for post in all_posts:
        lang_groups.setdefault(post.eredeti or post.slug, []).append(post)
    for versions in lang_groups.values():
        versions.sort(key=lambda v: order.index(v.lang))
    posts = [post for post in all_posts if post.lang == "hu"]

    if OUTPUT.exists():
        shutil.rmtree(filesystem_path(OUTPUT))
    (OUTPUT / "assets").mkdir(parents=True)
    (OUTPUT / "images").mkdir(parents=True)
    site_assets = Path(__file__).resolve().parents[1] / "assets"
    for asset in site_assets.rglob("*"):
        if asset.is_file():
            target = filesystem_path(OUTPUT / "assets" / asset.relative_to(site_assets))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(filesystem_path(asset), target)
    assets_root = filesystem_path(CONTENT / "assets")
    for asset in assets_root.rglob("*"):
        if asset.is_file():
            target = filesystem_path(OUTPUT / "assets" / asset.relative_to(assets_root))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(filesystem_path(asset), target)
    for image in (CONTENT / "images").rglob("*"):
        if image.is_file() and image.name != "_manifest.json":
            target = OUTPUT / "images" / image.relative_to(CONTENT / "images")
            filesystem_path(target).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(filesystem_path(image), filesystem_path(target))


    blog_page = next((page for page in pages if page.slug == "blog"), None)
    blog_intro = document_body(blog_page) if blog_page else ""
    per_page = 20
    # A filmrészekről szóló írások (`film:` mező) csak a Filmek oldalon és a témájukban
    # jelennek meg, az Írások listában nem, hogy ne legyenek két menüpontban is
    # (2026. december). Saját címük, a hírcsatorna és az oldaltérkép változatlan.
    archive_posts = [post for post in posts if not post.film]
    total_pages = math.ceil(len(archive_posts) / per_page)
    for current_page in range(1, total_pages + 1):
        page_posts = archive_posts[(current_page - 1) * per_page : current_page * per_page]
        archive = f"""<section class="blog-archive">
  {blog_intro}
  <div class="post-grid">{''.join(post_card(post, index) for index, post in enumerate(page_posts))}</div>
  {pagination(current_page, total_pages)}
</section>
"""
        archive_path = (
            OUTPUT / "blog" / "index.html"
            if current_page == 1
            else OUTPUT / "blog" / "page" / str(current_page) / "index.html"
        )
        archive_title = "Írások" if current_page == 1 else f"Írások – {current_page}. oldal"
        write_page(archive_path, archive_title, archive, ARCHIVE_DESCRIPTION)
    # A kezdőoldal négy nyelven, valamint a román, szlovák és angol írások listái.
    home_urls, home_count = kezdolap.write_all(sys.modules[__name__], all_posts)
    write_feed(OUTPUT / "feed.xml", posts[:FEED_SIZE])
    search_count = kereso.ir(sys.modules[__name__], kezdolap, pages, all_posts)

    for page in pages:
        if page.slug == "blog":
            continue
        content = f"""<article class="page-content">
  <h1>{html.escape(page.title)}</h1>
  <div class="prose">{document_body(page)}</div>
</article>"""
        alternates = page_alternates(f"/{page.slug}/")
        write_page(OUTPUT / page.slug / "index.html", page.title, content, page.title, head_extra=alternates)
        if page.alias and page.alias.casefold() != page.slug.casefold():
            write_redirect(
                OUTPUT / page.alias / "index.html",
                page.title,
                f"/{urllib.parse.quote(page.slug, safe='-_.~')}/",
            )

    # A CONTENT/archivum/ alatti írások nem jelennek meg (pl. a visszavont régi írások,
    # 2026. október); a régi címük az Írások oldalára visz.
    for archived in sorted((CONTENT / "archivum").rglob("*.md")):
        if archived.stem.casefold() in BLOG_SLUGS:
            raise ValueError(f"Archived post slug is also published: {archived.stem}")
        write_redirect(OUTPUT / "blog" / archived.stem / "index.html", "Archivált írás", "/blog/")

    for old_slug, target in MOVED_PAGES.items():
        if old_slug.casefold() in BLOG_SLUGS:
            raise ValueError(f"Moved page slug collides with a blog post: {old_slug}")
        write_redirect(OUTPUT / old_slug / "index.html", "Átköltözött oldal", target)

    render_list = [(index, post) for index, post in enumerate(posts)]
    render_list += [(-1, post) for post in all_posts if post.lang != "hu"]
    for index, post in render_list:
        body = document_body(post)
        if post.lang != "hu":
            # A Rólam és a Kapcsolat linkje a fordításokban a saját nyelvű oldalra visz.
            for path, versions_of_page in kezdolap.OLDALAK.items():
                if post.lang in versions_of_page:
                    body = body.replace(f'href="{href(path)}"', f'href="{href(versions_of_page[post.lang])}"')
        post_url = f"{SITE_URL}{BASE_PATH}/blog/{urllib.parse.quote(post.slug, safe='-_.~')}/"
        image_url, image_width, image_height = share_image(post, body)
        excerpt = post.lead or share_excerpt(body) or post.title
        versions = language_versions(post, lang_groups)
        switcher = language_switcher(post, versions)
        if post.lang == "hu":
            content = f"""<article class="page-content article">
  {featured_image(post, "featured-image")}
  <header class="article-header"><h1>{html.escape(post.title)}</h1>{audience_box(post)}{film_watch(post)}{share_top(post_url, post.title)}{switcher}</header>
  <div class="prose">{body}</div>
  {konyv_doboz.doboz(post.slug)}
  {clarify_note(post)}
  {md_program_box(post)}
  {closing_question(post)}
  {film_box(post, posts)}
  {related_section(post, posts)}
  {feedback_section(post, post_url)}
  {share_bar(post_url, post.title)}
  {comments_section(post, post_url)}
  {post_navigation(posts, index)}
</article>
{image_lightbox()}"""
        else:
            content = f"""<article class="page-content article" lang="{html.escape(post.lang, quote=True)}"{' dir="rtl"' if post.lang in RTL_LANGS else ""}>
  {featured_image(post, "featured-image")}
  <header class="article-header"><h1>{html.escape(post.title)}</h1>{audience_box(post)}{share_top(post_url, post.title, post.lang)}{switcher}</header>
  <div class="prose">{body}</div>
  {clarify_note(post)}
  {md_program_box(post)}
  {closing_question(post)}
  {share_bar(post_url, post.title, post.lang)}
</article>
{image_lightbox()}"""
        write_page(
            OUTPUT / "blog" / post.slug / "index.html",
            search_title(post),
            content,
            excerpt,
            {
                "url": post_url,
                "title": post.title,
                "description": excerpt,
                "image": image_url,
                "width": image_width,
                "height": image_height,
                "image_alt": post.image_alt,
                "published": datetime_attribute(post.date),
                "locale": ui_labels(post.lang)["locale"],
                "versions": {v.lang: post_href(v) for v in versions},
            },
            "\n  ".join(
                part
                for part in (
                    '<meta name="robots" content="noindex, follow">' if post.noindex else "",
                    article_jsonld(post, post_url, excerpt, image_url),
                    hreflang_links(versions),
                )
                if part
            ),
            post.lang,
        )
        if post.alias and post.alias.casefold() != post.slug.casefold():
            old_route = OUTPUT / "blog" / post.alias / "index.html"
            write_redirect(
                old_route,
                post.title,
                f"/blog/{urllib.parse.quote(post.slug, safe='-_.~')}/",
            )

    topic_urls = write_topic_pages(posts)
    topic_urls += write_film_pages(posts)
    # A lapozóoldalak (/blog/page/N/) nem kerülnek az oldaltérképbe: a bejegyzések
    # és a témaoldalak közvetlenül szerepelnek, a lapozók csak ismétlik őket.
    # Minden cím módosítási dátumot kap: az írások és oldalak a fájl utolsó módosításáét,
    # a gyűjtőoldalak a rajtuk szereplő írások közül a legfrissebbét.
    changed = modification_dates()

    def modified(document: Document) -> str:
        return changed.get(document.path.resolve()) or datetime.fromisoformat(
            document.date[:19]
        ).replace(tzinfo=ZoneInfo("Europe/Budapest")).isoformat()

    def newest(documents: list[Document]) -> str:
        return max(modified(document) for document in documents)

    listed = {
        f"/tema/{slug}/": [p for p in posts if p.tema == slug and not p.film] for slug in TOPICS
    }
    listed["/filmek/"] = [p for p in posts if p.film]
    sitemap = [(url, newest(listed_posts)) for url, listed_posts in home_urls]
    sitemap += [(url, newest(listed.get(url) or posts)) for url in topic_urls]
    sitemap += [
        (f"/{urllib.parse.quote(page.slug, safe='-_.~')}/", modified(page))
        for page in pages
        if page.slug != "blog"
    ]
    sitemap += [
        (f"/blog/{urllib.parse.quote(post.slug, safe='-_.~')}/", modified(post))
        for post in all_posts
        if not post.noindex
    ]
    write_sitemap(sitemap)

    page_count = (
        home_count
        + search_count
        + total_pages
        + len(pages)
        - 1
        + len(all_posts)
        + len(PAGE_ALIASES)
        + len(MOVED_PAGES)
        + len(BLOG_ALIASES)
    )
    print(
        f"Built {page_count} pages ({total_pages} blog archive pages) in {OUTPUT}"
    )
    if MISSING_LOCAL_IMAGE_SOURCES:
        examples = ", ".join(
            sorted(
                Path(urllib.parse.urlsplit(source).path).name
                for source in MISSING_LOCAL_IMAGE_SOURCES
            )[:5]
        )
        print(
            f"Warning: omitted {len(MISSING_LOCAL_IMAGE_SOURCES)} unavailable local image sources "
            f"from Markdown (examples: {examples})"
        )


if __name__ == "__main__":
    main()
