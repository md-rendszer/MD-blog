"""A Filmek oldal románul, szlovákul és angolul.

A filmek kulcsa a FILMS slugja (build_site.py). Érték: cím, bevezető, „hol nézhető” cím.
Új magyar filmnél ide is kell sor, különben a build hibával megáll. A kísérő írás a fordítására
mutat, ha már elkészült, különben a magyar eredetire, (HU) jelöléssel.
"""
UK = "https://www.justwatch.com/uk/movie/"
RO = "https://www.justwatch.com/ro/film/"
SK = "https://www.justwatch.com/sk/film/"

FELIRAT = {
    "ro": {"cim": "Filme", "bev": "Aceste filme nu fac parte din {program}, ci îl însoțesc: prin scene vii, de zi cu zi, arată cum lucrează cinstea și lipsa de respect, ce dăruiesc și cât costă. Fiecare film are o scriere care scoate din el ceea ce poți duce în propria ta viață.",
           "program": "Sistemul de Realizare MD – Programul de Renaștere și Restaurare", "sorozat": "Seriale", "film": "Filme", "hol": "Unde îl poți vedea legal? →", "holuk": "Unde îl poți vedea legal? (pagină în engleză) →", "iras": "Scrierea despre film:",
           "teljes": "Întregul serial pe YouTube (dublat în maghiară) →", "reszek": "Scrierile despre episoade ({n}, în maghiară) →", "jegyzet": "Scrierile despre filme sunt deocamdată în limba maghiară, marcate cu (HU). Traducerea lor urmează. Îți mulțumim pentru răbdare!",
           "leiras": "Filme despre cinste, demnitate și întoarcerea acasă: seriale și filme care însoțesc Sistemul de Realizare MD, fiecare cu o scriere."},
    "sk": {"cim": "Filmy", "bev": "Tieto filmy nie sú súčasťou {program}, ale jeho sprievodcami: na živých, každodenných výjavoch ukazujú, ako pôsobí slušnosť a neúcta, čo dávajú a čo stoja. Ku každému filmu patrí text, ktorý z neho vyzdvihuje to, čo si môžeš preniesť do vlastného života.",
           "program": "Realizačného systému MD – Programu znovuzrodenia a obnovy", "sorozat": "Seriály", "film": "Filmy", "hol": "Kde si ho môžeš legálne pozrieť? →", "holuk": "Kde si ho môžeš legálne pozrieť? (stránka v angličtine) →", "iras": "Text o filme:",
           "teljes": "Celý seriál na YouTube (s maďarským dabingom) →", "reszek": "Texty o jednotlivých častiach ({n}, v maďarčine) →", "jegyzet": "Texty o filmoch sú zatiaľ v maďarčine, označené (HU). Ich preklad bude nasledovať. Ďakujeme ti za trpezlivosť!",
           "leiras": "Filmy o slušnosti, dôstojnosti a návrate domov: seriály a filmy, ktoré sprevádzajú Realizačný systém MD, každý s vlastným textom."},
    "en": {"cim": "Films", "bev": "These films are not part of the {program}; they accompany it. Through living, everyday scenes they show how decency and disrespect work, what they give and what they cost. Every film comes with a post that draws out what you can carry over into your own life.",
           "program": "MD Implementation System – Rebirth and Restoration Programme", "sorozat": "Series", "film": "Single films", "hol": "Where can you watch it legally? →", "holuk": "Where can you watch it legally? →", "iras": "The post about the film:",
           "teljes": "The whole series on YouTube (dubbed in Hungarian) →", "reszek": "Posts on the episodes ({n}, in Hungarian) →", "jegyzet": "The posts about films are in Hungarian for now, marked (HU). Their translation will follow. Thank you for your patience!",
           "leiras": "Films about decency, dignity and finding the way home: series and single films that accompany the MD Implementation System, each with its own post."},
}

