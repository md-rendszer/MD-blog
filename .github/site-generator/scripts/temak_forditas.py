"""A Témák oldal és a 14 témaoldal románul, szlovákul és angolul.

Kulcs: a magyar témakör slugja (TOPICS a build_site.py-ban). Érték: saját nyelvű slug, név, bevezető.
Új magyar témakörnél ide is kell sor, különben a build hibával megáll.
"""
UT = {"ro": ("/ro/teme/", "/ro/tema/"), "sk": ("/sk/temy/", "/sk/tema/"), "en": ("/en/topics/", "/en/topic/")}

FELIRAT = {
    "ro": {"cim": "Teme – ce cauți acum?", "bev": "Alege ce te preocupă cel mai mult acum: acolo găsești scrierile care ți se adresează.", "vissza": "← Toate temele", "rovid": "Teme",
           "leiras": "Scrierile lui Máté Domokos pe teme: cunoaștere de sine, ego și minte, responsabilitate, relații, credință, meditație, istorie și Sistemul de Realizare MD."},
    "sk": {"cim": "Témy – čo teraz hľadáš?", "bev": "Vyber si, čo ťa teraz najviac zamestnáva: nájdeš tam texty, ktoré sú určené práve tebe.", "vissza": "← Všetky témy", "rovid": "Témy",
           "leiras": "Texty Mátého Domokosa podľa tém: sebapoznanie, ego a myseľ, zodpovednosť, vzťahy, viera, meditácia, dejiny a Realizačný systém MD."},
    "en": {"cim": "Topics – what are you looking for now?", "bev": "Choose what is on your mind most right now: there you will find the writings meant for you.", "vissza": "← All topics", "rovid": "Topics",
           "leiras": "Máté Domokos’s writings by topic: self-knowledge, ego and mind, responsibility, relationships, faith, meditation, history and the MD Implementation System."},
}

