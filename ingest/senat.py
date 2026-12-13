"""Hlasování pirátských senátorů z webu Senátu PČR (senat.cz).

Senát nemá otevřená data hlasování v podobě datových souborů (na rozdíl od PSP).
Aplikace `xqw/xervlet/pssenat/...` (záznamy o hlasování, detail hlasování) je za
ochranou F5 s JavaScriptovou výzvou; z `requests` ani z headless Chromia ji nelze
načíst (ověřeno 2026-10-06). Volně dostupné jsou:

  /senatori/index.php?...&par_2=2        seznam senátorů k danému dni (obvod, strana)
  /senatori/index.php?...&par_3=<pid>    profil senátora („Zvolen za … v roce …“, mandát, kluby)
  /senatori/hlasovani_rss.php?pid=<pid>  oficiální RSS „Jak jsem hlasoval/a“: CELÁ historie
                                         hlasování senátora (všechna funkční období)

Skript:
  1. projde seznamy senátorů ve funkčních obdobích FIRST_TERM..aktuální a najde pirátské
     senátory: politická příslušnost „Piráti“, nebo na profilu „Zvolen za Piráti“ či za
     koalici vedenou Piráty („PirSZKDU“) a bez jiné stranické příslušnosti (koaliční
     kandidáty jiných stran jen s --vcetne-koalicnich);
  2. stáhne jejich RSS a sloučí hlasy podle (období, schůze, číslo hlasování).

Výstup:
  data/senat/senatori.jsonl            pirátští senátoři: pid, jméno, mandáty (období, obvod, od-do,
                                       zvolen za, rok volby, příslušnost, kluby), url
  data/senat/hlasovani-<rok>.jsonl     jedno hlasování na řádek; <rok> = rok začátku funkčního
                                       období Senátu (2018 = 12. FO, 2020 = 13. FO, …)
  data/senat/README.md                 popis polí

Schéma řádku hlasování je kompatibilní s data/psp/hlasovani-*.jsonl (stejná pole
id_hlasovani, datum, cas, nazev, pro, proti, zdrzel, nehlasoval, vysledek, url,
pirati, pirati_souhrn) a navíc: komora="senat", id="senat:<FO>/<schuze>/<cislo>",
obdobi_cislo, schuze, cislo, tisk, druh. `id_hlasovani` je syntetické celé číslo
1_000_000_000 + FO*10_000_000 + schůze*10_000 + číslo (nekoliduje s ID PSP).
Celkové počty pro/proti/zdržel RSS neobsahuje -> null (detail hlasování je za WAF).

Použití: python3 senat.py [--od-obdobi 9] [--jen-rss]
"""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

import common
from common import DATA, polite_get, today, write_jsonl, write_markdown

BASE = "https://www.senat.cz"
OUT = DATA / "senat"
FIRST_TERM = 9  # 9. funkční období = 2012-2014 (první pirátský kandidát s mandátem: 2012)
PRAGUE = ZoneInfo("Europe/Prague")

# hlas v RSS -> hodnota ve stejném slovníku jako data/psp
VOTE = {
    "pro": "ano", "proti": "ne", "zdržel se": "zdrzel", "zdržela se": "zdrzel",
    "nehlasoval": "nehlasoval", "nehlasovala": "nehlasoval",
    "nepřítomen": "nepritomen", "nepřítomna": "nepritomen",
    "omluven": "omluven", "omluvena": "omluven",
}
RESULT = {"Návrh byl přijat": "prijato", "Návrh byl zamítnut": "zamitnuto",
          "Zmatečné hlasování": "zmatecne"}


def term_start_year(o: int) -> int:
    """Funkční období Senátu: 1. FO = 1996-1998, každé další po dvou letech."""
    return 1996 + 2 * (o - 1)


def term_probe_day(o: int) -> date:
    """Den uprostřed funkčního období (pro parametr ke_dni)."""
    return date(term_start_year(o) + 1, 6, 1)


def ke_dni(d: date) -> str:
    return f"{d.day}.{d.month}.{d.year}"


