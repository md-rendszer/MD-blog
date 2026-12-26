// A találati oldal keresője. Az olvasó böngészőjében fut, a beírt szót nem küldi sehová.
(() => {
  const doboz = document.querySelector(".talalatok");
  if (!doboz) return;
  const szoveg = JSON.parse(doboz.dataset.szoveg);
  const mezo = doboz.querySelector("input");
  const allapot = doboz.querySelector(".allapot");
  const lista = doboz.querySelector("ol");
  const tobb = doboz.querySelector(".tobb");
  const LEPES = 20;
  const TOLTELEK = new Set(({
    hu: "a az egy es is ha de hogy hogyan mi mit miert ki kit nem van vagy meg el en te o ez azt ezt mert csak",
    ro: "un o si sau ca sa se de la in cu pe nu ce cum cine este e eu tu din mai care",
    sk: "a aj ak ale ako co sa si je na v vo s so z zo do pre po ten ta to kto preco som ja ty nie",
    en: "a an the and or if of to in on is are do does how what why who i you it not my me be with for",
  })[doboz.dataset.nyelv].split(" "));

  const betu = (c) => {
    const s = c.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
    return s.length === c.length ? s : c;
  };
  // Betűnként alakít, hogy a hossz megmaradjon, és a kiemelés a helyére kerüljön.
  const sima = (s) => Array.from(s.normalize("NFC"), betu).join("");
  // A ragozott alak töve: „hazugságról” -> „hazugsag”.
  const to = (w) => w.slice(0, w.length - (w.length >= 9 ? 3 : w.length >= 7 ? 2 : w.length === 6 ? 1 : 0));

  let adatok;
  const betolt = () => (adatok ??= fetch(doboz.dataset.index)
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then((t) => t.map((x) => ({ ...x, ft: " " + sima(x.t).replace(/[^\p{L}\p{N}]+/gu, " "), fl: " " + sima(x.l).replace(/[^\p{L}\p{N}]+/gu, " "), k: " " + x.k, s: " " + x.s })))
    .catch((h) => { adatok = undefined; throw h; }));

  const pont = (x, w) => {
    const egy = (v) => {
      const eleje = " " + v;
      let p = 0;
      if (x.ft.includes(eleje)) p += 30; else if (v.length > 4 && x.ft.includes(v)) p += 15;
      if (x.k.includes(eleje)) p += 12;
      if (x.fl.includes(eleje)) p += 8;
      if (x.s.includes(eleje)) p += 3; else if (v.length > 4 && x.s.includes(v)) p += 1;
      return p;
    };
    return egy(w) + (to(w) !== w ? egy(to(w)) * 0.5 : 0);
  };

  const keres = (tetelek, q) => {
    const mind = sima(q).match(/[\p{L}\p{N}]+/gu) || [];
    const erdemi = mind.filter((w) => w.length > 1 && !TOLTELEK.has(w));
    const szavak = [...new Set(erdemi.length ? erdemi : mind)];
    const egyben = " " + mind.join(" ");
    const sorok = tetelek.map((x, i) => {
      const p = szavak.map((w) => pont(x, w));
      const db = p.filter(Boolean).length;
      return { x, i, db, p: p.reduce((a, b) => a + b, 0) + ((mind.length > 1 && x.ft.includes(egyben)) || x.ft.trimEnd() === egyben ? 100 : 0) };
    }).filter((s) => s.db);
    const teljes = sorok.filter((s) => s.db === szavak.length);
    const jo = teljes.length ? teljes : sorok;
    jo.sort((a, b) => b.db - a.db || b.p - a.p || a.i - b.i);
    return { szavak, reszben: !teljes.length && jo.length > 0, talalat: jo.map((s) => s.x) };
  };

  const kiemel = (elem, eredeti, szavak) => {
    const s = eredeti.normalize("NFC");
    const f = sima(s);
    const re = new RegExp(`(?<![\\p{L}\\p{N}])(?:${szavak.map(to).join("|")})[\\p{L}\\p{N}]*`, "gu");
    let hol = 0;
    for (const m of f.matchAll(re)) {
      const jel = document.createElement("mark");
      jel.textContent = s.slice(m.index, m.index + m[0].length);
      elem.append(s.slice(hol, m.index), jel);
      hol = m.index + m[0].length;
    }
    elem.append(s.slice(hol));
  };

  let eredmeny, latszik = 0, sorszam = 0;
  const mutat = () => {
    for (const x of eredmeny.talalat.slice(latszik, latszik + LEPES)) {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = x.u;
      kiemel(a, x.t, eredmeny.szavak);
      const h = document.createElement("h2");
      h.append(a);
      const p = document.createElement("p");
      kiemel(p, x.l, eredmeny.szavak);
      li.append(h, p);
      if (x.d) { const t = document.createElement("time"); t.textContent = x.d; li.append(t); }
      lista.append(li);
    }
    latszik += LEPES;
    tobb.hidden = latszik >= eredmeny.talalat.length;
  };

  const valtok = [...document.querySelectorAll(".header-langs a, .langs a")].map((a) => [a, a.getAttribute("href")]);
  const indul = async () => {
    const q = mezo.value.trim();
    const en = ++sorszam;
    history.replaceState(null, "", location.pathname + (q ? "?q=" + encodeURIComponent(q) : ""));
    for (const [a, cim] of valtok) a.href = cim + (q ? "?q=" + encodeURIComponent(q) : "");
    const urit = () => { lista.replaceChildren(); tobb.hidden = true; latszik = 0; };
    if (!/[\p{L}\p{N}]/u.test(q)) { urit(); allapot.textContent = szoveg.ures; return; }
    if (!adatok) allapot.textContent = szoveg.tolt;
    try {
      const tetelek = await betolt();
      if (en !== sorszam) return;
      eredmeny = keres(tetelek, q);
      urit();
      const n = eredmeny.talalat.length;
      const minta = !n ? szoveg.nincs : eredmeny.reszben ? szoveg.reszben : n === 1 ? szoveg.egy : szoveg.db;
      allapot.textContent = minta.replace("{n}", () => n).replace("{q}", () => q);
      if (n) mutat();
    } catch {
      if (en === sorszam) { urit(); allapot.textContent = szoveg.hiba; }
    }
  };

  let varakozo;
  mezo.addEventListener("input", () => { clearTimeout(varakozo); varakozo = setTimeout(indul, 200); });
  doboz.querySelector("form").addEventListener("submit", (ev) => { ev.preventDefault(); clearTimeout(varakozo); indul(); });
  tobb.addEventListener("click", mutat);
  mezo.value = new URLSearchParams(location.search).get("q") || "";
  if (mezo.value) indul(); else mezo.focus();
})();
