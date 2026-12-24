#!/usr/bin/env python3
"""POSTINO (24/12/2026, Salvatore: "ho bisogno di agenti che si muovano per me"): spedisce da redazione@guida-energia.com le bozze
dell'Ambasciatore gia' passate dal controllore. Nessun modello qui dentro: solo regole.
Silenzio = parte: ogni bozza arriva intera su Telegram con il pulsante "Non mandare"; se nessuno lo tocca parte dopo 24 ore.
Freni: 1 al giorno, 3 in 7 giorni, lun-ven 9-17, un solo messaggio per sito PER SEMPRE, nessun sollecito, solo indirizzi pubblicati
sul loro sito e non personali. Fermare tutto: creare seo-squadra/POSTINO_STOP.
La posta passa dal connettore Zoho Mail di claude.ai (collegato da Salvatore il 24/12) con scripts/zoho_ponte.py: nessuna password sulla VPS.
Uso: seo_postino.py                    giro del cron
     seo_postino.py --prova INDIRIZZO  manda una mail di prova"""
import datetime as D, fcntl, html, json, os, re, sys, urllib.request
from urllib.parse import urlparse, unquote
R = "/home/salvatore/risparmio-energetico"; S = f"{R}/seo-squadra"; FILE = f"{S}/contatti.json"
VISTE = f"{R}/logs/postino_viste.json"; STOP = f"{S}/POSTINO_STOP"; REGISTRO = f"{R}/logs/postino_inviate.jsonl"
IO = "redazione@guida-energia.com"; NOME = "Redazione Guida Energia"
AL_GIORNO, IN_7_GIORNI, ATTESA_ORE = 1, 3, 24
RUOLI = {"info", "redazione", "contatti", "contatto", "segreteria", "ufficiostampa", "stampa", "press", "webmaster", "blog", "posta", "mail", "associazione", "staff", "news", "ciao", "hello", "sportello"}
VIETATE = re.compile(r"salvatore|ippolito", re.I)
F = "%Y-%m-%d %H:%M"
os.environ["PATH"] = "/home/salvatore/.local/bin:/home/salvatore/.npm-global/bin:/usr/local/bin:/usr/bin:/bin"
sys.path.insert(0, f"{R}/scripts")
import zoho_ponte

def telegram(testo, bottoni=None):
    sys.path.insert(0, "/home/salvatore/assistente-pagine")
    from comune import chat_id, tg
    d = dict(chat_id=chat_id(), text=testo[:4000], disable_web_page_preview=True)
    if bottoni: d["reply_markup"] = {"inline_keyboard": bottoni}
    return bool(tg("sendMessage", **d).get("ok"))

def spedisci(a, oggetto, testo):
    return zoho_ponte.esegui("send_mail", path_variables={"accountId": "me"}, body={"fromAddress": f'"{NOME}" <{IO}>', "toAddress": a,
                             "subject": oggetto, "content": testo, "contentType": "plaintext", "encoding": "UTF-8"})

def salva(a):
    json.dump(a, open(FILE + ".tmp", "w"), ensure_ascii=False, indent=1); os.replace(FILE + ".tmp", FILE)

def lucchetto():
    l = open(f"{S}/.postino.lock", "w"); fcntl.flock(l, fcntl.LOCK_EX); return l

def dominio(u): return (urlparse(u).hostname or "").lower().removeprefix("www.")

def trova_email(c):
    """Indirizzo scritto sul LORO sito, di ruolo (info@, redazione@...) o con il nome del sito. Mai indirizzi di persone."""
    trovati = [c.get("email") or ""]
    for u in (c.get("url_contatti"), c.get("url_pagina"), f"https://{c['sito']}/contatti/"):
        if not u or dominio(u) != c["sito"]: continue
        try:
            t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read(1500000).decode("utf8", "ignore")
        except Exception: continue
        trovati += re.findall(r"mailto:([^\"'?>\s]+)", unquote(html.unescape(t)))
    nome_sito = re.sub(r"[^a-z0-9]", "", c["sito"].rsplit(".", 1)[0])
    for e in trovati:
        e = e.strip().lower(); loc, _, dom = e.partition("@")
        if not re.fullmatch(r"[a-z0-9._+-]+@[a-z0-9.-]+\.[a-z]{2,}", e): continue
        if loc in RUOLI and dom == c["sito"] or len(nome_sito) > 5 and re.sub(r"[^a-z0-9]", "", loc) == nome_sito: return e
    return ""

def inviate():
    try: return [json.loads(l) for l in open(REGISTRO) if l.strip()]
    except OSError: return []

