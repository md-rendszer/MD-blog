"""Beküldi a matedomokos.hu oldaltérképét a Google Search Console-ba, és kiírja az állapotát.

A sitemap.xml-t az oldal építése készíti; itt csak szólunk a Google-nek, hogy olvassa újra.
A beküldés jelzés: a feltérképezés idejéről és gyakoriságáról a Google dönt.
Szükséges titok: GSC_SA_JSON (az omnibusz-gsc szolgáltatásfiók kulcsa).
"""
import json
import os

from google.oauth2 import service_account
from googleapiclient.discovery import build

SITE = "https://matedomokos.hu/"
SITEMAP = "https://matedomokos.hu/sitemap.xml"

cred = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GSC_SA_JSON"]),
    scopes=["https://www.googleapis.com/auth/webmasters"],
)
sc = build("searchconsole", "v1", credentials=cred, cache_discovery=False)
sc.sitemaps().submit(siteUrl=SITE, feedpath=SITEMAP).execute()
a = sc.sitemaps().get(siteUrl=SITE, feedpath=SITEMAP).execute()
print("BEKULDVE:", a.get("lastSubmitted"), "| letoltve:", a.get("lastDownloaded"),
      "| hibak:", a.get("errors"), "| figyelmeztetesek:", a.get("warnings"), "| tartalom:", a.get("contents"))
