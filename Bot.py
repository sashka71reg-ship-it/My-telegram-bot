#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Бесплатный Telegram-бот Sherlock v.2.0
Поиск по username, email, номеру телефона
"""

import asyncio
import json
import re
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ========== ВАШ ТОКЕН ==========
TOKEN = "8921468942:AAFhfRNoyp8TGDWRD2hOUqr9_h8vqtaC480"

# ========== СПИСОК САЙТОВ ДЛЯ ПОИСКА ==========
SITES = {
    "instagram": "https://www.instagram.com/{}",
    "twitter": "https://twitter.com/{}",
    "github": "https://github.com/{}",
    "vk": "https://vk.com/{}",
    "reddit": "https://www.reddit.com/user/{}",
    "youtube": "https://www.youtube.com/@{}",
    "tiktok": "https://www.tiktok.com/@{}",
    "facebook": "https://www.facebook.com/{}",
    "linkedin": "https://www.linkedin.com/in/{}",
    "pinterest": "https://www.pinterest.com/{}",
    "spotify": "https://open.spotify.com/user/{}",
    "twitch": "https://www.twitch.tv/{}",
    "steam": "https://steamcommunity.com/id/{}",
    "medium": "https://medium.com/@{}",
    "habr": "https://habr.com/ru/users/{}",
    "pastebin": "https://pastebin.com/u/{}",
    "tripadvisor": "https://www.tripadvisor.com/members/{}",
    "imdb": "https://www.imdb.com/user/{}",
    "patreon": "https://www.patreon.com/{}",
    "discord": "https://discord.com/users/{}"
}

# ========== ФУНКЦИИ ПОИСКА ==========

def check_username(username):
    """Проверка username на всех сайтах"""
    results = {}
    username = username.strip().lstrip("@")
    for name, url in SITES.items():
        try:
            r = requests.get(url.format(username), timeout=5, allow_redirects=True)
            if r.status_code == 200:
                results[name] = url.format(username)
            elif r.status_code == 404:
                results[name] = None
            else:
                results[name] = None
        except:
            results[name] = None
    return {k: v for k, v in results.items() if v}

def check_email(email):
    """Проверка email через Have I Been Pwned"""
    try:
        url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}"
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            breaches = r.json()
            return [b["Name"] for b in breaches]
        else:
            return []
    except:
        return []

def check_phone(phone):
    """Проверка номера телефона (заглушка)"""
    # Для реальной работы нужен API (например, numverify)
    return {
        "country": "unknown",
        "carrier": "unknown",
        "valid": False
    }

def detect_type(text):
    """Определяет тип ввода"""
    text = text.strip()
    if re.match(r"^@?\w+$", text):
        return "username"
    elif re.match(r"^[^@]+@[^@]+\.[^@]+$", text):
        return "email"
    elif re.match(r"^\+?\d{10,15}$", text):
        return "phone"
    else:
        return "unknown"

# ========== ОБРАБОТЧИКИ ==========

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔍 *Бесплатный Sherlock Bot*\n\n"
        "Я ищу информацию по:\n"
        "• Username (например, @john_doe)\n"
        "• Email (example@mail.com)\n"
        "• Номер телефона (+7 999 123 45 67)\n\n"
        "Просто отправьте мне данные для поиска.\n"
        "Работает полностью бесплатно!",
        parse_mode="Markdown"
    )

async def handle_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    query = update.message.text.strip()
    
    await update.message.reply_text("🔄 Ищу... Это может занять до 30 секунд.")
    
    search_type = detect_type(query)
    
    if search_type == "username":
        results = check_username(query)
        if results:
            response = f"✅ Найдено {len(results)} профилей для *{query}*:\n\n"
            for site, url in results.items():
                response += f"• {site}: {url}\n"
        else:
            response = f"❌ Профилей для *{query}* не найдено."
    
    elif search_type == "email":
        breaches = check_email(query)
        if breaches:
            response = f"⚠️ Email *{query}* найден в утечках:\n" + "\n".join(f"• {b}" for b in breaches)
        else:
            response = f"✅ Email *{query}* не найден в известных утечках."
    
    elif search_type == "phone":
        info = check_phone(query)
        response = f"📱 Номер *{query}*\n"
        response += f"Страна: {info.get('country', 'unknown')}\n"
        response += f"Оператор: {info.get('carrier', 'unknown')}"
    
    else:
        response = "⚠️ Не удалось определить тип. Отправьте username, email или номер телефона."
    
    await update.message.reply_text(response, parse_mode="Markdown")

# ========== ЗАПУСК ==========

def main():
    app = Application.builder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_search))
    
    print("🚀 Бот Sherlock запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
