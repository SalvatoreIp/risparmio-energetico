#!/usr/bin/env python3
"""POSTINO (24/12/2026, Salvatore: "ho bisogno di agenti che si muovano per me"): spedisce da redazione@guida-energia.com le bozze
dell'Ambasciatore gia' passate dal controllore. Nessun modello qui dentro: solo regole.
Silenzio = parte: ogni bozza arriva intera su Telegram con il pulsante "Non mandare"; se nessuno lo tocca parte dopo 24 ore.
Freni: 1 al giorno, 3 in 7 giorni, lun-ven 9-17, un solo messaggio per sito PER SEMPRE, nessun sollecito, solo indirizzi pubblicati
sul loro sito e non personali, niente invio senza ~/.redazione-mail.env. Fermare tutto: creare seo-squadra/POSTINO_STOP.
Uso: seo_postino.py            giro del cron
     seo_postino.py --chiave   (Salvatore, in Termius) chiede la password per app, la prova e la salva
     seo_postino.py --prova    manda una mail di prova alla casella stessa della redazione"""
import datetime as D, email, fcntl, html, imaplib, json, os, re, smtplib, sys, urllib.request
from email.header import decode_header, make_header
from email.message import EmailMessage
from email.utils import formataddr, make_msgid, parseaddr
from urllib.parse import urlparse, unquote
R = "/home/salvatore/risparmio-energetico"; S = f"{R}/seo-squadra"; FILE = f"{S}/contatti.json"
CHIAVE = os.path.expanduser("~/.redazione-mail.env"); STOP = f"{S}/POSTINO_STOP"; REGISTRO = f"{R}/logs/postino_inviate.jsonl"
IO = "redazione@guida-energia.com"; NOME = "Redazione Guida Energia"
AL_GIORNO, IN_7_GIORNI, ATTESA_ORE = 1, 3, 24
RUOLI = {"info", "redazione", "contatti", "contatto", "segreteria", "ufficiostampa", "stampa", "press", "webmaster", "blog", "posta", "mail", "associazione", "staff", "news", "ciao", "hello", "sportello"}
VIETATE = re.compile(r"salvatore|ippolito", re.I)
F = "%Y-%m-%d %H:%M"

def telegram(testo, bottoni=None):
    sys.path.insert(0, "/home/salvatore/assistente-pagine")
    from comune import chat_id, tg
    d = dict(chat_id=chat_id(), text=testo[:4000], disable_web_page_preview=True)
    if bottoni: d["reply_markup"] = {"inline_keyboard": bottoni}
    return bool(tg("sendMessage", **d).get("ok"))

def chiave():
    try: d = dict(l.strip().split("=", 1) for l in open(CHIAVE) if "=" in l)
    except OSError: return None
    return d if d.get("PASSWORD") and d.get("SMTP") else None

def smtp(host, pwd):
    s = smtplib.SMTP(host, 587, timeout=40); s.starttls(); s.login(IO, pwd); return s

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

def leggi_risposte(k, a):
    M = imaplib.IMAP4_SSL(k.get("IMAP") or "imappro.zoho.eu", 993, timeout=40); M.login(IO, k["PASSWORD"]); M.select("INBOX")
    for i in M.search(None, "UNSEEN")[1][0].split():
        m = email.message_from_bytes(M.fetch(i, "(BODY.PEEK[])")[1][0][1]); da = parseaddr(str(make_header(decode_header(m.get("From") or ""))))
        ogg = str(make_header(decode_header(m.get("Subject") or ""))); corpo = ""
        for p in m.walk():
            if p.get_content_type() == "text/plain": corpo = (p.get_payload(decode=True) or b"").decode(p.get_content_charset() or "utf8", "ignore"); break
        for c in a["contatti"]:
            if c.get("email", "").lower() == da[1].lower() and c["stato"] == "inviata": c["stato"] = "ha risposto"; salva(a)
        if telegram(f"📬 Posta della redazione\nDa: {da[0]} <{da[1]}>\nOggetto: {ogg}\n\n{corpo.strip()[:1500] or '(senza testo semplice: aprila su Zoho)'}"): M.store(i, "+FLAGS", "\\Seen")
    M.logout()