def fetch_html(url: str, max_age: int | None) -> BeautifulSoup:
    raw = polite_get(url, max_age=max_age)
    if b"Request Rejected" in raw[:400] or b"TSPD" in raw[:3000]:
        raise RuntimeError(f"senat.cz odmítl požadavek (WAF): {url}")
    return BeautifulSoup(raw.decode("utf-8", "replace"), "lxml")


def current_term() -> int:
    soup = fetch_html(f"{BASE}/senatori/index.php", max_age=86400)
    terms = [int(m.group(1)) for a in soup.find_all("a", href=True)
             for m in [re.search(r"[?&]O=(\d+)", a["href"])] if m]
    if not terms:
        raise RuntimeError("Nepodařilo se zjistit aktuální funkční období Senátu z /senatori/")
    return Counter(terms).most_common(1)[0][0]


def senator_list(o: int, cur: int) -> list[dict]:
    """Seznam senátorů ve funkčním období o (obvod, jméno, příslušnost, pid)."""
    d = date.today() if o == cur else term_probe_day(o)
    url = f"{BASE}/senatori/index.php?ke_dni={ke_dni(d)}&O={o}&lng=cz&par_2=2"
    soup = fetch_html(url, max_age=7 * 86400 if o == cur else None)
    rows = []
    for tr in soup.find_all("tr"):
        a = next((a for a in tr.find_all("a", href=True) if "par_3=" in a["href"]), None)
        tds = tr.find_all("td")
        if not a or len(tds) < 3:
            continue
        pid = re.search(r"par_3=(\d+)", a["href"]).group(1)
        cells = [td.get_text(" ", strip=True).replace("\xa0", " ") for td in tds]
        rows.append({"pid": pid, "obvod": cells[0], "jmeno": a.get_text(" ", strip=True).replace("\xa0", " "),
                     "prislusnost": cells[-2] if len(cells) >= 4 else cells[-1]})
    if not rows:
        raise RuntimeError(f"Prázdný seznam senátorů pro O={o}: {url}")
    return rows


def senator_detail(pid: str, o: int, cur: int) -> dict:
    d = date.today() if o == cur else term_probe_day(o)
    url = f"{BASE}/senatori/index.php?lng=cz&ke_dni={ke_dni(d)}&O={o}&par_3={pid}"
    soup = fetch_html(url, max_age=7 * 86400 if o == cur else None)
    text = soup.get_text(" ", strip=True).replace("\xa0", " ")
    det: dict = {"url": url}
    m = re.search(r"Zvolen[a]? za (.+?) v roce (\d{4})", text)
    if m:
        det["zvolen_za"], det["rok_volby"] = m.group(1).strip(), int(m.group(2))
    m = re.search(r"Mandát (\d{1,2}\.\d{1,2}\.\d{4})\s*-\s*(\d{1,2}\.\d{1,2}\.\d{4})?", text)
    if m:
        det["mandat_od"] = datetime.strptime(m.group(1), "%d.%m.%Y").strftime("%Y-%m-%d")
        det["mandat_do"] = (datetime.strptime(m.group(2), "%d.%m.%Y").strftime("%Y-%m-%d")
                            if m.group(2) else None)
    m = re.search(r"Obvod č\. (\d+)", text)
    if m:
        det["obvod_cislo"] = int(m.group(1))
    det["kluby"] = sorted({a.get_text(" ", strip=True) for a in soup.find_all("a", href=True)
                           if "organy/index.php" in a["href"] and "klub" in a.get_text().lower()})
    # první <h1> je hlavička webu („Senát Parlamentu České republiky“); jméno s tituly je
    # v <title> („Mgr. Jan Novák, MPA: Senát PČR“)
    title = soup.title.get_text(" ", strip=True) if soup.title else ""
    det["cele_jmeno"] = title.split(":")[0].strip() or None
    return det


NESTRANIK = {"bezpp", "nestran.", "nestraník", ""}
INCLUDE_COALITION = False  # --vcetne-koalicnich