FILMEK = {
    "egy-csodalatos-asszony": {
        "ro": ("Kadın (în maghiară: Egy csodálatos asszony)", "Serial dramatic turcesc, dublat în maghiară. Povestea unei mame cu doi copii, care nici în sărăcie și pierdere nu își negociază cinstea – și în jurul căreia apar toate formele mărunte ale cinstei și ale lipsei de respect.", ""),
        "sk": ("Kadın (po maďarsky: Egy csodálatos asszony)", "Turecký dramatický seriál s maďarským dabingom. Príbeh matky dvoch detí, ktorá ani uprostred chudoby a straty nezjednáva o svojej slušnosti – a v ktorej okolí sa objavujú všetky drobné podoby slušnosti aj neúcty.", ""),
        "en": ("Kadın (Woman; in Hungarian: Egy csodálatos asszony)", "A Turkish drama series, dubbed in Hungarian. The story of a mother of two who does not bargain with her decency even in poverty and loss – and around whom every small form of decency and disrespect appears.", "")},
    "egy-rejtett-elet": {
        "ro": ("O viață ascunsă (A Hidden Life, 2019)", "Filmul lui Terrence Malick, după o întâmplare adevărată: un țăran austriac care nu vrea să-i jure credință lui Hitler. Filmul cinstei elementare – despre faptul că există lucruri care nu se negociază.", RO + "o-viata-ascunsa"),
        "sk": ("A Hidden Life (2019)", "Film Terrencea Malicka podľa skutočného príbehu: rakúsky roľník, ktorý odmietne prisahať vernosť Hitlerovi. Film o základnej slušnosti – o tom, že sú veci, o ktorých sa nevyjednáva.", SK + "a-hidden-life"),
        "en": ("A Hidden Life (2019)", "Terrence Malick’s film, based on a true story: an Austrian farmer who refuses to swear loyalty to Hitler. A film about basic decency – about the things that are not up for negotiation.", UK + "a-hidden-life")},
    "idetlen-idokig": {
        "ro": ("Ziua cârtiței (Groundhog Day, 1993)", "Un om de televiziune egoist trăiește mereu aceeași zi – până când se schimbă. Filmul renașterii și al exercițiului zilnic.", RO + "ziua-cartitei"),
        "sk": ("Na Hromnice o deň viac (Groundhog Day, 1993)", "Sebecký televízny moderátor prežíva znova a znova ten istý deň – kým sa nezmení. Film o znovuzrodení a každodennom cvičení.", UK + "groundhog-day"),
        "en": ("Groundhog Day (1993)", "A selfish TV man lives the same day over and over again – until he changes. A film about rebirth and daily practice.", UK + "groundhog-day")},
    "a-remeny-rabjai": {
        "ro": ("Închisoarea îngerilor (The Shawshank Redemption, 1994)", "Un om condamnat pe nedrept își păstrează și în închisoare demnitatea și speranța. Filmul libertății interioare.", RO + "inchisoarea-ingerilor"),
        "sk": ("Vykúpenie z väznice Shawshank (The Shawshank Redemption, 1994)", "Nevinne odsúdený človek si aj vo väzení zachová dôstojnosť a nádej. Film o vnútornej slobode.", SK + "vykupenie-z-vaznice-shawshank"),
        "en": ("The Shawshank Redemption (1994)", "A man convicted though innocent keeps his dignity and his hope even in prison. A film about inner freedom.", UK + "the-shawshank-redemption")},
    "tokeletes-nap": {
        "ro": ("A Perfect Day (2006)", "Un scriitor pe care succesul îl desparte de familie și un străin care îl trezește la ceea ce contează cel mai mult. Filmul întâietății lucrurilor celor mai importante.", UK + "a-perfect-day"),
        "sk": ("A Perfect Day (2006)", "Spisovateľ, ktorého úspech odtrhne od rodiny, a neznámy, ktorý mu otvorí oči pre to najdôležitejšie. Film o prednosti najdôležitejších vecí.", UK + "a-perfect-day"),
        "en": ("A Perfect Day (2006)", "A writer whom success tears away from his family, and a stranger who awakens him to what matters most. A film about putting the most important things first.", UK + "a-perfect-day")},
    "forrest-gump": {
        "ro": ("Forrest Gump (1994)", "Un om simplu, care își ține cuvântul și nu lasă zgomotul lumii să-l ia cu el. Filmul simplității purtării care ține.", RO + "forrest-gump"),
        "sk": ("Forrest Gump (1994)", "Jednoduchý človek, ktorý drží slovo a nedovolí, aby ho strhol hluk sveta. Film o jednoduchosti udržiavajúceho správania.", SK + "forrest-gump"),
        "en": ("Forrest Gump (1994)", "A simple man who keeps his word and does not let the noise of the world sweep him away. A film about the simplicity of sustaining behaviour.", UK + "forrest-gump")},
    "tokeletes-napok": {
        "ro": ("Zile perfecte (Perfect Days, 2023)", "Filmul japonez-german al lui Wim Wenders despre zilele liniștite și rânduite ale unui îngrijitor de toalete din Tokyo. Filmul RÂNDUIELII ZILNICE, al prezenței și al recunoștinței: arată că și viața care pare cea mai modestă poate fi deplină.", RO + "perfect-days"),
        "sk": ("Perfect Days (2023)", "Japonsko-nemecký film Wima Wendersa o tichých, usporiadaných dňoch upratovača toaliet v Tokiu. Film o DENNOM PORIADKU, prítomnosti a vďačnosti: aj život, ktorý vyzerá najskromnejšie, môže byť plný.", SK + "perfect-days"),
        "en": ("Perfect Days (2023)", "Wim Wenders’s Japanese-German film about the quiet, well-ordered days of a toilet cleaner in Tokyo. A film about the DAILY ORDER, presence and gratitude: even the life that looks humblest can be full.", UK + "perfect-days")},
}
