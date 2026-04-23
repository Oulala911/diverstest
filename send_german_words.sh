#!/bin/bash
# Dagelijkse wrapper voor de Duitse woordenschat-mailer.
# Wordt aangeroepen door cron om 9u 's ochtends.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="$SCRIPT_DIR/.env"

if [ -f "$ENV_FILE" ]; then
    set -a
    source "$ENV_FILE"
    set +a
fi

/usr/bin/python3 "$SCRIPT_DIR/send_german_words.py" >> "$SCRIPT_DIR/mail.log" 2>&1
