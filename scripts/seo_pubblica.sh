#!/bin/bash
# Pubblicatore della squadra SEO (nessun modello): controllo -> build -> deploy -> IndexNow -> un commit separato.
# Uso: seo_pubblica.sh "messaggio commit" file1.md [file2.md ...]
set -e
cd /home/salvatore/risparmio-energetico
MSG="$1"; shift
[ -z "$MSG" ] || [ $# -eq 0 ] && { echo "uso: seo_pubblica.sh MSG file.md..."; exit 2; }
python3 scripts/controlla_articolo.py $(printf "%s\n" "$@" | grep "\.md$") | tee /tmp/seo_controllo.txt
grep -q "ERRORE" /tmp/seo_controllo.txt && { echo "BLOCCATO: ci sono ERRORI"; exit 1; }
rm -rf public/ && hugo --minify > /dev/null
npx wrangler pages deploy public --project-name risparmio-energetico --commit-dirty=true > /tmp/seo_deploy.txt 2>&1 || { cat /tmp/seo_deploy.txt; exit 1; }
python3 scripts/indexnow.py | tail -1
git add content static public seo-squadra "$@" 2>/dev/null || true
git commit -q -m "$MSG

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>"
git push -q
echo "pubblicato: $MSG"
