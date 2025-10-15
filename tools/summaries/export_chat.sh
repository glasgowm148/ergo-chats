#!/bin/bash

# Configuration Variables
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
if [ -f "$ROOT_DIR/.env" ]; then
  # shellcheck disable=SC1090
  source "$ROOT_DIR/.env"
fi
if [ -f "$SCRIPT_DIR/config/.env" ]; then
  # shellcheck disable=SC1090
  source "$SCRIPT_DIR/config/.env"
fi

# Discord token (keep this secure and do not share)
DISCORD_TOKEN=$DISCORD_TOKEN

# Use the OPENAI_API_KEY from the .env file
OPENAI_API_KEY=$OPENAI_API_KEY

# Output base directory for the exported chat logs
OUTPUT_BASE_DIR="./output"

# Path to DiscordChatExporter.Cli executable
EXPORTER_PATH="DiscordChatExporter/DiscordChatExporter.Cli"

# Export format (e.g., PlainText, HtmlDark)
EXPORT_FORMAT="HtmlDark"

# Check if the time range argument is provided
if [ -z "$1" ]; then
  echo "Usage: $0 <time_range> (e.g., 1d, 7d, 1w, 5h) [server/channel]"
  exit 1
fi

# Calculate dates based on the provided time range (portable with Python)
time_unit=${1: -1}
time_value=${1%[dwmh]}
read -r AFTER_DATE BEFORE_DATE <<EOF
$(python3 - <<PY
import sys
from datetime import datetime, timedelta, timezone
val = int("${time_value}" or 1)
unit = "${time_unit}"
now = datetime.now(timezone.utc)
if unit == 'd':
    after = now - timedelta(days=val)
elif unit == 'w':
    after = now - timedelta(weeks=val)
elif unit == 'm':
    # Approximate month as 30 days for export purposes
    after = now - timedelta(days=30*val)
elif unit == 'h':
    after = now - timedelta(hours=val)
else:
    print('Invalid time unit', file=sys.stderr); sys.exit(1)
print(after.replace(microsecond=0).strftime('%Y-%m-%d %H:%M:%S'), now.replace(microsecond=0).strftime('%Y-%m-%d %H:%M:%S'))
PY
)
EOF
AFTER_DATE_FORMATTED=$(date -u -r "$(python3 -c "from datetime import datetime; import sys; print(int(datetime.strptime('$AFTER_DATE','%Y-%m-%d %H:%M:%S').timestamp()))")" '+%d%b' 2>/dev/null || echo "$(echo "$AFTER_DATE" | cut -d'-' -f3 | cut -d' ' -f1)")
BEFORE_DATE_FORMATTED=$(date -u '+%d%b' 2>/dev/null || date '+%d%b')

# Create the export directory based on the date range
EXPORT_DIR="$OUTPUT_BASE_DIR/export-server-${AFTER_DATE_FORMATTED}_${BEFORE_DATE_FORMATTED}"
mkdir -p "$EXPORT_DIR"

# Check if the export type argument is provided, otherwise ask the user
if [ -z "$2" ]; then
  read -p "Do you want to export the entire server or a specific channel? (enter 'server' or 'channel'): " EXPORT_TYPE
else
  EXPORT_TYPE=$2
fi

if [ "$EXPORT_TYPE" == "server" ]; then
  # Export all channels within the specified server
  echo "Exporting messages for the entire server"
  EXPORT_PATH="$EXPORT_DIR/%G/%C.html"
  $EXPORTER_PATH exportguild \
    -t "$DISCORD_TOKEN" \
    -g "$DISCORD_SERVER_ID" \
    --after "$AFTER_DATE" \
    --before "$BEFORE_DATE" \
    -o "$EXPORT_PATH" \
    --media \
    --format "$EXPORT_FORMAT"
  
  echo "Exported messages for the entire server have been written to the following files:"
  find "$EXPORT_DIR" -type f -name '*.html'
  echo "Running sanitise.py script for the entire server..."
  python3 sanitise.py --input-dir "$EXPORT_DIR"

elif [ "$EXPORT_TYPE" == "channel" ]; then
  # Check if the channel ID argument is provided, otherwise ask the user
  if [ -z "$3" ]; then
    read -p "Enter the channel ID to export: " CHANNEL_ID
  else
    CHANNEL_ID=$3
  fi
  # Export a specific channel
  echo "Exporting messages for channel ID: $CHANNEL_ID"
  EXPORT_PATH="$EXPORT_DIR/channel_$CHANNEL_ID.html"
  $EXPORTER_PATH export \
    -t "$DISCORD_TOKEN" \
    -c "$CHANNEL_ID" \
    --after "$AFTER_DATE" \
    --before "$BEFORE_DATE" \
    -o "$EXPORT_PATH" \
    --media \
    --format "$EXPORT_FORMAT"
  echo "Exported messages for channel ID: $CHANNEL_ID have been written to the file:"
  echo "$EXPORT_PATH"
  echo "Running sanitise.py script for channel ID: $CHANNEL_ID..."
  python3 sanitise.py --input-dir "$EXPORT_DIR/channel_$CHANNEL_ID.html"
else
  echo "Invalid option. Please enter 'server' or 'channel'."
  exit 1
fi

