#!/bin/bash
# 15/12/2026 (Salvatore): controllo giornaliero dei numeri, da solo, fino al 15/01/2027. Telegram + logs/monitor_giornaliero.log
cd /home/salvatore/risparmio-energetico || exit 1
[ "$(date +%Y%m%d)" -gt 20270115 ] && exit 0
PATH=/home/salvatore/.npm-global/bin:/home/salvatore/.local/bin:/usr/local/bin:/usr/bin:/bin
/home/salvatore/venv-reel/bin/python scripts/monitor_dati.py > /dev/null 2>&1
LUNEDI=""; [ "$(date +%u)" = "1" ] && LUNEDI="Oggi è lunedì: lancia run_rank_tracker sul tracker 6c10e962-c223-4342-8e93-8de264864f31 con maxCostCredits 140 (una volta sola), e scrivi che i risultati si leggono domani."
TESTO=$(timeout 900 claude -p "Sei l'assistente di Salvatore (italiano semplice, tono concreto, niente enfasi, nessun gergo). Prepara il RESOCONTO GIORNALIERO dei numeri, massimo 14 righe, da mandare su Telegram.
Dati da leggere:
1) File /home/salvatore/risparmio-energetico/logs/monitor_oggi.json (nostro contatore visite del sito per giorno, follower Facebook, YouTube ultimi 7 giorni contro i 7 prima, Short A, ritenzione).
2) OpenSEO progetto 085ebbc1-da13-4a08-b872-f22462660434: get_search_console_performance dimensione date dal 2026-12-01 a ieri (i dati degli ultimi 2 giorni sono incompleti, dillo se serve) e per pagina degli ultimi 7 giorni; get_rank_tracker (tracker 6c10e962-c223-4342-8e93-8de264864f31, senza crediti) per le posizioni delle 10 ricerche sullo scaldasonno.
$LUNEDI
Contesto: il 1-4/12 il sito ha avuto un picco da Google (circa 1.000-1.300 impressioni e 25-30 clic al giorno, quasi tutto mobile, posizione 4-6) poi è tornato a 23-128 impressioni; vogliamo capire SE E QUANDO rientra e perché. Confronta con quel picco e con il giorno prima. Riporta: clic e impressioni Google, visite Google/Bing dal nostro contatore, quante delle 10 ricerche sono nei primi 10 su mobile e le variazioni, follower Facebook (+/- rispetto a ieri), YouTube (visualizzazioni 7 giorni e Short A, curva di ritenzione se c'è). Chiudi con UNA riga: cosa è cambiato davvero oggi e se serve fare qualcosa (di solito: niente). Non inventare numeri mancanti: scrivi 'non disponibile'. Rispondi SOLO con il testo del resoconto." \
  --allowedTools "Read" "mcp__plugin_openseo_openseo__get_search_console_performance" "mcp__plugin_openseo_openseo__get_rank_tracker" "mcp__plugin_openseo_openseo__run_rank_tracker" 2>/dev/null)
[ -z "$TESTO" ] && TESTO="Resoconto giornaliero non riuscito oggi (claude non ha risposto). Riprovo domani."
{ echo "=== $(date '+%F %T')"; echo "$TESTO"; } >> logs/monitor_giornaliero.log
TESTO="$TESTO" python3 - <<'P'
import os, sys
sys.path.insert(0, "/home/salvatore/centro-comando")
import posta_uscita
posta_uscita._tg("sendMessage", {"text": "📊 Numeri di oggi\n\n" + os.environ["TESTO"][:3800]})
P
