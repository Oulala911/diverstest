#!/usr/bin/env python3
"""Daily German word email sender for Ruben."""

import json
import random
import smtplib
import os
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
WORDS_FILE = SCRIPT_DIR / "german_words.json"
RECIPIENT = "Ruben@vansichen.be"
SENDER = os.environ.get("GMAIL_SENDER", "")
APP_PASSWORD = os.environ.get("GMAIL_APP_PASSWORD", "")


def load_words():
    with open(WORDS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_words(data):
    with open(WORDS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def pick_todays_words(data):
    available = [w for w in data["words"] if w["de"] not in data["used"]]

    if len(available) < 10:
        # Reset used list when nearly exhausted
        data["used"] = []
        available = data["words"]

    selected = random.sample(available, 10)
    data["used"].extend(w["de"] for w in selected)
    return selected


def build_html(words):
    today = date.today().strftime("%d %B %Y")
    rows = ""
    for i, w in enumerate(words, 1):
        bg = "#f9f9f9" if i % 2 == 0 else "#ffffff"
        rows += f"""
        <tr style="background:{bg};">
          <td style="padding:10px 14px; font-size:17px; font-weight:bold; color:#2c3e50;">{i}. {w['de']}</td>
          <td style="padding:10px 14px; font-size:15px; color:#555;">{w['nl']}</td>
        </tr>"""

    return f"""
<!DOCTYPE html>
<html lang="nl">
<head><meta charset="UTF-8"></head>
<body style="font-family:Georgia,serif; background:#f0f4f8; margin:0; padding:20px;">
  <div style="max-width:620px; margin:auto; background:#fff; border-radius:10px;
              box-shadow:0 2px 8px rgba(0,0,0,0.1); overflow:hidden;">
    <div style="background:#2c3e50; color:#fff; padding:24px 30px;">
      <h1 style="margin:0; font-size:22px;">Duits Woord van de Dag</h1>
      <p style="margin:6px 0 0; font-size:14px; opacity:0.8;">{today}</p>
    </div>
    <div style="padding:24px 30px;">
      <p style="font-size:15px; color:#444;">
        Goeiemorgen Ruben! Hier zijn jouw <strong>10 nieuwe Duitse woorden</strong> voor vandaag:
      </p>
      <table style="width:100%; border-collapse:collapse; margin-top:12px;">
        <thead>
          <tr style="background:#2c3e50; color:#fff;">
            <th style="padding:10px 14px; text-align:left;">Duits</th>
            <th style="padding:10px 14px; text-align:left;">Nederlands</th>
          </tr>
        </thead>
        <tbody>{rows}
        </tbody>
      </table>
      <p style="margin-top:28px; font-size:14px; color:#888; font-style:italic;">
        Probeer vandaag minstens één van deze woorden te gebruiken!
      </p>
      <p style="margin-top:20px; font-size:15px; color:#333;">
        Groeten van Quentin en Claude
      </p>
    </div>
  </div>
</body>
</html>"""


def build_plain(words):
    today = date.today().strftime("%d %B %Y")
    lines = [f"Duits Woord van de Dag – {today}", "", "Goeiemorgen Ruben! Hier zijn jouw 10 nieuwe Duitse woorden:", ""]
    for i, w in enumerate(words, 1):
        lines.append(f"{i:>2}. {w['de']}")
        lines.append(f"    {w['nl']}")
        lines.append("")
    lines.append("Groeten van Quentin en Claude")
    return "\n".join(lines)


def send_email(words):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🇩🇪 10 nieuwe Duitse woorden – {date.today().strftime('%d/%m/%Y')}"
    msg["From"] = SENDER
    msg["To"] = RECIPIENT

    msg.attach(MIMEText(build_plain(words), "plain", "utf-8"))
    msg.attach(MIMEText(build_html(words), "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER, APP_PASSWORD)
        server.sendmail(SENDER, RECIPIENT, msg.as_string())
    print(f"Mail verzonden naar {RECIPIENT} met {len(words)} woorden.")


def main():
    data = load_words()
    words = pick_todays_words(data)
    send_email(words)
    save_words(data)


if __name__ == "__main__":
    main()
