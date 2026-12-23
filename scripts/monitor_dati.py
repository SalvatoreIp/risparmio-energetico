#!/usr/bin/env python3
"""15/12/2026 (Salvatore): controllo giornaliero dei numeri fino al 15/01/2027. Raccoglie i dati NON OpenSEO e li scrive in
logs/monitor_oggi.json; il resto (Search Console, posizioni) lo legge Claude nello script monitor_giornaliero.sh."""
import collections, datetime as d, json, os, sys
import requests
oggi = d.date.today()
out = {"data": str(oggi)}
# 1) visite del sito dal NOSTRO contatore (senza cookie): per giorno, Google / Bing e simili / totale
import sys as _s; _s.path.insert(0, "/home/salvatore/contaclic")
from contaclic import probabile_robot
g = collections.defaultdict(lambda: collections.Counter())
for r in open("/home/salvatore/contaclic/visite.jsonl"):
    try: x = json.loads(r)
    except Exception: continue
    if x.get("s") != "energia": continue
    giorno = x["t"][:10]
    if giorno < str(oggi - d.timedelta(14)): continue
    if probabile_robot(x): g[giorno]["probabili_robot"] += 1; continue   # 23/12: a parte, fuori dal totale
    da = x.get("da", "")
    k = "google" if da.startswith("google") else "bing_e_simili" if any(s in da for s in ("bing", "duckduckgo", "yahoo", "ecosia", "qwant", "brave")) else "altro"
    g[giorno][k] += 1; g[giorno]["totale"] += 1
out["visite_sito_per_giorno"] = {k: dict(v) for k, v in sorted(g.items())}
# 2) Facebook follower + storico
sys.path.insert(0, "/home/salvatore/assistente-pagine"); sys.path.insert(0, "/home/salvatore/ultime-parole")
try:
    import moderatore as m
    out["fb_follower"] = requests.get("https://graph.facebook.com/v21.0/" + m.PAGINA, params={"fields": "followers_count", "access_token": m.token_pagina()}, timeout=60).json().get("followers_count")
except Exception as e:
    out["fb_follower_errore"] = str(e)[:100]
# 3) YouTube: ultimi 7 giorni vs 7 prima, Short A e film fucilazione
try:
    import yt_api as y
    def rep(a, b, met, **k):
        return y.report(startDate=str(a), endDate=str(b), metrics=met, **k).get("rows")
    out["yt_7g"] = rep(oggi - d.timedelta(7), oggi - d.timedelta(1), "views,estimatedMinutesWatched,subscribersGained")
    out["yt_7g_prima"] = rep(oggi - d.timedelta(14), oggi - d.timedelta(8), "views,estimatedMinutesWatched,subscribersGained")
    v = y.get("videos", part="statistics", id="iwxMXh-D9MI,8l-8pKqYh8U")["items"]
    out["yt_video"] = {x["id"]: x["statistics"].get("viewCount") for x in v}
    try:
        r = y.report(startDate="2026-12-13", endDate=str(oggi), metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio",
                     filters="video==iwxMXh-D9MI;audienceType==ORGANIC").get("rows", [])
        out["short_A_ritenzione"] = [(round(a, 2), round(b, 2)) for a, b in r[::6]]
    except Exception as e:
        out["short_A_ritenzione"] = "non ancora disponibile"
except Exception as e:
    out["yt_errore"] = str(e)[:150]
json.dump(out, open("/home/salvatore/risparmio-energetico/logs/monitor_oggi.json", "w"), ensure_ascii=False, indent=1)
with open("/home/salvatore/risparmio-energetico/logs/monitor_storico.jsonl", "a") as f:
    f.write(json.dumps({k: out.get(k) for k in ("data", "fb_follower", "yt_7g", "yt_video")}, ensure_ascii=False) + "\n")
print("ok")
