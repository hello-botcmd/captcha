# Group Help Bot

Support-ticket bot with ephemeral messages, captcha (number + IP), owner panel,
report system, and English/Hindi i18n.

## Requirements

- Python 3.11+
- MongoDB 6+
- A Telegram bot (@BotFather)
- Three contexts: DM, ADMIN_GC, MAIN_GC

## Install

    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env    # fill in values

## Run

    python bot.py

For IP-mode captcha, WEB_BASE_URL must be publicly reachable (ngrok / VPS).

## Feature map

| Area | File |
|---|---|
| Main menu, language, help, channel, group | handlers/start.py |
| Tickets, my tickets, accept/reject, relay | handlers/tickets.py |
| Owner panel, admins, captcha toggle | handlers/owner.py |
| Captcha on join + number-only answer | handlers/captcha.py |
| /report in MAIN_GC | handlers/report.py |
| /adminlist /pending /stats /solved /ban /unban /del | handlers/admin_cmds.py |
| Admin replies in ADMIN_GC relayed to user | handlers/relay.py |
| Captcha web page | web/server.py |

## Commands

DM: /start /help /cancel
MAIN_GC: /report /ban /unban /del /adminlist /pending /stats
ADMIN_GC: /solved <tid> /pending /stats /adminlist
