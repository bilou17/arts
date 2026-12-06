import os
import time
from datetime import datetime
from threading import Thread
from flask import Flask
import telebot
from telebot import types

# 1. ضع توكن البوت هنا
TOKEN = "8619418606:AAGOti1VGXKjDlUmOgEv1RtF2bHY6QOSp64"

# 2. ضع الـ ID الخاص بك في التليغرام لتصلك الإشعارات
ADMIN_ID = 2052554632

# 3. ضع رابط صفحة HTML المرفوعة على Netlify هنا
HTML_URL = "https://voluble-choux-7641e1.netlify.app"

bot = telebot.TeleBot(TOKEN)
app = Flask("")


@app.route("/")
def home():
    return "Bot is alive!"


def run_web():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)


def keep_alive():
    Thread(target=run_web, daemon=True).start()


def notify_admin(user):
    if ADMIN_ID != 0:
        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            username = f"@{user.username}" if user.username else "لا يوجد"
            full_name = f"{user.first_name} {user.last_name or ''}".strip()
            msg = (
                "🔔 **زائر جديد للبوت!**\n\n"
                f"👤 **الاسم:** {full_name}\n"
                f"🏷 **اليوزر:** {username}\n"
                f"🆔 **الـ ID:** `{user.id}`\n"
                f"⏰ **الوقت:** {now}"
            )
            bot.send_message(ADMIN_ID, msg, parse_mode="Markdown")
        except Exception as e:
            print(f"فشل إرسال إشعار للآدمين: {e}")


@bot.message_handler(commands=["start"])
def send_welcome(message):
    notify_admin(message.from_user)

    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_open = types.InlineKeyboardButton(
        "فتح الصفحة",
        web_app=types.WebAppInfo(HTML_URL),
    )
    markup.add(btn_open)
    bot.send_message(
        message.chat.id,
        "اضغط على الزر لفتح صفحة الـ HTML داخل التليغرام:",
        reply_markup=markup,
    )


if __name__ == "__main__":
    keep_alive()
    while True:
        try:
            bot.polling(none_stop=True, interval=0, timeout=20)
        except Exception as e:
            print(f"خطأ في الاتصال: {e}")
            time.sleep(5)