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

1. **Create a bot** — chat with [@BotFather](https://t.me/BotFather) on Telegram, send `/newbot`, follow the steps, and copy the bot token.
2. **Clone and install:**

```bash
git clone https://github.com/musyarraf/bot-jadwal-sholat.git
cd bot-jadwal-sholat
pip install -r requirements.txt
```

3. **Configure** — copy `.env.example` to `.env` and paste your token:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

4. **Run:**

```bash
python bot.py
```

Then open your bot in Telegram and send `/start`.

> ⚠️ Keep your bot token secret — never commit your real `.env` file. The included `.gitignore` already excludes it.

## Tech Stack

- Python
- [python-telegram-bot](https://python-telegram-bot.org/)
- [Aladhan API](https://aladhan.com/prayer-times-api) — prayer-times data (Kemenag calculation method)
- Requests · python-dotenv

## Author

**M. Fais Musyarraf** — Information Technology, UIN Ar-Raniry Banda Aceh

## License

[MIT](LICENSE)