def nominated_by_pirates(zvolen_za: str | None) -> bool:
    """„Piráti“, „STAN+Piráti+TOP“, „PirSZKDU“ (koalice v roce 2012) …"""
    return bool(zvolen_za and re.search(r"pir", zvolen_za, re.I))


def is_pirate_mandate(prislusnost: str, zvolen_za: str | None) -> bool:
    """Pirátský mandát: člen Pirátů, nebo nominován Piráty (i v koalici) a bez jiné
    stranické příslušnosti. Koaliční nominanti z jiných stran (např. STAN) jen s
    --vcetne-koalicnich."""
    if "pirát" in prislusnost.lower():
        return True
    if not nominated_by_pirates(zvolen_za):
        return False
    if INCLUDE_COALITION:
        return True
    # Piráti musí být hlavní (první uvedená) navrhující strana: „Piráti“, „PirSZKDU“;
    # ne „KDU+Pir+DPD+LES“ ani „Zel+ODS+Pir+TOP“ (podpora koalice, senátor jiného klubu)
    lead = re.split(r"[+,]", zvolen_za.strip())[0].strip().lower()
    return lead.startswith("pir") and prislusnost.strip().lower() in NESTRANIK


def is_pirate(row: dict, det: dict | None) -> bool:
    """Kandidát pro podrobnou kontrolu (široké kritérium)."""
    if "pirát" in row["prislusnost"].lower():
        return True
    return bool(det and nominated_by_pirates(det.get("zvolen_za")))


def find_senators(first: int) -> list[dict]:
    cur = current_term()
    print(f"aktuální funkční období Senátu: {cur}", file=sys.stderr)
    lists = {o: senator_list(o, cur) for o in range(first, cur + 1)}
    # profil stačí stáhnout jednou na senátora (v posledním období, kde se vyskytuje);
    # pro nalezené Piráty pak ve všech jejich obdobích kvůli mandátům a klubům
    last_term: dict[str, int] = {}
    for o, rows in lists.items():
        for r in rows:
            last_term[r["pid"]] = o
    pirates: set[str] = set()
    for o, rows in lists.items():
        for r in rows:
            if "pirát" in r["prislusnost"].lower():
                pirates.add(r["pid"])
    for pid, o in sorted(last_term.items()):
        if pid in pirates:
            continue
        row = next(r for r in lists[o] if r["pid"] == pid)
        if is_pirate(row, senator_detail(pid, o, cur)):
            pirates.add(pid)
    # zvolen za Piráty se pozná jen z profilu v období, kdy byl zvolen; zkontrolovat i
    # starší období senátorů, kteří mají víc mandátů
    for o, rows in lists.items():
        for r in rows:
            if r["pid"] not in pirates and last_term[r["pid"]] != o:
                if is_pirate(r, senator_detail(r["pid"], o, cur)):
                    pirates.add(r["pid"])

    out = []
    for pid in sorted(pirates, key=int):
        mandaty = []
        jmeno = None
        for o, rows in lists.items():
            row = next((r for r in rows if r["pid"] == pid), None)
            if not row:
                continue
            det = senator_detail(pid, o, cur)
            jmeno = row["jmeno"]
            if not is_pirate_mandate(row["prislusnost"], det.get("zvolen_za")):
                continue
            mandaty.append({
                "obdobi_cislo": o, "obdobi_od_roku": term_start_year(o),
                "obvod": row["obvod"], "obvod_cislo": det.get("obvod_cislo"),
                "prislusnost": row["prislusnost"], "zvolen_za": det.get("zvolen_za"),
                "rok_volby": det.get("rok_volby"), "mandat_od": det.get("mandat_od"),
                "mandat_do": det.get("mandat_do"), "kluby": det.get("kluby", []),
                "url": det["url"],
                "koalicni_nominace": bool(det.get("zvolen_za")) and det.get("zvolen_za") != "Piráti",
            })
        if not mandaty:
            print(f"  vynechán (koalice s Piráty, kterou Piráti nevedli): {row_any(lists, pid)}",
                  file=sys.stderr)
            continue
        out.append({
            "pid": pid, "jmeno": jmeno, "cele_jmeno": det.get("cele_jmeno"),
            "pirat_podle": sorted({"prislusnost" if "pirát" in m["prislusnost"].lower() else "zvolen_za"
                                   for m in mandaty}),
            "mandaty": mandaty,
            "url": f"{BASE}/senatori/index.php?lng=cz&par_3={pid}",
            "rss_hlasovani": f"{BASE}/senatori/hlasovani_rss.php?pid={pid}",
        })
    return out