TEMAK = {
    "felelosseg-es-napi-gyakorlat": {
        "ro": ("responsabilitate-si-practica-zilnica", "Responsabilitate și practică zilnică", "Dacă știi ce ar fi bine și totuși nu faci; dacă amâni sau cauți ce depinde cu adevărat de tine – aici e următorul tău pas."),
        "sk": ("zodpovednost-a-kazdodenna-prax", "Zodpovednosť a každodenná prax", "Ak vieš, čo by bolo dobré, a predsa to nerobíš; ak odkladáš alebo hľadáš, čo naozaj závisí od teba – tu je tvoj ďalší krok."),
        "en": ("responsibility-and-daily-practice", "Responsibility and daily practice", "If you know what would be good, yet do not do it; if you put things off, or are looking for what truly depends on you – here is your next step.")},
    "ego-es-elme": {
        "ro": ("ego-si-minte", "Ego, minte, voce interioară", "Dacă vocea din mintea ta nu tace, judecă, se îngrijorează și rumegă – aceste scrieri te ajută ca tu să conduci din nou."),
        "sk": ("ego-a-mysel", "Ego, myseľ, vnútorný hlas", "Ak hlas v tvojej hlave neutícha, súdi, obáva sa a prežúva – tieto texty ti pomôžu, aby si znovu viedol ty."),
        "en": ("ego-and-mind", "Ego, mind, inner voice", "If the voice in your head never falls silent, but judges, worries and broods – these writings help you take the lead again.")},
    "onismeret-es-jelenlet": {
        "ro": ("cunoastere-de-sine-si-prezenta", "Cunoaștere de sine și prezență", "Dacă te întrebi cine ești cu adevărat și cum poți găsi drumul spre casă, la tine însuți – începe aici."),
        "sk": ("sebapoznanie-a-pritomnost", "Sebapoznanie a prítomnosť", "Ak sa pýtaš, kto naozaj si a ako môžeš nájsť cestu domov, k sebe samému – začni tu."),
        "en": ("self-knowledge-and-presence", "Self-knowledge and presence", "If you are asking who you really are, and how you can find your way home to yourself – start here.")},
    "meltosag-es-ujrakezdes": {
        "ro": ("demnitate-si-un-nou-inceput", "Demnitate și un nou început", "Dacă porți o greșeală, simți rușine sau crezi că ți-ai pierdut demnitatea – aceste scrieri îți arată drumul înapoi."),
        "sk": ("dostojnost-a-novy-zaciatok", "Dôstojnosť a nový začiatok", "Ak nesieš chybu, cítiš hanbu alebo máš pocit, že si stratil dôstojnosť – tieto texty ukazujú cestu späť."),
        "en": ("dignity-and-starting-over", "Dignity and starting over", "If you carry a mistake, feel shame, or feel you have lost your dignity – these writings show the way back.")},
    "kapcsolatok-es-konfliktusok": {
        "ro": ("relatii-si-conflicte", "Relații și conflicte", "Mânie, ceartă, trădare, izbucniri, singurătate – dacă în relațiile tale cauți un sprijin, acestea sunt pentru tine."),
        "sk": ("vztahy-a-konflikty", "Vzťahy a konflikty", "Hnev, hádka, zrada, výbuch, samota – ak vo svojich vzťahoch hľadáš oporu, tieto texty sú pre teba."),
        "en": ("relationships-and-conflict", "Relationships and conflict", "Anger, arguments, being let down, outbursts, loneliness – if you are looking for something to hold on to in your relationships, these are for you.")},
    "hit-es-biblia": {
        "ro": ("credinta-si-biblie", "Credință și Biblie", "Dacă vrei să aduci mesajul Bibliei în viața ta de azi – despre demnitate, despre har, despre întoarcerea acasă."),
        "sk": ("viera-a-biblia", "Viera a Biblia", "Ak chceš posolstvo Biblie preniesť do svojho dnešného života – o dôstojnosti, o milosti, o návrate domov."),
        "en": ("faith-and-the-bible", "Faith and the Bible", "If you would like to bring the message of the Bible into your life today – about dignity, grace and coming home.")},
    "meditacio-es-joga": {
        "ro": ("meditatie-si-yoga", "Meditație, yoga, maeștri", "Kriya Yoga, Meditația Transcendentală, Babaji și Yogananda – dacă cauți un drum spre interior și o practică."),
        "sk": ("meditacia-a-joga", "Meditácia, joga, majstri", "Krijá joga, Transcendentálna meditácia, Bábádží a Jógánanda – ak hľadáš cestu dovnútra a cvičenie."),
        "en": ("meditation-and-yoga", "Meditation, yoga, masters", "Kriya Yoga, Transcendental Meditation, Babaji and Yogananda – if you are looking for an inward path and a practice.")},
    "tanitok-es-tisztanlatas": {
        "ro": ("invatatori-si-discernamant", "Învățători și discernământ", "Dacă ești sub influența unui învățător, a unui videoclip sau a unui mesaj de tipul „acum ori niciodată” și cauți un filtru înainte să te încredințezi."),
        "sk": ("ucitelia-a-jasny-pohlad", "Učitelia a jasný pohľad", "Ak si pod vplyvom učiteľa, videa alebo odkazu „teraz alebo nikdy“ a hľadáš filter, skôr než sa im zveríš."),
        "en": ("teachers-and-clear-sight", "Teachers and clear sight", "If you are under the influence of a teacher, a video or a “now or never” message, and are looking for a filter before you entrust yourself to it.")},
    "tarsadalom-penz-technologia": {
        "ro": ("societate-bani-tehnologie", "Societate, bani, tehnologie", "Confort, ecrane, inteligență artificială, nivel de trai, decizii comune – dacă vrei să vezi mai limpede cum funcționează lumea."),
        "sk": ("spolocnost-peniaze-technologie", "Spoločnosť, peniaze, technológie", "Pohodlie, obrazovky, umelá inteligencia, životná úroveň, spoločné rozhodnutia – ak chceš jasnejšie vidieť, ako funguje svet."),
        "en": ("society-money-technology", "Society, money, technology", "Comfort, screens, artificial intelligence, living standards, shared decisions – if you want to see more clearly how the world works.")},
    "magyarsag-es-tortenelem": {
        "ro": ("maghiari-si-istorie", "Maghiarii și istoria", "Imnul, secuii, Trianonul, popoarele Bazinului Carpatic – dacă rădăcinile tale sunt importante pentru tine și vrei să iubești trecutul nostru în adevăr."),
        "sk": ("madari-a-dejiny", "Maďari a dejiny", "Hymna, Sikuli, Trianon, národy Karpatskej kotliny – ak sú pre teba dôležité tvoje korene a chceš mať rád našu minulosť v pravde."),
        "en": ("hungarians-and-history", "Hungarians and history", "The anthem, the Székelys, Trianon, the peoples of the Carpathian Basin – if your roots matter to you, and you want to love our past truthfully.")},
    "egeszseg-es-termeszet": {
        "ro": ("sanatate-si-natura", "Sănătate și natură", "Celule, microbiom, bătrânețe, apă și pământ – dacă te preocupă sănătatea trupului tău și a lumii care ne-a fost încredințată."),
        "sk": ("zdravie-a-priroda", "Zdravie a príroda", "Bunky, mikrobióm, staroba, voda a zem – ak ťa zaujíma zdravie tvojho tela aj sveta, ktorý nám bol zverený."),
        "en": ("health-and-nature", "Health and nature", "Cells, the microbiome, old age, water and soil – if you care about the health of your body and of the world entrusted to us.")},
    "konyvek-es-filmek": {
        "ro": ("carti-si-filme", "Cărți și filme", "Dacă ești în căutarea unei cărți bune, a unei cărți audio sau a unui film care te pune pe gânduri, pentru drumul tău interior."),
        "sk": ("knihy-a-filmy", "Knihy a filmy", "Ak hľadáš dobrú knihu, audioknihu alebo film na zamyslenie pre svoju vnútornú cestu."),
        "en": ("books-and-films", "Books and films", "If you are looking for a good book, an audiobook or a thought-provoking film for the inner path.")},
    "md-megvalosito-rendszer": {
        "ro": ("sistemul-de-realizare-md", "Sistemul de Realizare MD", "Dacă te interesează Sistemul de Realizare MD – Programul de Renaștere și Restaurare: ce este, cum e alcătuit și de unde poți începe."),
        "sk": ("realizacny-system-md", "Realizačný systém MD", "Ak ťa zaujíma Realizačný systém MD – Program znovuzrodenia a obnovy: čo to je, ako je zostavený a kde môžeš začať."),
        "en": ("md-implementation-system", "The MD Implementation System", "If you are interested in the MD Implementation System – Rebirth and Restoration Programme: what it is, how it is built, and where you can begin.")},
    "domi-utja": {
        "ro": ("drumul-lui-domi", "Drumul lui Domi – scrieri personale", "Dacă vrei să știi cine îți scrie: mărturisirile personale și drumul vieții lui Máté Domokos."),
        "sk": ("domiho-cesta", "Domiho cesta – osobné texty", "Ak chceš vedieť, kto ti píše: osobné vyznania a životná cesta Mátého Domokosa."),
        "en": ("domis-path", "Domi’s path – personal writings", "If you would like to know who is writing to you: Máté Domokos’s personal confessions and the story of his life.")},
}


def darab(lang: str, n: int) -> str:
    if lang == "ro":
        return "o scriere" if n == 1 else f"{n} scrieri" if n < 20 or 0 < n % 100 < 20 else f"{n} de scrieri"
    if lang == "sk":
        return f"{n} text" if n == 1 else f"{n} texty" if n < 5 else f"{n} textov"
    return f"{n} post" if n == 1 else f"{n} posts"


def cimek() -> dict[str, dict[str, str]]:
    """Magyar cím -> nyelvenkénti cím, a kezdolap.OLDALAK formájában."""
    out = {"/temak/": {"hu": "/temak/", **{l: ut[0] for l, ut in UT.items()}}}
    for slug, nyelvek in TEMAK.items():
        out[f"/tema/{slug}/"] = {"hu": f"/tema/{slug}/", **{l: f"{UT[l][1]}{nyelvek[l][0]}/" for l in UT}}
    return out
