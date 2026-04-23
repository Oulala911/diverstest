#!/usr/bin/env python3
"""
Dagelijkse Duitse woordenschat-mailer voor Ruben.
Stuurt elke dag 10 nieuwe Duitse woorden met Nederlandse vertaling.
Gebruik: python3 send_german_words.py
"""

import json
import smtplib
import os
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
WORDS_FILE = SCRIPT_DIR / "german_words.json"
RECIPIENT = "Ruben@vansichen.be"
WORDS_PER_DAY = 10


def load_words():
    with open(WORDS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_words(data):
    with open(WORDS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_todays_words(data):
    idx = data["last_sent_index"]
    words = data["words"]
    total = len(words)

    if idx >= total:
        idx = 0

    batch = words[idx: idx + WORDS_PER_DAY]
    new_idx = idx + WORDS_PER_DAY

    # Wrap around als we aan het einde zitten
    if len(batch) < WORDS_PER_DAY:
        batch += words[: WORDS_PER_DAY - len(batch)]
        new_idx = WORDS_PER_DAY - len(batch)

    return batch, new_idx


def build_html(words, day_number):
    rows = ""
    for i, w in enumerate(words, 1):
        bg = "#f9f9f9" if i % 2 == 0 else "#ffffff"
        rows += f"""
        <tr style="background-color: {bg};">
          <td style="padding: 10px 16px; font-size: 18px; font-weight: bold; color: #1a1a2e; width: 40%;">
            {w['de']}
          </td>
          <td style="padding: 10px 16px; font-size: 13px; color: #666; width: 15%; font-style: italic;">
            {w['type']}
          </td>
          <td style="padding: 10px 16px; font-size: 15px; color: #333; width: 45%;">
            {w['nl']}
          </td>
        </tr>"""

    today_str = date.today().strftime("%d %B %Y")

    return f"""<!DOCTYPE html>
<html lang="nl">
<head><meta charset="UTF-8"></head>
<body style="font-family: Georgia, serif; background-color: #f4f4f4; margin: 0; padding: 20px;">
  <div style="max-width: 640px; margin: 0 auto; background: #fff;
              border-radius: 8px; overflow: hidden;
              box-shadow: 0 2px 8px rgba(0,0,0,0.1);">

    <!-- Header -->
    <div style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                padding: 28px 32px;">
      <div style="font-size: 28px; margin-bottom: 4px;">🇩🇪</div>
      <h1 style="color: #ffffff; margin: 0; font-size: 22px; font-weight: normal;">
        10 nieuwe Duitse woorden
      </h1>
      <p style="color: #aab4c8; margin: 6px 0 0 0; font-size: 14px;">
        {today_str} &nbsp;·&nbsp; Dag {day_number}
      </p>
    </div>

    <!-- Woordentabel -->
    <div style="padding: 24px 0;">
      <table style="width: 100%; border-collapse: collapse;">
        <thead>
          <tr style="background-color: #eef0f4;">
            <th style="padding: 8px 16px; text-align: left; font-size: 12px;
                       color: #888; text-transform: uppercase; letter-spacing: 1px;">
              Duits
            </th>
            <th style="padding: 8px 16px; text-align: left; font-size: 12px;
                       color: #888; text-transform: uppercase; letter-spacing: 1px;">
              Woordsoort
            </th>
            <th style="padding: 8px 16px; text-align: left; font-size: 12px;
                       color: #888; text-transform: uppercase; letter-spacing: 1px;">
              Nederlands
            </th>
          </tr>
        </thead>
        <tbody>{rows}
        </tbody>
      </table>
    </div>

    <!-- Footer -->
    <div style="background-color: #f7f8fa; padding: 20px 32px;
                border-top: 1px solid #e8e8e8; text-align: center;">
      <p style="margin: 0; color: #555; font-size: 15px;">
        Groeten van <strong>Quentin</strong> en <strong>Claude</strong> 🤝
      </p>
      <p style="margin: 8px 0 0 0; color: #aaa; font-size: 12px;">
        Elke dag 10 nieuwe woorden — viel Erfolg!
      </p>
    </div>
  </div>
</body>
</html>"""


def build_plain(words):
    lines = [f"10 nieuwe Duitse woorden — {date.today().strftime('%d %B %Y')}", "=" * 50, ""]
    for i, w in enumerate(words, 1):
        lines.append(f"{i:2}. {w['de']}  ({w['type']})")
        lines.append(f"    → {w['nl']}")
        lines.append("")
    lines += ["", "Groeten van Quentin en Claude"]
    return "\n".join(lines)


def send_email(words, day_number):
    gmail_user = os.environ.get("GMAIL_USER")
    gmail_password = os.environ.get("GMAIL_APP_PASSWORD")

    if not gmail_user or not gmail_password:
        print("FOUT: Stel GMAIL_USER en GMAIL_APP_PASSWORD in als omgevingsvariabelen.")
        print("  export GMAIL_USER='jouwemail@gmail.com'")
        print("  export GMAIL_APP_PASSWORD='xxxx xxxx xxxx xxxx'")
        sys.exit(1)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🇩🇪 10 nieuwe Duitse woorden — dag {day_number}"
    msg["From"] = gmail_user
    msg["To"] = RECIPIENT

    msg.attach(MIMEText(build_plain(words), "plain", "utf-8"))
    msg.attach(MIMEText(build_html(words, day_number), "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(gmail_user, gmail_password)
        server.sendmail(gmail_user, RECIPIENT, msg.as_string())

    print(f"✓ E-mail verstuurd naar {RECIPIENT} (dag {day_number})")


def main():
    data = load_words()
    words, new_idx = get_todays_words(data)
    day_number = (data["last_sent_index"] // WORDS_PER_DAY) + 1

    send_email(words, day_number)

    data["last_sent_index"] = new_idx
    save_words(data)


if __name__ == "__main__":
    main()
