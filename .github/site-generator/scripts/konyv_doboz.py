"""„A könyvekből ehhez” doboz a magyar írások végén.

Az adat a konyv_doboz.json: a fejezetek címe, könyve, linkje és záró mondata (szó szerint a könyvből),
valamint írásonként (slug) egy-három fejezet. Amelyik írás nincs benne, ott nem jelenik meg doboz.
"""
import html
import json
from pathlib import Path

ADAT = json.loads(Path(__file__).with_name("konyv_doboz.json").read_text(encoding="utf-8"))


def doboz(slug: str) -> str:
    kulcsok = ADAT["irasok"].get(slug)
    if not kulcsok:
        return ""
    e = html.escape
    elso, *tobbi = (ADAT["fejezetek"][k] for k in kulcsok)
    lista = "".join(
        f'<li><a href="{e(f["link"])}">{e(f["cim"])}</a> <span>{e(f["konyv"])}</span></li>' for f in tobbi
    )
    tovabb = f'<p class="book-box-more">Ha tovább gyakorolnád:</p><ul>{lista}</ul>' if lista else ""
    return f"""<aside class="book-box" aria-label="A könyvekből ehhez">
  <p class="book-box-label">A könyvekből ehhez</p>
  <p class="book-box-title"><a href="{e(elso["link"])}">{e(elso["cim"])}</a></p>
  <p class="book-box-book">{e(elso["konyv"])}</p>
  <blockquote>{e(elso["mondat"])}</blockquote>
  {tovabb}
  <p class="book-box-note">Ingyen, regisztráció nélkül olvasható.</p>
</aside>"""
