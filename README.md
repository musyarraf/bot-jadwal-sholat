# 🕌 Bot Jadwal Sholat

A Telegram bot that shows daily **prayer times (jadwal sholat)** for cities across Indonesia, using the **Kementerian Agama Republik Indonesia (Kemenag)** calculation method.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat-square&logo=python&logoColor=white)
![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?style=flat-square&logo=telegram&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

## Features

- 🕐 **Today's & tomorrow's schedule** — Imsak, Subuh, Terbit, Dzuhur, Ashar, Maghrib, and Isya
- 📍 **Any Indonesian city** — look up a city on the fly or save your default city
- ⏳ **Next-prayer countdown** — see which prayer is next and how long until it
- 🔔 **Prayer-time reminders** — opt in and get notified when each prayer time arrives
- 🗓️ **Hijri date** — shown alongside the Gregorian date
- 🇮🇩 **Kemenag method** — calculation follows Kementerian Agama RI standards

## Commands

| Command | Description |
| --- | --- |
| `/start` | Welcome message |
| `/jadwal` | Today's prayer times for your default city |
| `/jadwal <kota>` | Today's prayer times for another city, e.g. `/jadwal Medan` |
| `/besok` | Tomorrow's prayer times |
| `/kota <nama kota>` | Set your default city |
| `/ingat` | Turn prayer-time reminders on/off |
| `/bantuan` | Help |

## How to Run Your Own

Follow these steps to run your own copy of this bot. It takes about 10 minutes.

### Step 1 — Create your bot on Telegram

1. Open Telegram and search for **@BotFather** (the official bot for creating bots).
2. Start a chat and send the command `/newbot`.
3. BotFather will ask for a **display name** — this is what users see, for example `Jadwal Sholat Aceh`.
4. Next, choose a **username** for your bot. It must be unique and end with `bot`, for example `jadwal_sholat_aceh_bot`.
5. BotFather replies with a **token** that looks like `123456789:AAE...`. Copy it and keep it secret — anyone with this token can control your bot.

### Step 2 — Install Python

1. Check whether Python is already installed by opening a terminal (Command Prompt on Windows) and running:

```bash
python --version
```

2. If you see a version number (3.9 or newer), you are ready. If not, download Python from [python.org](https://www.python.org/downloads/) and install it. On Windows, tick **"Add python.exe to PATH"** during installation.

### Step 3 — Download the code

Option A — with Git:

```bash
git clone https://github.com/musyarraf/bot-jadwal-sholat.git
cd bot-jadwal-sholat
```

Option B — without Git: on this repository page, click the green **Code** button → **Download ZIP**, then extract the ZIP file and open a terminal inside the extracted folder.

### Step 4 — Install the dependencies

```bash
python -m pip install -r requirements.txt
```

This installs `python-telegram-bot`, `requests`, and `python-dotenv`.

### Step 5 — Add your bot token

1. In the project folder, copy the file `.env.example` and rename the copy to `.env`.
   - On Windows, if you cannot see file extensions, enable them first: File Explorer → **View** → tick **File name extensions**.
2. Open `.env` with a text editor (Notepad is fine) and replace the placeholder with your real token from Step 1:

```env
TELEGRAM_BOT_TOKEN=123456789:AAE_your_real_token_here
```

3. Save the file. Never share this token or upload the `.env` file anywhere — the included `.gitignore` already prevents it from being committed to Git.

### Step 6 — Run the bot

```bash
python bot.py
```

If everything is correct, the terminal shows:

```
Bot jadwal sholat is running. Press Ctrl+C to stop.
```

Keep this terminal window open — the bot only works while the program is running. Press `Ctrl+C` to stop it.

### Step 7 — Try it in Telegram

1. Open Telegram and search for your bot's username (the one ending in `bot` from Step 1).
2. Send `/start` — the bot replies with a welcome message.
3. Send `/jadwal` to see today's prayer times for Banda Aceh.
4. Try `/jadwal Medan`, `/besok`, `/kota Jakarta`, and `/ingat` to turn on prayer-time reminders.

### Troubleshooting

| Problem | Likely cause & fix |
| --- | --- |
| `TELEGRAM_BOT_TOKEN is not set` | The `.env` file is missing or named incorrectly (e.g. `.env.txt`). Make sure it is exactly `.env` and sits next to `bot.py`. |
| `ModuleNotFoundError: No module named 'telegram'` | Dependencies are not installed. Run Step 4 again in the project folder. |
| Bot does not reply | The program is not running, or the token is wrong. Check the terminal for errors and verify the token in `.env` matches the one from BotFather. |
| `pip` is blocked or not recognized | Use `python -m pip install -r requirements.txt` instead of plain `pip`. |

### Keeping the bot online 24/7

Running `python bot.py` on your own computer works only while the computer and terminal stay on. To keep the bot online all the time, deploy it to a small cloud server (VPS) or a platform that supports long-running Python processes, set the `TELEGRAM_BOT_TOKEN` environment variable there, and run the same `python bot.py` command.

## Tech Stack

- Python
- [python-telegram-bot](https://python-telegram-bot.org/)
- [Aladhan API](https://aladhan.com/prayer-times-api) — prayer-times data (Kemenag calculation method)
- Requests · python-dotenv

## Author

**M. Fais Musyarraf** — Information Technology, UIN Ar-Raniry Banda Aceh

## License

[MIT](LICENSE)
