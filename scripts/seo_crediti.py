#!/usr/bin/env python3
"""Registro crediti OpenSEO della squadra SEO. Tetto giornaliero 300 (Salvatore, 20/12/2026).
Uso: seo_crediti.py stato | seo_crediti.py aggiungi N "motivo" """
import datetime as d, json, os, sys
F = "/home/salvatore/risparmio-energetico/seo-squadra/crediti.jsonl"
TETTO = 300
def oggi():
    t = 0
    if os.path.exists(F):
        for r in open(F):
            x = json.loads(r)
            if x["data"] == str(d.date.today()): t += x["n"]
    return t
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "aggiungi":
        open(F, "a").write(json.dumps({"data": str(d.date.today()), "n": float(sys.argv[2]), "motivo": sys.argv[3] if len(sys.argv) > 3 else ""}, ensure_ascii=False) + "\n")
    u = oggi(); print(f"crediti usati oggi: {u:.0f} / {TETTO}  (restano {max(0, TETTO-u):.0f})")
    sys.exit(0 if u < TETTO else 1)
