
gsc_export.py

100%
"""Napi Search Console-export az Omnibusz Naptárhoz (matedomokos.hu, mdmegvalositorendszer.hu).

GitHub Actionsben fut naponta egyszer. Szolgáltatásfiókkal olvassa a Search Console-t:
- teljesítmény (utolsó 28 nap: összesen, naponként, top lekérdezések, top oldalak),
- indexelési állapot címenként (URL-ellenőrző API) az oldaltérkép minden címére.
Az eredményt tulajdononként egy-egy JSON-fájlba írja a Google Drive CLAUDE_MDMR/ORGANIKUS
mappájában (a fájlok már léteznek, a szolgáltatásfiók csak felülírja őket).

Szükséges titok (GitHub → Settings → Secrets and variables → Actions):
  GSC_SA_JSON  – a szolgáltatásfiók JSON-kulcsának teljes tartalma
Csak olvas a Search Console-ból; a Drive-on csak a lent megadott két fájlt írja felül.
"""
import datetime as dt
import io
import json
import os
import time
import urllib.request
import xml.etree.ElementTree as ET

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

TULAJDONOK = [
    {
        "nev": "matedomokos.hu",
        "site_url": "sc-domain:matedomokos.hu",
        "sitemap": "https://matedomokos.hu/sitemap.xml",
        "drive_file_id": "1y7M6kB4pPNKvjSEhuT9oh3XvuhE2cUMz",
    },
    {
        "nev": "mdmegvalositorendszer.hu",
        "site_url": "https://mdmegvalositorendszer.hu/",
        "sitemap": "https://mdmegvalositorendszer.hu/wp-sitemap.xml",
        "drive_file_id": "1KOfIz7k-_VaXO9Rx2g-Tf9hE54uXi-MI",
    },
]
MAX_ELLENORZES = 1800  # a Google napi kerete tulajdononként 2000 URL-ellenőrzés
SCOPES = [
    "https://www.googleapis.com/auth/webmasters.readonly",
    "https://www.googleapis.com/auth/drive",
]
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def oldalterkep_cimek(url, melyseg=0):
    with urllib.request.urlopen(url, timeout=60) as r:
        root = ET.fromstring(r.read())
    cimek = []
    if root.tag.endswith("sitemapindex") and melyseg < 3:
        for loc in root.findall("sm:sitemap/sm:loc", NS):
            cimek += oldalterkep_cimek(loc.text.strip(), melyseg + 1)
    else:
        cimek = [loc.text.strip() for loc in root.findall("sm:url/sm:loc", NS)]
    return list(dict.fromkeys(cimek))


def teljesitmeny(sc, site_url):
    vege = dt.date.today() - dt.timedelta(days=2)
    eleje = vege - dt.timedelta(days=27)
    alap = {"startDate": eleje.isoformat(), "endDate": vege.isoformat(), "dataState": "all"}

    def q(dims, limit):
        body = dict(alap, dimensions=dims, rowLimit=limit)
        return sc.searchanalytics().query(siteUrl=site_url, body=body).execute().get("rows", [])

    ossz = q([], 1)
    return {
        "idoszak": [eleje.isoformat(), vege.isoformat()],
        "osszesen": ossz[0] if ossz else {"clicks": 0, "impressions": 0},
        "naponta": q(["date"], 40),
        "lekerdezesek": q(["query"], 100),
        "oldalak": q(["page"], 500),
    }


def indexeles(sc, site_url, cimek):
    eredm = []
    for i, url in enumerate(cimek[:MAX_ELLENORZES]):
        try:
            r = sc.urlInspection().index().inspect(
                body={"inspectionUrl": url, "siteUrl": site_url, "languageCode": "hu"}
            ).execute()
            ir = r.get("inspectionResult", {}).get("indexStatusResult", {})
            eredm.append({
                "url": url,
                "verdict": ir.get("verdict"),
                "allapot": ir.get("coverageState"),
                "utolso_feltérképezés": ir.get("lastCrawlTime"),
                "robots": ir.get("robotsTxtState"),
                "indexelheto": ir.get("indexingState"),
                "google_canonical": ir.get("googleCanonical"),
            })
        except Exception as e:  # egy hibás cím ne állítsa le a futást
            eredm.append({"url": url, "hiba": str(e)[:200]})
        time.sleep(0.15)  # percenként legfeljebb kb. 400 kérés (keret: 600)
    return eredm


def main():
    info = json.loads(os.environ["GSC_SA_JSON"])
    cred = service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
    sc = build("searchconsole", "v1", credentials=cred, cache_discovery=False)
    drive = build("drive", "v3", credentials=cred, cache_discovery=False)
    for t in TULAJDONOK:
        adat = {"tulajdon": t["nev"], "futas": dt.datetime.utcnow().isoformat() + "Z"}
        try:
            cimek = oldalterkep_cimek(t["sitemap"])
            adat["oldalterkep_cimek_szama"] = len(cimek)
            adat["teljesitmeny"] = teljesitmeny(sc, t["site_url"])
            adat["indexeles"] = indexeles(sc, t["site_url"], cimek)
            adat["indexelt_db"] = sum(1 for x in adat["indexeles"] if x.get("verdict") == "PASS")
            adat["allapot"] = "rendben"
        except Exception as e:
            adat["allapot"] = "hiba"
            adat["hiba"] = str(e)[:500]
        media = MediaIoBaseUpload(
            io.BytesIO(json.dumps(adat, ensure_ascii=False, indent=1).encode("utf-8")),
            mimetype="application/json",
        )
        drive.files().update(fileId=t["drive_file_id"], media_body=media, supportsAllDrives=True).execute()
        print(t["nev"], adat["allapot"], adat.get("indexelt_db"), "/", adat.get("oldalterkep_cimek_szama"))


if __name__ == "__main__":
    main()
gsc_export.py megjelenítése.
