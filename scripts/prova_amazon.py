#!/usr/bin/env python3
"""Prova Amazon (24/12/2026 - 21/01/2027, Salvatore): quante PERSONE al giorno cliccano verso Amazon da Guida Energia?
Conta una persona una volta al giorno (robot esclusi dal contatore). Soglia per rifare domanda: 2 persone al giorno.
Uso: prova_amazon.py [--telegram]"""
import datetime as D, importlib.util, json, sys
sys.path.insert(0, "/home/salvatore/contaclic")
argomenti, sys.argv = sys.argv, ["contaclic"]
s = importlib.util.spec_from_file_location("cc", "/home/salvatore/contaclic/contaclic.py"); cc = importlib.util.module_from_spec(s); s.loader.exec_module(cc)
INIZIO, FINE, OGGI = D.date(2026, 12, 25), D.date(2027, 1, 21), D.date.today()   # il 24/12 non si conta: prove nostre
if OGGI > FINE + D.timedelta(days=1): sys.exit()
PAG = {"/riscaldamento/stufa-elettrica-basso-consumo/": "stufa elettrica", "/riscaldamento/scaldabagno-a-pompa-di-calore/": "scaldabagno", "/guide/quanto-consuma-piano-induzione/": "piano a induzione",
       "/riscaldamento/riscaldare-con-il-condizionatore/": "condizionatore", "/riscaldamento/costo-riscaldamento-casa-2026/": "costo riscaldamento"}
dentro = lambda x: INIZIO.isoformat() <= x["t"][:10] < OGGI.isoformat() and x.get("s") == "energia"
clic = {(x["t"][:10], x["i"], x["p"]) for x in cc.clic_umani() if dentro(x)}
persone = {(g, i) for g, i, _ in clic}
visite = set()
for l in open("/home/salvatore/contaclic/visite.jsonl"):
    try: x = json.loads(l)
    except ValueError: continue
    if x.get("p") in PAG and dentro(x) and not cc.BOT.search(x.get("ua", "")) and not cc.FINTI.search(x.get("ua", "")): visite.add((x["t"][:10], x["i"], x["p"]))
giorni = max(0, (min(OGGI, FINE + D.timedelta(days=1)) - INIZIO).days); media = len(persone) / giorni if giorni else 0
t = f"🛒 Prova Amazon, {giorni} giorni su 28\nPersone che hanno cliccato: {len(persone)} ({media:.1f} al giorno, ne servono 2)\n"
for p, n in PAG.items(): t += f"• {n}: {sum(a[2] == p for a in clic)} clic su {sum(a[2] == p for a in visite)} visite\n"
if giorni >= 7: t += f"Di questo passo: circa {media * 180:.0f} clic in 180 giorni, cioè {media * 1.8:.1f} vendite all'1%. Ne servono 3."
print(t)
if "--telegram" in argomenti:
    sys.path.insert(0, "/home/salvatore/assistente-pagine"); from comune import chat_id, tg
    tg("sendMessage", chat_id=chat_id(), text=t)