def row_any(lists: dict, pid: str) -> str:
    for rows in lists.values():
        for r in rows:
            if r["pid"] == pid:
                return f"{r['jmeno']} ({r['prislusnost']})"
    return pid


TITLE_RE = re.compile(r"^(\d+) - (\d+) - (\d+) - (.*)$", re.S)
TISK_RE = re.compile(r"^(\d+(?:/\d+)?) - (.*)$", re.S)


def parse_rss(raw: bytes) -> list[dict]:
    root = ET.fromstring(raw)
    # Dobře utvořená chybová stránka (XHTML) by se jinak přečetla jako RSS bez položek a hlasování
    # senátora by z výstupu tiše zmizela. Cokoli jiného než RSS kanál je chyba vstupu.
    if root.tag != "rss" and root.find("channel") is None:
        raise ET.ParseError(f"odpověď není RSS (kořenový prvek <{root.tag}>)")
    out = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        desc = (it.findtext("description") or "").strip()
        m = TITLE_RE.match(title)
        if not m:
            print(f"  neznámý formát titulku: {title[:80]}", file=sys.stderr)
            continue
        o, schuze, cislo, rest = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4).strip()
        tisk = None
        mt = TISK_RE.match(rest)
        if mt:
            tisk, rest = mt.group(1), mt.group(2).strip()
        left, _, vysl = desc.partition(";")
        vysl = vysl.replace("Senát odhlasoval:", "").strip()
        parts = [p.strip() for p in left.split(" - ")]
        hlas = parts[-1] if parts else ""
        druh = " - ".join(parts[1:-1]) if len(parts) > 2 else None
        try:
            ts = parsedate_to_datetime(it.findtext("pubDate")).astimezone(PRAGUE)
        except (TypeError, ValueError):
            ts = None
        out.append({"o": o, "schuze": schuze, "cislo": cislo, "tisk": tisk, "nazev": rest,
                    "druh": druh, "hlas": VOTE.get(hlas, hlas), "vysledek": RESULT.get(vysl, vysl),
                    "ts": ts, "link": (it.findtext("link") or "").strip()})
    return out


def merge_senators(path, nalezeni: list[dict]) -> list[dict]:
    """Uložený seznam + nově nalezení (podle pid); mandáty se slučují podle období.

    Používá se s ``--aktualni``: starší období se znovu neprochází, takže senátoři,
    kteří v aktuálním období nejsou, zůstanou z uloženého seznamu."""
    import json
    stavajici = ([json.loads(l) for l in path.open(encoding="utf-8") if l.strip()]
                 if path.exists() else [])
    by_pid = {s["pid"]: s for s in stavajici}
    for s in nalezeni:
        old = by_pid.get(s["pid"])
        if old is None:
            by_pid[s["pid"]] = s
            continue
        mandaty = {m["obdobi_cislo"]: m for m in old.get("mandaty", [])}
        mandaty.update({m["obdobi_cislo"]: m for m in s.get("mandaty", [])})
        by_pid[s["pid"]] = {**old, **s, "mandaty": [mandaty[k] for k in sorted(mandaty)]}
    return list(by_pid.values())  # pořadí uloženého seznamu, noví na konci (stabilní diff)


HLAS_POPIS = {"ano": "pro", "ne": "proti", "zdrzel": "zdržel/a se", "nehlasoval": "nehlasoval/a",
              "nepritomen": "nepřítomen/a", "omluven": "omluven/a"}
MESICE = ("leden", "únor", "březen", "duben", "květen", "červen", "červenec", "srpen", "září",
          "říjen", "listopad", "prosinec")