def giro():
    if os.path.exists(STOP): return
    k = chiave()
    if not k: return
    l = lucchetto(); a = json.load(open(FILE)); ora = D.datetime.now()
    if k.get("IMAP"):
        try: leggi_risposte(k, a)
        except Exception as e: print(ora.strftime(F), "posta in arrivo non letta:", type(e).__name__)
    if ora.weekday() > 4 or not 9 <= ora.hour < 17: return
    gia = inviate(); siti = {x["sito"] for x in gia} | {x["email"] for x in gia}
    for c in a["contatti"]:
        if c["stato"] != "da approvare": continue
        c["email"] = trova_email(c)
        if not c["email"]: c["stato"] = "senza indirizzo"; salva(a); continue
        if VIETATE.search(c["oggetto"] + c["messaggio"]): c["stato"] = "bloccata"; salva(a); telegram(f"⚠️ Bozza per {c['sito']} bloccata: conteneva un nome vietato."); continue
        if telegram(f"✉️ Domani la redazione scrive a {c['sito']}\nA: {c['email']}\nOggetto: {c['oggetto']}\n\n{c['messaggio']}\n\nSe non fai niente parte da sola.",
                    [[{"text": "✋ Non mandare", "callback_data": f"ambno:{c['sito']}"[:64]}]]):
            c["stato"] = "in partenza"; c["parte_dal"] = (ora + D.timedelta(hours=ATTESA_ORE)).strftime(F); salva(a)
    recenti = [x for x in gia if D.datetime.strptime(x["quando"], F) > ora - D.timedelta(days=7)]
    if sum(x["quando"][:10] == ora.strftime("%Y-%m-%d") for x in gia) >= AL_GIORNO or len(recenti) >= IN_7_GIORNI: return
    for c in a["contatti"]:
        if c["stato"] != "in partenza" or c["parte_dal"] > ora.strftime(F): continue
        if c["sito"] in siti or c["email"] in siti: c["stato"] = "gia' scritto"; salva(a); continue
        m = EmailMessage(); m["From"] = formataddr((NOME, IO)); m["To"] = c["email"]; m["Subject"] = c["oggetto"]; m["Message-ID"] = make_msgid(domain="guida-energia.com")
        m.set_content(c["messaggio"])
        c["stato"] = "in spedizione"; salva(a)   # se qualcosa si interrompe qui NON si riprova: meglio persa che doppia
        try: s = smtp(k["SMTP"], k["PASSWORD"]); s.send_message(m); s.quit()
        except Exception as e:
            c["stato"] = "errore"; salva(a); telegram(f"⚠️ Mail a {c['sito']} non partita: {type(e).__name__}"); print(ora.strftime(F), c["sito"], type(e).__name__); return
        open(REGISTRO, "a").write(json.dumps({"quando": ora.strftime(F), "sito": c["sito"], "email": c["email"], "oggetto": c["oggetto"]}, ensure_ascii=False) + "\n")
        c["stato"] = "inviata"; c["inviata"] = ora.strftime(F); salva(a); telegram(f"📤 Mail spedita a {c['sito']}."); print(ora.strftime(F), "inviata", c["sito"]); return

def imposta():
    import getpass
    p = getpass.getpass("Incolla la password per app di Zoho (non si vede mentre la incolli) e premi Invio: ").replace(" ", "").strip()
    for h in ("smtppro.zoho.eu", "smtp.zoho.eu"):
        try: smtp(h, p).quit(); break
        except Exception as e: print(f"  {h}: no ({type(e).__name__})")
    else: print("NON RIUSCITO: Zoho non accetta l'invio con questa password. Non ho salvato niente."); return
    im = ""
    for x in ("imappro.zoho.eu", "imap.zoho.eu"):
        try: M = imaplib.IMAP4_SSL(x, 993, timeout=30); M.login(IO, p); M.logout(); im = x; break
        except Exception: pass
    with os.fdopen(os.open(CHIAVE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: f.write(f"SMTP={h}\nIMAP={im}\nPASSWORD={p}\n")
    print("OK, invio attivo." + (" Leggo anche le risposte." if im else " Le risposte pero' non le posso leggere: arrivano solo nell'app Zoho."))

def prova():
    k = chiave() or sys.exit("manca la chiave"); m = EmailMessage(); m["From"] = formataddr((NOME, IO)); m["To"] = IO; m["Subject"] = "Prova del postino"; m.set_content("Prova automatica.")
    s = smtp(k["SMTP"], k["PASSWORD"]); s.send_message(m); s.quit(); print("prova spedita")

if __name__ == "__main__": (imposta if "--chiave" in sys.argv else prova if "--prova" in sys.argv else giro)()