def annulla(sito):
    """Chiamata dal bot quando Salvatore tocca 'Non mandare'."""
    l = lucchetto(); a = json.load(open(FILE))
    for c in a["contatti"]:
        if c["sito"] == sito:
            if c["stato"] != "in partenza": return f"Troppo tardi o gia' gestita: {sito} e' \"{c['stato']}\"."
            c["stato"] = "annullata"; salva(a); return f"✋ Non la mando. {sito} resta fuori per sempre."
    return "Bozza non trovata."

def leggi_risposte(a):
    d = zoho_ponte.esegui("list_mails", path_variables={"accountId": "me"}, query_params={"limit": 20, "fields": "messageId,subject,fromAddress,receivedTime,summary"})
    try: viste = json.load(open(VISTE))
    except (OSError, ValueError): viste = None
    msgs = (d.get("data") or {}).get("messages") or []
    if viste is None: json.dump([m["messageId"] for m in msgs], open(VISTE, "w")); return    # prima volta: niente avvisi sul passato
    for m in reversed([m for m in msgs if m["messageId"] not in viste]):
        da = html.unescape(m.get("fromAddress", "")).lower()
        for c in a["contatti"]:
            if c.get("email") and c["email"] in da and c["stato"] == "inviata": c["stato"] = "ha risposto"; salva(a)
        testo = html.unescape(m.get("summary") or "")
        if telegram(f"📬 Posta della redazione\nDa: {da}\nOggetto: {html.unescape(m.get('subject') or '')}\n\n{testo}\n\n(Inizio del messaggio. Per rispondere dillo a Claude.)"):
            viste = (viste + [m["messageId"]])[-400:]; json.dump(viste, open(VISTE, "w"))

def giro():
    if os.path.exists(STOP): return
    l = lucchetto(); a = json.load(open(FILE)); ora = D.datetime.now()
    try: leggi_risposte(a)
    except Exception as e: print(ora.strftime(F), "posta in arrivo non letta:", type(e).__name__, str(e)[:150])
    if ora.weekday() > 4 or not 9 <= ora.hour < 17: return
    gia = inviate(); siti = {x["sito"] for x in gia} | {x["email"] for x in gia}
    for c in a["contatti"]:
        if c["stato"] != "da approvare": continue
        c["email"] = trova_email(c)
        if not c["email"]: c["stato"] = "senza indirizzo"; salva(a); continue
        if VIETATE.search(c["oggetto"] + c["messaggio"]): c["stato"] = "bloccata"; salva(a); telegram(f"⚠️ Bozza per {c['sito']} bloccata: conteneva un nome vietato."); continue
        if telegram(f"✉️ La redazione vuole scrivere a {c['sito']}\nA: {c['email']}\nOggetto: {c['oggetto']}\n\n{c['messaggio']}\n\nSe non fai niente parte da sola dopo 24 ore, nel primo giorno lavorativo utile.",
                    [[{"text": "✋ Non mandare", "callback_data": f"ambno:{c['sito']}"[:64]}]]):
            c["stato"] = "in partenza"; c["parte_dal"] = (ora + D.timedelta(hours=ATTESA_ORE)).strftime(F); salva(a)
    recenti = [x for x in gia if D.datetime.strptime(x["quando"], F) > ora - D.timedelta(days=7)]
    if sum(x["quando"][:10] == ora.strftime("%Y-%m-%d") for x in gia) >= AL_GIORNO or len(recenti) >= IN_7_GIORNI: return
    for c in a["contatti"]:
        if c["stato"] != "in partenza" or c["parte_dal"] > ora.strftime(F): continue
        if c["sito"] in siti or c["email"] in siti: c["stato"] = "gia' scritto"; salva(a); continue
        c["stato"] = "in spedizione"; salva(a)   # se qualcosa si interrompe qui NON si riprova: meglio persa che doppia
        try: spedisci(c["email"], c["oggetto"], c["messaggio"])
        except Exception as e:
            c["stato"] = "errore"; salva(a); telegram(f"⚠️ Mail a {c['sito']}: non sono sicuro che sia partita, non riprovo da solo. Dillo a Claude."); print(ora.strftime(F), c["sito"], type(e).__name__, str(e)[:200]); return
        open(REGISTRO, "a").write(json.dumps({"quando": ora.strftime(F), "sito": c["sito"], "email": c["email"], "oggetto": c["oggetto"]}, ensure_ascii=False) + "\n")
        c["stato"] = "inviata"; c["inviata"] = ora.strftime(F); salva(a); telegram(f"📤 Mail spedita a {c['sito']}."); print(ora.strftime(F), "inviata", c["sito"]); return

if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]: print(json.dumps(spedisci(sys.argv[2], "Prova del Postino", "Buongiorno,\n\nquesta è una prova automatica: perché l'accento, l'apostrofo e gli a capo arrivino giusti.\n\nLa redazione di Guida Energia\nhttps://guida-energia.com"), ensure_ascii=False)[:400])
    else: giro()
