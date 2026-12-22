"""Egyszeri beállítás: a napi export szolgáltatásfiókja igazolja a matedomokos.hu-t a Google felé.

Azért kell, mert a Search Console felülete jelenleg nem fogad el új szolgáltatásfiókot
(„az e-mail-cím nem található”, ismert Google-hiba).
  token   – kiírja az ellenőrző fájl nevét (ezt a pages.yml teszi az oldal gyökerébe)
  igazol  – igazolja a tulajdont, és felveszi a fiók Search Console-listájára
"""
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build

SITE = "https://matedomokos.hu/"
SCOPES = [
    "https://www.googleapis.com/auth/siteverification",
    "https://www.googleapis.com/auth/webmasters",
]

cred = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GSC_SA_JSON"]), scopes=SCOPES
)
sv = build("siteVerification", "v1", credentials=cred, cache_discovery=False)
resource = {"type": "SITE", "identifier": SITE}

if sys.argv[1] == "token":
    r = sv.webResource().getToken(body={"site": resource, "verificationMethod": "FILE"}).execute()
    print("ELLENORZO_FAJL:", r["token"])
else:
    sv.webResource().insert(verificationMethod="FILE", body={"site": resource}).execute()
    sc = build("searchconsole", "v1", credentials=cred, cache_discovery=False)
    sc.sites().add(siteUrl=SITE).execute()
    for s in sc.sites().list().execute().get("siteEntry", []):
        print("TULAJDON:", s["siteUrl"], s["permissionLevel"])
