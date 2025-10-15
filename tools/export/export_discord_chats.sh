#!/bin/bash

# Configuration Variables

# Discord token is loaded from the repository root .env
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
if [ -f "$ROOT_DIR/.env" ]; then
  # shellcheck disable=SC1090
  source "$ROOT_DIR/.env"
fi
DISCORD_TOKEN=${DISCORD_TOKEN:?DISCORD_TOKEN not set}

# Use the OPENAI_API_KEY from the .env file (optional)
OPENAI_API_KEY=${OPENAI_API_KEY}

# Channel ID for the development channel
CHANNEL_ID="669989266478202917"

# Output directory for the exported chat logs
OUTPUT_DIR="../output"

# Path to DiscordChatExporter.Cli executable
EXPORTER_PATH="./DiscordChatExporter.Cli"

# Export format (e.g., PlainText, HtmlDark)
EXPORT_FORMAT="PlainText"

# Calculate dates for the previous Wednesday and Thursday (UTC) using Python for portability
read -r AFTER_DATE BEFORE_DATE <<EOF
$(python3 - <<'PY'
import datetime as dt
from datetime import timezone, timedelta
now = dt.datetime.now(timezone.utc)
# Wednesday=2, Thursday=3
def last_weekday(target):
    days = (now.weekday() - target) % 7
    d = now - timedelta(days=days)
    return d.replace(hour=0, minute=0, second=0, microsecond=0)
last_wed = last_weekday(2)
last_thu = last_weekday(3)
print(last_wed.strftime('%Y-%m-%d %H:%M:%S'), last_thu.strftime('%Y-%m-%d %H:%M:%S'))
PY
)
EOF

# Run the export command
$EXPORTER_PATH export \
    -t "$DISCORD_TOKEN" \
    -c "$CHANNEL_ID" \
    --after "$AFTER_DATE" \
    --before "$BEFORE_DATE" \
    -o "$OUTPUT_DIR" \
    --media \
    --format "$EXPORT_FORMAT"