def _slug(text: str) -> str:
    import unicodedata
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def zapis_dokumenty(senatori: list[dict], votes) -> None:
    """Prohledávatelné dokumenty ze stažených dat (bez dalších požadavků na senat.cz):

    - ``senatori/<jmeno>.md``: profil pirátského senátora (mandáty, obvod, kluby, souhrn hlasů
      po obdobích, docházka, posledních 30 hlasování),
    - ``prehledy/<RRRR-MM>.md``: měsíční přehled hlasování pirátských senátorů (bod, tisk,
      druh hlasování, výsledek, jak hlasovali).

    Dokumenty jsou typu `hlasovani` s autoritou `oficialni-data-senat`; jde o hlasování
    jednotlivých senátorů, ne o stanovisko strany."""
    votes = sorted(votes, key=lambda v: (v.get("datum") or "", v.get("cas") or "", v["id"]))
    keep_s, keep_m = set(), set()
    for s in senatori:
        jmeno = s["jmeno"]
        moje = [v for v in votes if jmeno in v["pirati"]]
        po_fo: dict[int, Counter] = defaultdict(Counter)
        for v in moje:
            po_fo[v["obdobi_cislo"]][v["pirati"][jmeno]] += 1
        mandaty = "\n".join(
            f"| {m['obdobi_cislo']}. ({term_start_year(m['obdobi_cislo'])}–{term_start_year(m['obdobi_cislo']) + 2}) "
            f"| {m['obvod']} | {m.get('zvolen_za') or '?'} ({m.get('rok_volby') or '?'}) | {m.get('prislusnost') or '?'} "
            f"| {', '.join(m.get('kluby') or []) or '–'} | {m.get('mandat_od') or '?'} – {m.get('mandat_do') or '?'} |"
            for m in s["mandaty"])
        souhrn = []
        for o in sorted(po_fo):
            c = po_fo[o]
            celkem = sum(c.values())
            pritomen = celkem - c.get("nepritomen", 0) - c.get("omluven", 0)
            souhrn.append(f"| {o}. | {celkem} | {c.get('ano', 0)} | {c.get('ne', 0)} | {c.get('zdrzel', 0)} "
                          f"| {c.get('nehlasoval', 0)} | {c.get('nepritomen', 0) + c.get('omluven', 0)} "
                          f"| {100 * pritomen / celkem:.0f} % |" if celkem else "")
        posledni = [v for v in reversed(moje) if (v.get("druh") or "") != "schválení pořadu"][:30]
        posl = "\n".join(
            f"- {v.get('datum')}: {v['nazev']}" + (f", senátní tisk {v['tisk']}" if v.get("tisk") else "")
            + f" – {HLAS_POPIS.get(v['pirati'][jmeno], v['pirati'][jmeno])}; výsledek {v.get('vysledek') or '?'}"
            + f" ({v.get('url')})" for v in posledni)
        obvody = sorted({m["obvod"] for m in s["mandaty"]})
        body = (
            f"# {s.get('cele_jmeno') or jmeno}: senátor/ka za Piráty\n\n"
            f"{jmeno} byl/a pirátským senátorem/senátorkou (obvod {', '.join(obvody)}). "
            f"Vazba na Piráty: {', '.join(s.get('pirat_podle') or []) or '?'}. "
            f"Profil na senat.cz: {s['url']}; oficiální RSS hlasování: {s['rss_hlasovani']}.\n\n"
            "## Mandáty po funkčních obdobích Senátu\n\n"
            "| období | obvod | zvolen/a za | příslušnost | klub | mandát |\n|---|---|---|---|---|---|\n"
            f"{mandaty}\n\n"
            "## Hlasování po obdobích\n\n"
            "| období | hlasování | pro | proti | zdržel/a se | nehlasoval/a | nepřítomen/omluven | účast |\n"
            "|---|---|---|---|---|---|---|---|\n" + "\n".join(x for x in souhrn if x) + "\n\n"
            "## Posledních 30 hlasování (bez schvalování pořadu)\n\n" + (posl or "(žádná)") + "\n\n"
            "Úplný seznam hlasování dá tool `get_voting_record(komora=\"senat\", poslanec=\""
            f"{jmeno}\")`. Hlasování senátora je jeho rozhodnutí, ne stanovisko strany. Celkové počty "
            "hlasů v Senátu RSS neobsahuje.\n")
        name = _slug(jmeno)
        keep_s.add(f"{name}.md")
        write_markdown(OUT / "senatori" / f"{name}.md", {
            "zdroj": s["url"], "nazev": f"{jmeno}: pirátský senátor/ka, mandáty a hlasování v Senátu",
            "typ": "hlasovani", "viditelnost": "verejne", "stazeno": today(),
            "datum": (moje[-1].get("datum") if moje else None) or today(),
            "autorita": "oficialni-data-senat", "osoba": jmeno}, body)

    po_mesicich: dict[str, list] = defaultdict(list)
    for v in votes:
        if v.get("datum"):
            po_mesicich[v["datum"][:7]].append(v)
    for mesic, vs in po_mesicich.items():
        rok, m = int(mesic[:4]), int(mesic[5:7])
        jmena = sorted({j for v in vs for j in v["pirati"]})
        po_schuzich: dict[tuple, list] = defaultdict(list)
        for v in vs:
            po_schuzich[(v["obdobi_cislo"], v["schuze"])].append(v)
        casti = []
        for (o, schuze), sv in sorted(po_schuzich.items()):
            casti.append(f"## {schuze}. schůze Senátu ({o}. funkční období), {sv[0].get('datum')}"
                         + (f" – {sv[-1].get('datum')}" if sv[-1].get("datum") != sv[0].get("datum") else ""))
            for v in sv:
                hlasy = ", ".join(f"{j}: {HLAS_POPIS.get(h, h)}" for j, h in sorted(v["pirati"].items()))
                casti.append(f"- č. {v['cislo']} ({v.get('datum')}): {v['nazev']}"
                             + (f", senátní tisk {v['tisk']}" if v.get("tisk") else "")
                             + f"; výsledek {v.get('vysledek') or '?'}; {hlasy}")
            casti.append("")
        nazev = f"Hlasování pirátských senátorů: {MESICE[m - 1]} {rok}"
        body = (f"# {nazev}\n\n"
                f"Hlasování v Senátu PČR za {MESICE[m - 1]} {rok}: {len(vs)} hlasování, pirátští "
                f"senátoři {', '.join(jmena)}. Zdroj: oficiální RSS „Jak jsem hlasoval/a“ na senat.cz; "
                "celkové počty hlasů RSS neobsahuje. Hlasování senátora je jeho rozhodnutí, "
                "ne stanovisko strany.\n\n" + "\n".join(casti))
        keep_m.add(f"{mesic}.md")
        write_markdown(OUT / "prehledy" / f"{mesic}.md", {
            "zdroj": f"{BASE}/senatori/", "nazev": nazev, "typ": "hlasovani", "viditelnost": "verejne",
            "stazeno": today(), "datum": max(v["datum"] for v in vs),
            "autorita": "oficialni-data-senat"}, body)
    for slozka, keep in (("senatori", keep_s), ("prehledy", keep_m)):
        for f in (OUT / slozka).glob("*.md"):
            if f.name not in keep:
                f.unlink()
    print(f"dokumenty: {len(keep_s)} profilů senátorů, {len(keep_m)} měsíčních přehledů", file=sys.stderr)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--od-obdobi", type=int, default=FIRST_TERM, help="první funkční období Senátu")
    ap.add_argument("--jen-rss", action="store_true",
                    help="nehledat senátory znovu, vzít je z data/senat/senatori.jsonl")
    ap.add_argument("--aktualni", action="store_true",
                    help="hledat senátory jen v aktuálním funkčním období a sloučit s uloženým "
                         "seznamem (rychlá měsíční kontrola nových mandátů)")
    ap.add_argument("--vcetne-koalicnich", action="store_true",
                    help="zahrnout i senátory jiných stran zvolené za koalici s Piráty")
    args = ap.parse_args()
    global INCLUDE_COALITION
    INCLUDE_COALITION = args.vcetne_koalicnich
    common.MIN_INTERVAL = max(common.MIN_INTERVAL, 1.0)  # senat.cz šetrně: 1 požadavek/s
    OUT.mkdir(parents=True, exist_ok=True)

    if args.jen_rss and (OUT / "senatori.jsonl").exists():
        import json
        senatori = [json.loads(l) for l in (OUT / "senatori.jsonl").open(encoding="utf-8")]
    else:
        try:
            od = current_term() if args.aktualni else args.od_obdobi
            senatori = find_senators(od)
            if args.aktualni:
                senatori = merge_senators(OUT / "senatori.jsonl", senatori)
        except RuntimeError as e:
            sys.exit(f"CHYBA: {e}\nSenát může blokovat automatické požadavky (WAF F5). "
                     "Zkuste to později nebo spusťte s --jen-rss (použije uložený seznam senátorů).")
        write_jsonl(OUT / "senatori.jsonl", senatori)
    print(f"pirátští senátoři: {len(senatori)}: " + ", ".join(s["jmeno"] for s in senatori), file=sys.stderr)

    votes: dict[tuple, dict] = {}
    for s in senatori:
        raw = polite_get(s["rss_hlasovani"], max_age=6 * 3600)
        terms = {m["obdobi_cislo"] for m in s["mandaty"]}
        try:
            parsed = parse_rss(raw)
        except ET.ParseError:
            # Senát místo RSS občas vrátí HTML (WAF, výpadek) a ta odpověď zůstane v cache.
            # Jeden pokus mimo cache; když ani ten není XML, skončit bez zápisu (výstup se skládá
            # ze všech senátorů, vynecháním jednoho by z dat zmizela jeho hlasování).
            try:
                parsed = parse_rss(polite_get(s["rss_hlasovani"], use_cache=False))
            except ET.ParseError as e:
                sys.exit(f"CHYBA: RSS hlasování ({s['jmeno']}) není platné XML ani napodruhé: {e}. "
                         "Uložená data ponechávám beze změny.")
        items = [it for it in parsed if it["o"] in terms]  # jen období s pirátským mandátem
        print(f"  {s['jmeno']}: {len(items)} záznamů v RSS (období {sorted(terms)})", file=sys.stderr)
        for it in items:
            key = (it["o"], it["schuze"], it["cislo"])
            v = votes.get(key)
            if v is None:
                ts = it["ts"]
                v = votes[key] = {
                    "id_hlasovani": 1_000_000_000 + it["o"] * 10_000_000 + it["schuze"] * 10_000 + it["cislo"],
                    "id": f"senat:{it['o']}/{it['schuze']}/{it['cislo']}",
                    "komora": "senat", "obdobi_cislo": it["o"], "schuze": it["schuze"], "cislo": it["cislo"],
                    "datum": ts.strftime("%Y-%m-%d") if ts else None,
                    "cas": ts.strftime("%H:%M") if ts else None,
                    "nazev": it["nazev"] + (f" ({it['druh']})" if it["druh"] else ""),
                    "nazev_kratky": it["nazev"], "druh": it["druh"], "tisk": it["tisk"],
                    "pro": None, "proti": None, "zdrzel": None, "nehlasoval": None,
                    "vysledek": it["vysledek"], "url": it["link"],
                    "pirati": {}, "pirati_souhrn": {},
                }
            v["pirati"][s["jmeno"]] = it["hlas"]

    by_term: dict[int, list] = defaultdict(list)
    for v in votes.values():
        v["pirati_souhrn"] = dict(Counter(v["pirati"].values()))
        by_term[v["obdobi_cislo"]].append(v)
    readme_rows = []
    for o in sorted(by_term):
        rows = sorted(by_term[o], key=lambda r: (r["schuze"], r["cislo"]))
        rok = term_start_year(o)
        n = write_jsonl(OUT / f"hlasovani-{rok}.jsonl", rows)
        readme_rows.append(f"| {o}. ({rok}–{rok + 2}) | {n} | hlasovani-{rok}.jsonl |")
        print(f"hlasovani {o}. FO ({rok}): {n}", file=sys.stderr)

    zapis_dokumenty(senatori, votes.values())

    sen_rows = "\n".join(
        f"| {s['jmeno']} | " + "; ".join(
            f"{m['obdobi_cislo']}. FO: {m['obvod']}, zvolen/a za {m['zvolen_za'] or '?'}"
            f" ({m['rok_volby'] or '?'}), příslušnost {m['prislusnost']}, klub {', '.join(m['kluby']) or '-'}" for m in s["mandaty"]) + " |"
        for s in senatori)
    body = (
        "# Hlasování pirátských senátorů (Senát PČR)\n\n"
        f"Staženo {today()} z oficiálních RSS „Jak jsem hlasoval/a“ na senat.cz "
        "(`/senatori/hlasovani_rss.php?pid=<id>`). Senát nevydává otevřená data hlasování jako "
        "datové soubory a detail hlasování (`xqw/xervlet/pssenat/hlasy`) je za ochranou proti botům, "
        "proto chybí celkové počty hlasů (`pro`, `proti`, `zdrzel`, `nehlasoval` = null).\n\n"
        "Pirátský senátor = politická příslušnost „Piráti“, nebo zvolen/a za Piráty či za koalici "
        "vedenou Piráty (první navrhující strana, např. „PirSZKDU“ v roce 2012) a bez jiné stranické "
        "příslušnosti (`koalicni_nominace` u mandátu). Kandidáti, které Piráti jen podpořili v koalici "
        "vedené jinou stranou (např. STAN+Piráti+TOP, KDU+Pir+…, Zel+ODS+Pir+TOP), se nezahrnují "
        "(přepínač `--vcetne-koalicnich`). Hlasy jen z funkčních období pirátského mandátu. Hlasy jsou jen za mandáty v Senátu; klub "
        "„SEN 21 a Piráti“ zahrnuje i nepirátské senátory, ty se nesledují.\n\n"
        "| senátor/ka | mandáty |\n|---|---|\n" + sen_rows + "\n\n"
        "| funkční období | počet hlasování | soubor |\n|---|---|---|\n" + "\n".join(readme_rows) +
        "\n\n## senatori.jsonl\n\n`pid` (id senátora na senat.cz), `jmeno`, `cele_jmeno` (s tituly), "
        "`pirat_podle` (prislusnost / zvolen_za), `mandaty` (období, obvod, příslušnost, zvolen za, rok "
        "volby, mandát od–do, kluby, url profilu, `koalicni_nominace`), `url`, `rss_hlasovani`.\n\n"
        "## hlasovani-<rok>.jsonl\n\n"
        "`<rok>` = rok začátku funkčního období Senátu. Stejná pole jako `data/psp/hlasovani-*.jsonl`: "
        "`id_hlasovani` (syntetické: 1 000 000 000 + FO·10⁷ + schůze·10⁴ + číslo), `datum`, `cas` "
        "(Europe/Prague), `nazev` (název bodu + druh hlasování), `pro`/`proti`/`zdrzel`/`nehlasoval` "
        "(null), `vysledek` (prijato / zamitnuto / zmatecne), `url` (záznam hlasování senátora "
        "v daném období na senat.cz), `pirati` (jméno -> ano/ne/zdrzel/nehlasoval/nepritomen/omluven), "
        "`pirati_souhrn`. Navíc `komora` = senat, `id` = `senat:<FO>/<schůze>/<číslo>`, "
        "`obdobi_cislo`, `schuze`, `cislo`, `tisk` (číslo senátního tisku), `druh` (např. "
        "„schválit“, „procedurální návrh“), `nazev_kratky`.\n"
    )
    write_markdown(OUT / "README.md", {
        "zdroj": f"{BASE}/senatori/", "nazev": "Hlasování pirátských senátorů (Senát PČR)",
        "stazeno": today(), "viditelnost": "verejne", "autorita": "oficialni-data-senat",
        "typ": "hlasovani"}, body)


if __name__ == "__main__":
    main()
