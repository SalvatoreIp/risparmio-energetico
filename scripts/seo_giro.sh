#!/bin/bash
# Giro quotidiano della squadra SEO (20/12/2026, Salvatore). Cron 07:20. Log: logs/seo_giro.log
export PATH="/home/salvatore/.npm-global/bin:/home/salvatore/.local/bin:/usr/local/bin:/usr/bin:/bin"
cd /home/salvatore/risparmio-energetico || exit 1
mkdir -p logs
git pull --ff-only origin main >> logs/seo_giro.log 2>&1
echo "=== $(date '+%F %T') inizio giro" >> logs/seo_giro.log
timeout 5400 /home/salvatore/.local/bin/claude -p "$(cat scripts/seo_giro_prompt.txt)" \
  --model claude-sonnet-5 \
  --allowedTools "Bash Read Write Edit Glob Grep WebSearch WebFetch ToolSearch Agent mcp__plugin_openseo_openseo__* mcp__claude_ai_ElevenLabs__creative_generate_image mcp__claude_ai_ElevenLabs__creative_get_flow_run_status" \
  --disallowedTools "mcp__claude_ai_Zoho_Mail" "mcp__claude_ai_Gmail" "mcp__claude_ai_Canva" "mcp__claude_ai_Google_Drive" \
  --permission-mode bypassPermissions >> logs/seo_giro.log 2>&1
python3 scripts/seo_stato.py >> logs/seo_giro.log 2>&1
echo "=== $(date '+%F %T') fine giro" >> logs/seo_giro.log
