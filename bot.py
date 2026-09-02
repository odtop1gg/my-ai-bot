import telebot
import requests

API_KEY = "sk-cduX9UbA3kV92Y0ecbbtL8TpoIRQZevma5bQZVVPWdVtv0Kx"
BOT_TOKEN = "8577885063:AAGz_CV2IOcuux28LHRwbzLt9MszuRI2uzw"  # Замени на свой новый токен

bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Я ИИ-помощник. Задай вопрос.")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    # Проверка: если сообщение от самого бота — игнорируем
    if message.from_user.id == bot.get_me().id:
        return

    try:
        bot.send_chat_action(message.chat.id, 'typing')
        url = "https://api.chatanywhere.tech/v1/chat/completions"
        headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
        data = {"model": "gpt-4o-mini", "messages": [{"role": "user", "content": message.text}]}
        response = requests.post(url, headers=headers, json=data, timeout=30)
        if response.status_code == 200:
            reply = response.json()["choices"][0]["message"]["content"]
            bot.reply_to(message, reply[:4096])
        else:
            bot.reply_to(message, f"Ошибка API: {response.status_code}")
    except Exception as e:
        bot.reply_to(message, f"Сбой: {str(e)[:200]}")

print("🚀 Бот запущен...")
bot.infinity_polling()
