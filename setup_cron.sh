#!/bin/bash
# Setup script for daily German word email cron job.
# Run once: bash setup_cron.sh <your-gmail@gmail.com> <app-password>

GMAIL_SENDER="$1"
GMAIL_APP_PASSWORD="$2"

if [[ -z "$GMAIL_SENDER" || -z "$GMAIL_APP_PASSWORD" ]]; then
  echo "Gebruik: bash setup_cron.sh jouw@gmail.com jouw-app-wachtwoord"
  echo ""
  echo "Hoe maak je een Gmail App Wachtwoord aan:"
  echo "  1. Ga naar https://myaccount.google.com/security"
  echo "  2. Zet 2-stapsverificatie aan (als nog niet gedaan)"
  echo "  3. Zoek naar 'App-wachtwoorden' en maak er een aan voor 'Mail'"
  echo "  4. Gebruik dat 16-cijferig wachtwoord hier"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Write environment file (kept out of git)
ENV_FILE="$SCRIPT_DIR/.env_german_mail"
cat > "$ENV_FILE" << EOF
GMAIL_SENDER=$GMAIL_SENDER
GMAIL_APP_PASSWORD=$GMAIL_APP_PASSWORD
EOF
chmod 600 "$ENV_FILE"

# Write the cron wrapper script
WRAPPER="$SCRIPT_DIR/run_daily_german.sh"
cat > "$WRAPPER" << 'WRAPPER_EOF'
#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$SCRIPT_DIR/.env_german_mail"
export GMAIL_SENDER GMAIL_APP_PASSWORD
/usr/bin/python3 "$SCRIPT_DIR/send_german_words.py" >> "$SCRIPT_DIR/mail.log" 2>&1
WRAPPER_EOF
chmod +x "$WRAPPER"

# Install cron job (daily at 09:00)
CRON_LINE="0 9 * * * $WRAPPER"
(crontab -l 2>/dev/null | grep -v "run_daily_german"; echo "$CRON_LINE") | crontab -

echo "✓ Cron job ingesteld: elke dag om 09:00 stuur ik een mail naar Ruben@vansichen.be"
echo "✓ Logbestand: $SCRIPT_DIR/mail.log"
crontab -l | grep german
