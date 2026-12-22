# Squadra SEO di guida-energia.com (nata il 20/12/2026, decisione di Salvatore)

Obiettivo: trovare ricerche con domanda vera ma risposte deboli (buchi), coprirli, e MANTENERE il posizionamento
con un ciclo: ricerca -> scrittura -> revisione -> pubblicazione -> sorveglianza -> difesa -> di nuovo.

Ruoli (file in .claude/agents/): seo-cacciatore, seo-scrittore, seo-revisore, seo-sorvegliante, seo-difensore.
Il pubblicatore e' lo script scripts/seo_pubblica.sh (nessun modello).

Regole fisse
- Tetto crediti OpenSEO: 300 al giorno (registro: seo-squadra/crediti.jsonl, script scripts/seo_crediti.py). Superato = ci si ferma.
- Massimo 2 pagine nuove al giorno. Mai cancellare pagine. Un commit separato per ogni modifica (si annulla con git revert).
- Una pagina nuova parte SOLO se il Cacciatore scrive il motivo del buco (chi occupa i primi 10 e perche' e' debole).
- Ogni modifica e' registrata in seo-squadra/modifiche.jsonl con i numeri di prima; dopo 4 giorni il Sorvegliante scrive l'esito.
- Fotografia dei risultati (SERP) delle ricerche importanti ogni settimana in seo-squadra/serp_storia/ (manca la storia: cominciata il 20/12).
- Regole editoriali: CLAUDE.md del sito (fatti verificati, conto in euro, tono concreto, niente link Amazon, slug esplicito).
- Resoconto: un solo messaggio Telegram al giorno (gia' esiste il monitor delle 08:35: la squadra si innesta li').

Ascolto dei forum (dal 21/12/2026): lunedi', mercoledi' e venerdi' alle 06:41 scripts/seo_ascolto.py raccoglie 5-10 domande vere in domande_forum.json. SOLO LETTURA: nessuna iscrizione e nessun messaggio nei forum (decisione di Salvatore). L'agente che legge il web non ha accesso a file, comandi o chiavi.
