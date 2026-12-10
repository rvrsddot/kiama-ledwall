#!/usr/bin/env python3
"""Legge gli immobili in vendita da kiamaimmobiliare.com e scrive data/immobili.json."""
import html, json, re, sys, time, urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

SITO = "https://www.kiamaimmobiliare.com"
ELENCO = SITO + "/immobili-in-vendita/"
MAX_FOTO = 6
OUT = Path(__file__).parent / "data" / "immobili.json"

web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
web.addheaders = [("User-Agent", "Mozilla/5.0 (ledwall KIAMA)"), ("Referer", ELENCO)]


def scarica(url):
    for tentativo in range(3):
        try:
            with web.open(url, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except OSError:
            if tentativo == 2:
                raise
            time.sleep(5)


def testo(pattern, pagina):
    m = re.search(pattern, pagina, re.S)
    if not m:
        return ""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))).split())


def elenco_link():
    scarica(ELENCO)  # il cookie di sessione dice al sito che vogliamo le vendite
    link, totale = [], 0
    for p in range(0, 60):
        pagina = scarica(f"{SITO}/immobili/business7/?p={p}")
        m = re.search(r"(\d+) trovati", pagina)
        totale = int(m.group(1)) if m else totale
        nuovi = [u for u in dict.fromkeys(re.findall(SITO + r"/i-\d+-vendita-[a-z0-9-]+/", pagina)) if u not in link]
        if not nuovi:
            break
        link += nuovi
    return link, totale


# in ordine di importanza: sul ledwall ne entrano solo le prime
CARATTERISTICHE = [
    "Mq edificabili", "Possibili realizzazioni", "Locali", "Piano", "Stato conservazione", "Stato attuale",
    "Posizione", "Anno di costruzione", "Riscaldamento", "Giardino", "Terrazzo", "Terrazza", "Balconi",
    "Posto auto", "Box", "Ascensore", "Cucina", "Arredato", "Esposizione", "Infissi",
]


def caratteristiche(pagina):
    voci = {}
    for pezzo in re.findall(r'<div\s+class="col-12 col-md-6 col-lg-4"><span>(.*?)</span>\s*</div>', pagina, re.S):
        nome, due_punti, valore = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", pezzo)).split()).partition(":")
        if due_punti and valore.strip():
            voci[nome.strip()] = valore.strip()
    return voci


def scheda(url):
    p = scarica(url)
    info = p[p.find('class="row m-0 main"'):]
    info = info[:info.find('class="social-scheda"')]
    numero = lambda etichetta: testo(r"<h4>([^<]*)</h4>\s*<small>\s*" + etichetta + r"\s*</small>", info)
    foto = re.findall(r'<source srcset="(https://cdn3\.gestim\.biz/[^"]+)"', p)
    if not foto:
        foto = re.findall(r'property="og:image" content="([^"]+)"', p)
    voci = caratteristiche(p)
    return {
        "url": url,
        "codice": testo(r"<h6>\s*(Cod\.[^<]*)</h6>", info),
        "titolo": testo(r'class="title">\s*<h2>(.*?)</h2>', info),
        "zona": testo(r'class="address">\s*<p>(.*?)</p>', info).strip(" -"),
        "stato": testo(r'class="statoImm">(.*?)</div>', info),
        "prezzo": testo(r'class="price">\s*<h3>(.*?)</h3>', info),
        "mq": numero("mq"),
        "camere": numero("Camere"),
        "bagni": numero("Bagni"),
        "foto": list(dict.fromkeys(foto))[:MAX_FOTO],
        "caratteristiche": [[n, voci[n]] for n in CARATTERISTICHE if n in voci],
    }


def main():
    link, totale = elenco_link()
    immobili = []
    for url in link:
        dati = scheda(url)
        if dati["titolo"] and dati["foto"] and "vendut" not in dati["stato"].lower():
            immobili.append(dati)
        time.sleep(0.5)
    # Se il sito cambia o risponde male, meglio tenere i dati di ieri che svuotare il ledwall.
    if not immobili or len(link) < totale * 0.95:
        sys.exit(f"Lettura incompleta ({len(immobili)} schede, {len(link)}/{totale} link): non aggiorno.")
    OUT.write_text(json.dumps(immobili, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(immobili)} immobili salvati (sul sito: {totale})")


main()
