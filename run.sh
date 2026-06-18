#!/bin/bash
# Things3 weekly planner. Запуск: bash run.sh   (LIVE)
#                          DRY_RUN=1 bash run.sh (превью без изменений в Things)
set -uo pipefail

export PATH="/Users/sasha/.npm-global/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
BASE="$(cd "$(dirname "$0")" && pwd)"
cd "$BASE"

# --- даты текущей рабочей недели (Пн–Пт), BSD date ---
off=$(( $(date +%u) - 1 ))
MON=$(date -v-${off}d +%Y-%m-%d)
TUE=$(date -v-${off}d -v+1d +%Y-%m-%d)
WED=$(date -v-${off}d -v+2d +%Y-%m-%d)
THU=$(date -v-${off}d -v+3d +%Y-%m-%d)
FRI=$(date -v-${off}d -v+4d +%Y-%m-%d)
NOW=$(date "+%Y-%m-%d %H:%M")

# --- режим: dry-run запрещает мутацию на уровне allowlist ---
READONLY="mcp__things__get_inbox,mcp__things__get_today,mcp__things__get_anytime,mcp__things__get_upcoming,mcp__things__get_tags,mcp__things__get_projects,mcp__things__get_areas,Write"
if [ "${DRY_RUN:-0}" = "1" ]; then
  MODE="DRY_RUN — НЕ вызывай update_todo, только запиши plan.json"
  TOOLS="$READONLY"
else
  MODE="LIVE — проставь даты через update_todo и запиши plan.json"
  TOOLS="$READONLY,mcp__things__update_todo"
fi

# --- auth: токен из файла -> env -> --bare (без keychain); иначе keychain ---
TOKEN_FILE="$HOME/.secrets/claude-oauth-token.txt"
if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ] && [ -f "$TOKEN_FILE" ]; then
  export CLAUDE_CODE_OAUTH_TOKEN="$(tr -d '[:space:]' < "$TOKEN_FILE")"
fi
if [ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ]; then BARE="--bare"; else BARE=""; fi

HEADER="WEEK (рабочие дни этой недели):
monday: $MON
tuesday: $TUE
wednesday: $WED
thursday: $THU
friday: $FRI

NOW: $NOW
OUTPUT: $BASE/plan.json
MODE: $MODE

---
"
PROMPT="$HEADER$(cat "$BASE/plan_prompt.md")"

echo "[$(date '+%H:%M:%S')] планирование недели $MON..$FRI, режим=${DRY_RUN:+DRY}${DRY_RUN:-LIVE}"

claude -p "$PROMPT" $BARE \
  --model opus \
  --mcp-config "$BASE/mcp.json" \
  --strict-mcp-config \
  --allowedTools "$TOOLS" \
  --permission-mode acceptEdits \
  --output-format text

if [ ! -f "$BASE/plan.json" ]; then
  echo "[ОШИБКА] plan.json не создан — план не построен" >&2
  exit 1
fi

python3 "$BASE/render_dashboard.py" || { echo "[ОШИБКА] рендер дашборда" >&2; exit 1; }

open "$BASE/weekly_plan.html"
echo "[$(date '+%H:%M:%S')] готово"
