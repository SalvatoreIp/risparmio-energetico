#!/usr/bin/env python3
"""Diario della squadra SEO, letto dalla SEO room del Centro di comando.
Uso: seo_attivita.py AGENTE STATO "cosa sta facendo / ha fatto" ["dettaglio"]
AGENTE: sorvegliante|cacciatore|scrittore|revisore|difensore|orecchio|ambasciatore|pubblicatore  STATO: in-corso|fatto|scartato|errore"""
import datetime as d, json, sys, subprocess
F = "/home/salvatore/risparmio-energetico/seo-squadra/attivita.jsonl"
if len(sys.argv) < 4: sys.exit(__doc__)
ev = {"t": d.datetime.now().strftime("%Y-%m-%d %H:%M"), "agente": sys.argv[1], "stato": sys.argv[2], "cosa": sys.argv[3], "dettaglio": sys.argv[4] if len(sys.argv) > 4 else ""}
open(F, "a").write(json.dumps(ev, ensure_ascii=False) + "\n")
subprocess.run([sys.executable, "/home/salvatore/risparmio-energetico/scripts/seo_stato.py"], check=False)
