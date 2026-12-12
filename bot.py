#!/usr/bin/env python3
"""
Bot Jadwal Sholat
=================

A Telegram bot that shows daily prayer times (jadwal sholat) for cities
in Indonesia, using the Kementerian Agama Republik Indonesia (Kemenag)
calculation method via the Aladhan API.

Features:
    /start              Welcome message
    /jadwal [kota]      Today's prayer times (default: your saved city)
    /besok  [kota]      Tomorrow's prayer times
    /kota   <nama kota> Set your default city
    /ingat              Turn prayer-time reminders on/off
    /bantuan            Help

Author : M. Fais Musyarraf
License: MIT

Setup:
    1. Create a bot with @BotFather on Telegram and copy its token.
    2. Put the token in a `.env` file:  TELEGRAM_BOT_TOKEN=xxxx
    3. pip install -r requirements.txt
    4. python bot.py
"""

from __future__ import annotations

import json
import logging
import os
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #

ALADHAN_API = "https://api.aladhan.com/v1"
# Aladhan calculation method 20 = Kementerian Agama Republik Indonesia.
CALC_METHOD = 20
DEFAULT_CITY = "Banda Aceh"
COUNTRY = "Indonesia"
# Prayer times are compared against Western Indonesia Time (WIB).
TIMEZONE = ZoneInfo("Asia/Jakarta")

# Display order and Indonesian names for the five daily prayers (+ extras).
PRAYERS = [
    ("Imsak", "Imsak"),
    ("Fajr", "Subuh"),
    ("Sunrise", "Terbit"),
    ("Dhuhr", "Dzuhur"),
    ("Asr", "Ashar"),
    ("Maghrib", "Maghrib"),
    ("Isha", "Isya"),
]
MAIN_PRAYERS = {"Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"}

# Per-user settings (default city + reminder opt-in), saved to a JSON file.
SETTINGS_FILE = Path("user_settings.json")


def load_settings() -> dict:
    if SETTINGS_FILE.exists():
        try:
            return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            logger.warning("Could not read %s, starting fresh.", SETTINGS_FILE)
    return {}


def save_settings(settings: dict) -> None:
    SETTINGS_FILE.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8"
    )


# --------------------------------------------------------------------------- #
# Prayer-times API
# --------------------------------------------------------------------------- #


def fetch_timings(city: str, on_date: date) -> dict:
    """Fetch prayer timings for a city on a given date from Aladhan."""
    stamp = on_date.strftime("%d-%m-%Y")
    response = requests.get(
        f"{ALADHAN_API}/timingsByCity/{stamp}",
        params={"city": city, "country": COUNTRY, "method": CALC_METHOD},
        timeout=15,
    )
    response.raise_for_status()
    payload = response.json()
    if payload.get("code") != 200:
        raise RuntimeError(f"Aladhan API error: {payload.get('status')}")
    return payload["data"]


def _parse_hhmm(value: str) -> time:
    """Parse an 'HH:MM' string (ignoring any trailing timezone label)."""
    hh, mm = value.strip()[:5].split(":")
    return time(int(hh), int(mm))


def next_prayer(timings: dict, now: datetime) -> tuple[str, datetime] | None:
    """Return (Indonesian name, datetime) of the next main prayer today."""
    for key, label in PRAYERS:
        if key not in MAIN_PRAYERS:
            continue
        at = datetime.combine(now.date(), _parse_hhmm(timings[key]), TIMEZONE)
        if at > now:
            return label, at
    return None


