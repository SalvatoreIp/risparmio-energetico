#!/usr/bin/env python3
"""Raccoglie lo stato della squadra SEO per la SEO room (~/centro-comando/seo/stato.json)."""
import datetime as d, glob, json, os, re
B = "/home/salvatore/risparmio-energetico"
S = B + "/seo-squadra"
def jl(p):
    out = []
    if os.path.exists(p):
        for r in open(p):
            try: out.append(json.loads(r))
            except ValueError: pass
    return out
AG = {
 "sorvegliante": ("Sorvegliante", "sonnet 5", "legge Search Console, giudica le pagine, controlla le modifiche dopo 4 giorni"),
 "cacciatore": ("Cacciatore", "sonnet 5", "cerca ricerche con domanda e risposte deboli (buchi)"),
 "orecchio": ("Orecchio", "programma + sonnet", "legge i forum e raccoglie le domande vere della gente; non scrive a nessuno"),
 "ambasciatore": ("Ambasciatore", "opus, due passaggi", "cerca siti che potrebbero linkarci e prepara bozze; non invia niente"),
 "scrittore": ("Scrittore", "opus 5.5", "scrive la pagina per il buco scelto"),
 "revisore": ("Revisore", "opus 5.5", "controlla fatti, tono e link: può bloccare"),
 "difensore": ("Difensore", "opus 5.5", "riscrive le pagine che perdono posizione"),
}
ev = []
for r in jl(S + "/attivita.jsonl"):
    ev.append(r)
mod = jl(S + "/modifiche.jsonl")
for m in mod:   # azioni già fatte, ricavate dal registro delle modifiche
    nuova = m.get("prima") == "nuova"
    ev.append({"t": m["data"] + " " + m.get("ora", "00:00"), "agente": "scrittore" if nuova else "difensore", "stato": "fatto",
               "cosa": ("Pagina nuova: " if nuova else "Ritocco: ") + os.path.basename(m["pagina"]).replace(".md", "")[11:],
               "dettaglio": (m.get("cosa") or "") + (" · prima: " + m["prima"] if not nuova else ""), "_derivato": 1})
bl = {}
try: bl = json.load(open(S + "/backlog.json"))
except Exception: pass
for r in bl.get("ricerche", []):
    ev.append({"t": r.get("data", "2026-12-20") + " 00:00" if r.get("data") else "2026-12-20 00:00", "agente": "cacciatore",
               "stato": "scartato" if str(r.get("stato", "")).startswith("scartata") else "fatto",
               "cosa": "Ricerca «" + r["ricerca"] + "»", "dettaglio": f"{r.get('volume','?')} ricerche/mese · punteggio {r.get('punteggio','?')} · " + (r.get("motivo_buco") or ""), "_derivato": 1})
ev = [e for e in ev]
ev.sort(key=lambda e: (e["t"], e.get("_derivato", 0) == 0))
for e in ev: e.pop("_derivato", None)
oggi = str(d.date.today()); usati = sum(r["n"] for r in jl(S + "/crediti.jsonl") if r["data"] == oggi)
agenti = {}
for k, (nome, mod_, ruolo) in AG.items():
    mie = [e for e in ev if e["agente"] == k]
    ult = mie[-1] if mie else None
    agenti[k] = {"nome": nome, "modello": mod_, "ruolo": ruolo, "ultimo": ult, "stato": (ult or {}).get("stato", "fermo"),
                 "eventi": mie[-12:][::-1], "conta": len(mie)}
res = ""
try: res = open(B + "/logs/seo_ultimo_resoconto.txt").read()
except OSError: pass
def js(p, v):
    try: return json.load(open(p))
    except Exception: return v
from urllib.parse import urlparse
dom = js(S + "/domande_forum.json", {}).get("domande", []); asc = js(S + "/ascolti.json", [])
siti = {}
for x in dom: siti.setdefault(urlparse(x["url"]).netloc.removeprefix("www."), {"aperte": 0, "negate": 0, "domande": 0})["domande"] += 1
for a in asc:
    for x in a["aperte"]:
        z = siti.setdefault(x["sito"], {"aperte": 0, "negate": 0, "domande": 0}); z["aperte" if x["ok"] else "negate"] += 1
pros = d.datetime.now().replace(hour=6, minute=41, second=0)
while pros <= d.datetime.now() or pros.weekday() not in (0, 2, 4): pros += d.timedelta(days=1)   # come il cron: lun, mer, ven 06:41
ascolto = {"siti": sorted(({"sito": k, **v} for k, v in siti.items()), key=lambda x: (-x["domande"], -x["aperte"])), "domande": dom[-60:][::-1],
           "giri": asc[-10:][::-1], "prossimo": pros.strftime("%Y-%m-%d %H:%M")}
con = js(S + "/contatti.json", {"contatti": [], "giri": []})
pr2 = d.datetime.now().replace(hour=6, minute=41, second=0)
while pr2 <= d.datetime.now() or pr2.weekday() not in (1, 4): pr2 += d.timedelta(days=1)   # come il cron: mar, ven 06:41
contatti = {"voci": con["contatti"][-40:][::-1], "giri": con["giri"][-8:][::-1], "prossimo": pr2.strftime("%Y-%m-%d %H:%M")}
serp = sorted(glob.glob(S + "/serp_storia/*.json"))
out = {"aggiornato": d.datetime.now().strftime("%Y-%m-%d %H:%M"), "crediti": {"usati": round(usati), "tetto": 300},
       "agenti": agenti, "eventi": ev[-40:][::-1], "backlog": bl.get("ricerche", []), "difese": bl.get("difese", []),
       "modifiche": mod[-15:][::-1], "ascolto": ascolto, "contatti": contatti, "resoconto": res, "foto_serp": len(serp)}
os.makedirs("/home/salvatore/centro-comando/seo", exist_ok=True)
json.dump(out, open("/home/salvatore/centro-comando/seo/stato.json", "w"), ensure_ascii=False, indent=1)
