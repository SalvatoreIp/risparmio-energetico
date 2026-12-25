#!/usr/bin/env python3
"""LE 5 PIU' LETTE (25/12/2026 - 08/01/2027, ok di Salvatore): la squadra rinforza le pagine che la gente gia' legge.
Mette insieme le visite vere (contatore nostro, robot esclusi) e le ricerche di Bing per ogni pagina. Scrive seo-squadra/piu_lette.json. Nessuna AI.
Uso: seo_piu_lette.py"""
import datetime as D, json, os, re, sys, urllib.parse, urllib.request
B = "/home/salvatore/risparmio-energetico"; FILE = B + "/seo-squadra/piu_lette.json"
INIZIO = D.date(2026, 12, 25)
PAGINE = {
 "/riscaldamento/costo-riscaldamento-casa-2026/": "content/riscaldamento/", "/fotovoltaico/tesla-powerwall-3/": "content/fotovoltaico/2026-09-16-tesla-powerwall-3.md",
 "/incentivi/bonus-infissi-2026/": "content/incentivi/2026-09-27-bonus-infissi-2026.md",
 "/riscaldamento/pompa-di-calore-prezzi-2026-costi-incentivi-e-risparmio-reale/": "content/riscaldamento/2026-04-13-pompa-di-calore-prezzi.md",
 "/riscaldamento/temperatura-acqua-termosifoni-caldaia/": "content/riscaldamento/2026-11-13-temperatura-acqua-termosifoni-caldaia.md"}
sys.path.insert(0, "/home/salvatore/contaclic"); sys.argv = ["contaclic"]
import contaclic as cc
KEY = next(l.split("=", 1)[1].strip().strip("\"'") for l in open(B + "/.env") if l.startswith("BING_WEBMASTER_API_KEY="))

def bing(pagina):
    tot = {}
    for sito in ("https://www.guida-energia.com/", "https://guida-energia.com/"):
        q = urllib.parse.urlencode({"apikey": KEY, "siteUrl": sito, "page": sito.rstrip("/") + pagina})
        try: r = json.load(urllib.request.urlopen("https://ssl.bing.com/webmaster/api.svc/json/GetPageQueryStats?" + q, timeout=30)).get("d") or []
        except Exception as e: print("bing non letto:", type(e).__name__, getattr(e, "code", "")); continue   # mai stampare l'indirizzo: contiene la chiave
        if tot: break   # i due indirizzi (con e senza www) danno gli stessi dati: si legge il primo che risponde
        for x in r:
            t = tot.setdefault(x["Query"], [0, 0, 0]); t[0] += x["Impressions"]; t[1] += x["Clicks"]; t[2] += max(0, x["AvgImpressionPosition"]) * x["Impressions"]
    return [{"ricerca": k, "impressioni": i, "clic": c, "posizione": round(p / i, 1) if i else None} for k, (i, c, p) in sorted(tot.items(), key=lambda z: (-z[1][1], -z[1][0]))[:25]]

vis = {}
for l in open("/home/salvatore/contaclic/visite.jsonl"):
    try: x = json.loads(l)
    except ValueError: continue
    if x.get("s") == "energia" and x.get("p") in PAGINE and not cc.BOT.search(x.get("ua", "")) and not cc.FINTI.search(x.get("ua", "")):
        vis.setdefault(x["p"], []).append((x["t"][:10], x.get("da") or "?"))
oggi = D.date.today(); prima = [(INIZIO - D.timedelta(days=k)).isoformat() for k in range(1, 15)]
vecchio = json.load(open(FILE)) if os.path.exists(FILE) else {"pagine": {}}
out = {"aggiornato": f"{D.datetime.now():%Y-%m-%d %H:%M}", "regola": "dal 25/12/2026 all'08/01/2027 la squadra lavora su queste 5 pagine, niente pagine nuove", "pagine": {}}
for p, f in PAGINE.items():
    v = vis.get(p, []); giorni = (oggi - INIZIO).days
    dopo = [d for d, _ in v if INIZIO.isoformat() <= d < oggi.isoformat()]
    fonti = {}
    for _, da in v: fonti[da] = fonti.get(da, 0) + 1
    out["pagine"][p] = {"visite_14g_prima": sum(d in prima for d, _ in v), "visite_dal_25_12": len(dopo), "giorni_contati": giorni,
                        "fonti": dict(sorted(fonti.items(), key=lambda z: -z[1])[:6]), "bing": bing(p), "stato": vecchio["pagine"].get(p, {}).get("stato", "da rinforzare")}
json.dump(out, open(FILE, "w"), ensure_ascii=False, indent=1)
for p, d in out["pagine"].items():
    print(f"{p}  prima {d['visite_14g_prima']} in 14 g · dopo {d['visite_dal_25_12']} in {d['giorni_contati']} g · {d['stato']}")
    for q in d["bing"][:6]: print("     ", q)
