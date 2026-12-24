"""Jelzés a keresőknek mindkét weboldalról (naponta háromszor).

Google: szól a Search Console-nak, hogy olvassa újra az oldaltérképet.
Többi kereső (Bing, Yandex, Seznam, Naver, Yep, Amazon): az IndexNow közös címén át a
nemrég módosult címeket küldi. Változatlan címet nem küld: az IndexNow ezt kifejezetten kéri.
A jelzés nem parancs: a feltérképezésről és a felvételről mindig a kereső dönt.
Szükséges titok: GSC_SA_JSON (az omnibusz-gsc szolgáltatásfiók kulcsa).
"""
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

INDEXNOW_KULCS = "7479abd24c6d08bf2621168e177ec4a8"  # nyilvános azonosító, nem titok
OLDALAK = [
    ("https://matedomokos.hu/", "https://matedomokos.hu/sitemap.xml"),
    ("https://mdmegvalositorendszer.hu/", "https://mdmegvalositorendszer.hu/wp-sitemap.xml"),
]
# Két futás között legfeljebb 10 óra telik el; a ráhagyás a késve induló futásokat fedi le.
IDOABLAK = dt.timedelta(hours=12)
# Egyszeri, kézi indításnál minden cím elküldhető (pl. ha új oldalak kerültek a térképre).
if os.environ.get("MIND", "") == "igen":
    IDOABLAK = dt.timedelta(days=36500)
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def letolt(url: str) -> bytes:
    keres = urllib.request.Request(url, headers={"User-Agent": "MD-kereso-jelzes/1.0 (+https://matedomokos.hu/)"})
    with urllib.request.urlopen(keres, timeout=40) as valasz:
        return valasz.read()


def friss_cimek(oldalterkep: str) -> tuple[list[str], int]:
    gyoker = ET.fromstring(letolt(oldalterkep))
    if gyoker.tag.endswith("sitemapindex"):
        friss, ossz = [], 0
        for loc in gyoker.findall("s:sitemap/s:loc", NS):
            try:
                f, o = friss_cimek(loc.text.strip())
            except (urllib.error.URLError, ET.ParseError) as hiba:
                print(f"  Figyelem: hibás oldaltérkép-rész: {loc.text.strip()} ({hiba})")
                continue
            friss, ossz = friss + f, ossz + o
        return friss, ossz
    hatar, friss, cimek = dt.datetime.now(dt.timezone.utc) - IDOABLAK, [], gyoker.findall("s:url", NS)
    for cim in cimek:
        mikor = cim.findtext("s:lastmod", "", NS).strip()
        if "T" in mikor and dt.datetime.fromisoformat(mikor.replace("Z", "+00:00")) >= hatar:
            friss.append(cim.findtext("s:loc", "", NS).strip())
    return friss, len(cimek)


def kulcs_el(url: str, tartalom: str) -> bool:
    try:
        return tartalom in letolt(url).decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError):
        return False


cred = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GSC_SA_JSON"]),
    scopes=["https://www.googleapis.com/auth/webmasters", "https://www.googleapis.com/auth/siteverification"],
)
sc = build("searchconsole", "v1", credentials=cred, cache_discovery=False)
sv = build("siteVerification", "v1", credentials=cred, cache_discovery=False)


def google(oldal: str, oldalterkep: str) -> bool:
    try:
        sc.sitemaps().submit(siteUrl=oldal, feedpath=oldalterkep).execute()
    except HttpError as hiba:
        if hiba.resp.status not in (403, 404):
            raise
        # Még nincs igazolva: ha az ellenőrző fájl már kint van, most igazoljuk.
        cel = {"type": "SITE", "identifier": oldal}
        fajl = sv.webResource().getToken(body={"site": cel, "verificationMethod": "FILE"}).execute()["token"]
        if not kulcs_el(oldal + fajl, "google-site-verification"):
            print("  Google: VÁR, hiányzó ellenőrző fájl:", fajl)
            return False
        sv.webResource().insert(verificationMethod="FILE", body={"site": cel}).execute()
        sc.sites().add(siteUrl=oldal).execute()
        sc.sitemaps().submit(siteUrl=oldal, feedpath=oldalterkep).execute()
    a = sc.sitemaps().get(siteUrl=oldal, feedpath=oldalterkep).execute()
    print("  Google: JELEZVE", a.get("lastSubmitted"), "| utolsó letöltés:", a.get("lastDownloaded"), "| hibák:", a.get("errors"))
    return True


def tobbi_kereso(oldal: str, oldalterkep: str) -> bool:
    if not kulcs_el(f"{oldal}{INDEXNOW_KULCS}.txt", INDEXNOW_KULCS):
        print("  Többi kereső: VÁR, hiányzó kulcsfájl:", f"{INDEXNOW_KULCS}.txt")
        return False
    friss, ossz = friss_cimek(oldalterkep)
    if not friss:
        print(f"  Többi kereső: nincs friss változás ({ossz} cím)")
        return True
    torzs = {"host": oldal.split("/")[2], "key": INDEXNOW_KULCS, "urlList": friss[:10000]}
    keres = urllib.request.Request(
        "https://api.indexnow.org/indexnow", data=json.dumps(torzs).encode(),
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    with urllib.request.urlopen(keres, timeout=40) as valasz:
        print(f"  Többi kereső: JELEZVE {len(friss)} friss cím a {ossz}-ból/-ből | válasz: {valasz.status}")
    return True


hibas = False
csak = os.environ.get("CSAK", "").strip()  # kézi próbánál egyetlen oldalra szűkíthető
for oldal, oldalterkep in OLDALAK:
    if csak and csak not in oldal:
        continue
    print(oldal)
    for lepes in (google, tobbi_kereso):
        try:
            lepes(oldal, oldalterkep)
        except Exception as hiba:  # az egyik oldal vagy kereső hibája ne állítsa meg a többit
            hibas = True
            print(f"  HIBA ({lepes.__name__}): {type(hiba).__name__}: {str(hiba)[:300]}")
sys.exit(hibas)