def format_schedule(city: str, data: dict, *, is_today: bool) -> str:
    timings = data["timings"]
    hijri = data["date"]["hijri"]
    gregorian = data["date"]["gregorian"]

    title = "Jadwal Sholat Hari Ini" if is_today else "Jadwal Sholat Besok"
    lines = [
        f"🕌 *{title}*",
        f"📍 {city.title()}, Indonesia",
        f"🗓️ {gregorian['weekday']['en']}, {gregorian['date']} "
        f"({hijri['day']} {hijri['month']['en']} {hijri['year']} H)",
        "",
    ]
    for key, label in PRAYERS:
        marker = "🕐" if key in MAIN_PRAYERS else "🌅"
        lines.append(f"{marker} *{label}* — {_parse_hhmm(timings[key]):%H:%M}")

    if is_today:
        now = datetime.now(TIMEZONE)
        upcoming = next_prayer(timings, now)
        lines.append("")
        if upcoming:
            label, at = upcoming
            delta = at - now
            hours, minutes = divmod(int(delta.total_seconds()) // 60, 60)
            lines.append(
                f"⏳ Sholat berikutnya: *{label}* pukul {at:%H:%M} "
                f"({hours} jam {minutes} menit lagi)"
            )
        else:
            lines.append("🌙 Semua sholat hari ini sudah lewat. "
                         "Ketik /besok untuk jadwal besok.")

    lines.append("")
    lines.append("_Metode: Kementerian Agama RI · Sumber: Aladhan API_")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Bot handlers
# --------------------------------------------------------------------------- #


def user_city(context: ContextTypes.DEFAULT_TYPE, user_id: int) -> str:
    settings = context.application.bot_data["settings"]
    return settings.get(str(user_id), {}).get("city", DEFAULT_CITY)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    name = update.effective_user.first_name
    await update.message.reply_text(
        f"Assalamu'alaikum, {name}! 🕌\n\n"
        "Aku bot jadwal sholat. Aku bisa menunjukkan jadwal sholat "
        "harian untuk kota-kota di Indonesia dengan metode "
        "Kementerian Agama RI.\n\n"
        "Perintah yang bisa kamu pakai:\n"
        "/jadwal — jadwal sholat hari ini\n"
        "/jadwal <kota> — jadwal kota lain, mis. /jadwal Medan\n"
        "/besok — jadwal sholat besok\n"
        "/kota <nama kota> — atur kota defaultmu\n"
        "/ingat — nyalakan/matikan pengingat waktu sholat\n"
        "/bantuan — bantuan",
    )


async def bantuan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await start(update, context)


async def _send_schedule(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    *,
    day_offset: int,
) -> None:
    city = " ".join(context.args).strip() or user_city(
        context, update.effective_user.id
    )
    target_date = datetime.now(TIMEZONE).date() + timedelta(days=day_offset)
    try:
        data = fetch_timings(city, target_date)
    except (requests.RequestException, RuntimeError, KeyError) as exc:
        logger.warning("Failed to fetch timings for %s: %s", city, exc)
        await update.message.reply_text(
            f"Maaf, jadwal untuk kota \"{city}\" tidak bisa diambil. "
            "Coba periksa ejaan nama kotanya, ya."
        )
        return
    await update.message.reply_text(
        format_schedule(city, data, is_today=(day_offset == 0)),
        parse_mode=ParseMode.MARKDOWN,
    )


async def jadwal(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _send_schedule(update, context, day_offset=0)


async def besok(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _send_schedule(update, context, day_offset=1)


async def kota(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    city = " ".join(context.args).strip()
    if not city:
        current = user_city(context, update.effective_user.id)
        await update.message.reply_text(
            f"Kota defaultmu sekarang: *{current.title()}*.\n"
            "Untuk mengganti, ketik misalnya: /kota Jakarta",
            parse_mode=ParseMode.MARKDOWN,
        )
        return
    settings = context.application.bot_data["settings"]
    entry = settings.setdefault(str(update.effective_user.id), {})
    entry["city"] = city.title()
    save_settings(settings)
    await update.message.reply_text(
        f"Siap! Kota defaultmu sekarang *{city.title()}*. "
        "Ketik /jadwal untuk melihat jadwalnya.",
        parse_mode=ParseMode.MARKDOWN,
    )


async def ingat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings = context.application.bot_data["settings"]
    entry = settings.setdefault(str(update.effective_user.id), {})
    entry["reminders"] = not entry.get("reminders", False)
    entry.setdefault("city", DEFAULT_CITY)
    save_settings(settings)
    if entry["reminders"]:
        await update.message.reply_text(
            f"🔔 Pengingat waktu sholat *dinyalakan* untuk kota "
            f"*{entry['city'].title()}*. Aku akan mengingatkanmu "
            "setiap masuk waktu sholat.",
            parse_mode=ParseMode.MARKDOWN,
        )
    else:
        await update.message.reply_text(
            "🔕 Pengingat waktu sholat *dimatikan*.",
            parse_mode=ParseMode.MARKDOWN,
        )


async def reminder_job(context: ContextTypes.DEFAULT_TYPE) -> None:
    """Runs every minute; notifies opted-in users at prayer time."""
    settings = context.application.bot_data["settings"]
    subscribers = {
        uid: cfg for uid, cfg in settings.items() if cfg.get("reminders")
    }
    if not subscribers:
        return

    now = datetime.now(TIMEZONE).replace(second=0, microsecond=0)
    # Cache timings per city so each city is fetched once per minute.
    cache: dict[str, dict] = {}
    for uid, cfg in subscribers.items():
        city = cfg.get("city", DEFAULT_CITY)
        if city not in cache:
            try:
                cache[city] = fetch_timings(city, now.date())["timings"]
            except (requests.RequestException, RuntimeError, KeyError):
                continue
        timings = cache[city]
        for key, label in PRAYERS:
            if key not in MAIN_PRAYERS:
                continue
            if _parse_hhmm(timings[key]) == now.time():
                await context.bot.send_message(
                    chat_id=int(uid),
                    text=(
                        f"🕌 Sudah masuk waktu sholat *{label}* "
                        f"untuk {city.title()} ({now:%H:%M} WIB). "
                        "Selamat menunaikan ibadah sholat."
                    ),
                    parse_mode=ParseMode.MARKDOWN,
                )


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    if not token:
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN is not set. Create a bot with @BotFather, "
            "then put its token in a .env file (see .env.example)."
        )

    app = Application.builder().token(token).build()
    app.bot_data["settings"] = load_settings()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bantuan", bantuan))
    app.add_handler(CommandHandler("jadwal", jadwal))
    app.add_handler(CommandHandler("besok", besok))
    app.add_handler(CommandHandler("kota", kota))
    app.add_handler(CommandHandler("ingat", ingat))

    if app.job_queue is not None:
        app.job_queue.run_repeating(reminder_job, interval=60, first=10)

    logger.info("Bot jadwal sholat is running. Press Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()
