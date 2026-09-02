import telebot
import requests
import json
from datetime import date
import os

# ===== НАСТРОЙ ЗДЕСЬ =====
API_KEY = "sk-cduX9UbA3kV92Y0ecbbtL8TpoIRQZevma5bQZVVPWdVtv0Kx"
BOT_TOKEN = "8577885063:AAGz_CV2IOcuux28LHRwbzLt9MszuRI2uzw"
# =========================

bot = telebot.TeleBot(BOT_TOKEN)

# ===== МОДЕЛИ И ИХ ЛИМИТЫ =====
MODELS = {
    "1": {"name": "GPT-4o-mini", "id": "gpt-4o-mini", "limit": 100},
    "2": {"name": "GPT-4o", "id": "gpt-4o", "limit": 40},
    "3": {"name": "GPT-5", "id": "gpt-5", "limit": 10},
    "4": {"name": "Claude Sonnet 4.5", "id": "claude-sonnet-4-5", "limit": 30},
    "5": {"name": "Claude Opus 4.8", "id": "claude-opus-4-8", "limit": 15},
    "6": {"name": "DeepSeek V4", "id": "deepseek-v4-flash", "limit": 80},
    "7": {"name": "Gemini 2.5 Flash", "id": "gemini-2.5-flash", "limit": 50},
}

user_models = {}
user_history = {}
user_requests = {}

def get_user_model(user_id):
    return user_models.get(user_id, "gpt-4o-mini")

def set_user_model(user_id, model_id):
    user_models[user_id] = model_id

def get_model_limit(user_id):
    model_id = get_user_model(user_id)
    for key, model in MODELS.items():
        if model["id"] == model_id:
            return model["limit"]
    return 20

def can_send_message(user_id):
    today = date.today()
    if user_id not in user_requests:
        user_requests[user_id] = {"date": today, "count": 0}
    if user_requests[user_id]["date"] != today:
        user_requests[user_id] = {"date": today, "count": 0}
    limit = get_model_limit(user_id)
    if user_requests[user_id]["count"] >= limit:
        return False
    user_requests[user_id]["count"] += 1
    return True

def get_history(user_id):
    if user_id not in user_history:
        user_history[user_id] = []
    return user_history[user_id]

def add_to_history(user_id, role, text):
    history = get_history(user_id)
    history.append({"role": role, "content": text})
    if len(history) > 10:
        history.pop(0)

def transcribe_voice(file_id):
    try:
        file_info = bot.get_file(file_id)
        file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_info.file_path}"
        audio = requests.get(file_url)
        if audio.status_code != 200:
            return None
        
        url = "https://api.chatanywhere.tech/v1/audio/transcriptions"
        headers = {"Authorization": f"Bearer {API_KEY}"}
        files = {"file": ("voice.ogg", audio.content, "audio/ogg")}
        data = {"model": "whisper-1", "language": "ru"}
        
        response = requests.post(url, headers=headers, files=files, data=data, timeout=30)
        if response.status_code == 200:
            return response.json().get("text", "")
        return None
    except Exception:
        return None

@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = (
        "🤖 *Добро пожаловать в AI-помощник от SmartBot\\!*\n\n"
        "Я — мощный ИИ с доступом к GPT\\-5, Claude Opus и DeepSeek.\n"
        "Выбирай модель через `/model` и задавай любые вопросы.\n\n"
        "📖 *Команды:*\n"
        "/model — выбрать модель ИИ\n"
        "/help — справка по боту\n"
        "/info — информация о боте\n\n"
        "💡 Платишь раз — пользуешься всегда."
    )
    bot.send_message(message.chat.id, welcome_text, parse_mode="MarkdownV2")

@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = (
        "📖 *Как пользоваться ботом:*\n\n"
        "/start — главное меню\n"
        "/model — выбрать модель ИИ\n"
        "/help — эта справка\n"
        "/info — информация о боте\n\n"
        "Просто напиши любой вопрос — я отвечу.\n"
        "Также можно отправить голосовое сообщение — я распознаю его."
    )
    bot.send_message(message.chat.id, help_text, parse_mode="MarkdownV2")

@bot.message_handler(commands=['info'])
def send_info(message):
    info_text = (
        "ℹ️ *О боте:*\n\n"
        "Этот бот создан для удобной работы с ИИ.\n"
        "Доступ к нему приобретается навсегда.\n\n"
        "👨‍💻 Разработчик: @NeUstaI\n"
        "📩 По вопросам: @NeUstaI\n\n"
        "📌 *Какая модель для чего подходит:*\n"
        "• *GPT-4o-mini* — быстрые и простые ответы, экономия\n"
        "• *GPT-4o* — тексты + картинки, универсальная\n"
        "• *GPT-5* — самые сложные задачи, логика, аналитика\n"
        "• *Claude Sonnet* — баланс скорости и качества\n"
        "• *Claude Opus* — 🔥 код, математика, глубокий анализ\n"
        "• *DeepSeek* — быстро и дёшево, массовые запросы\n"
        "• *Gemini* — от Google, отлична для креатива\n\n"
        "💡 *Совет:* для кода и сложных задач выбирай Claude Opus.\n"
        "Для быстрых ответов — GPT-4o-mini или DeepSeek."
    )
    bot.send_message(message.chat.id, info_text, parse_mode="MarkdownV2")

@bot.message_handler(commands=['model'])
def show_models(message):
    text = "🧠 *Выбери модель ИИ (лимит запросов в сутки):*\n\n"
    markup = telebot.types.InlineKeyboardMarkup()
    
    for key, model in MODELS.items():
        btn_text = f"{model['name']} — {model['limit']} запр./день"
        btn = telebot.types.InlineKeyboardButton(
            btn_text,
            callback_data=f"model_{model['id']}"
        )
        markup.add(btn)
    
    current_model = get_user_model(message.chat.id)
    for key, model in MODELS.items():
        if model["id"] == current_model:
            current_name = model["name"]
            break
    else:
        current_name = "не выбрана"
    
    text += f"📌 *Текущая модель:* {current_name}\n\n"
    text += "Нажми на кнопку, чтобы сменить модель."
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="MarkdownV2",
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("model_"))
def set_model_callback(call):
    model_id = call.data.split("_")[1]
    set_user_model(call.message.chat.id, model_id)
    for key, model in MODELS.items():
        if model["id"] == model_id:
            model_name = model["name"]
            limit = model["limit"]
            break
    bot.answer_callback_query(call.id, f"✅ Модель изменена на {model_name}")
    bot.edit_message_text(
        f"✅ Модель изменена на **{model_name}**.\n"
        f"Лимит: {limit} запросов в день.",
        call.message.chat.id,
        call.message.message_id,
        parse_mode="MarkdownV2"
    )

@bot.message_handler(content_types=['voice'])
def handle_voice(message):
    try:
        user_id = message.chat.id
        if not can_send_message(user_id):
            bot.reply_to(message, "⚠️ Ты исчерпал дневной лимит запросов для этой модели.")
            return
        
        bot.send_chat_action(user_id, 'typing')
        
        text = transcribe_voice(message.voice.file_id)
        if not text:
            bot.reply_to(message, "❌ Не удалось распознать голосовое сообщение.")
            return
        
        bot.reply_to(message, f"📝 *Распознано:*\n{text}\n\n⏳ Ожидай ответ...", parse_mode="Markdown")
        
        model = get_user_model(user_id)
        history = get_history(user_id)
        history.append({"role": "user", "content": text})
        
        url = "https://api.chatanywhere.tech/v1/chat/completions"
        headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
        data = {"model": model, "messages": history}
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            reply = response.json()["choices"][0]["message"]["content"]
            history.append({"role": "assistant", "content": reply})
            if len(history) > 10:
                history.pop(0)
            reply += "\n\n🤖 *Бот создан SmartBot*"
            if len(reply) > 4096:
                for i in range(0, len(reply), 4096):
                    bot.reply_to(message, reply[i:i+4096], parse_mode="Markdown")
            else:
                bot.reply_to(message, reply, parse_mode="Markdown")
        else:
            bot.reply_to(message, f"Ошибка API: {response.status_code}")
    except Exception as e:
        bot.reply_to(message, f"❌ Сбой: {str(e)[:200]}")

# ===== ГЛАВНОЕ ИСПРАВЛЕНИЕ =====
# Обработчик всех текстовых сообщений — теперь он НЕ перехватывает команды
@bot.message_handler(func=lambda message: True, content_types=['text'])
def handle_message(message):
    # ПРОВЕРКА: если сообщение начинается с "/" — это команда, игнорируем её
    if message.text.startswith('/'):
        return
    
    try:
        user_id = message.chat.id

        if len(message.text) > 2000:
            bot.reply_to(message, "❌ Запрос слишком длинный. Максимум 2000 символов.")
            return

        if not can_send_message(user_id):
            bot.reply_to(message, "⚠️ Ты исчерпал дневной лимит запросов для этой модели.")
            return

        model = get_user_model(user_id)
        history = get_history(user_id)
        history.append({"role": "user", "content": message.text})

        bot.send_chat_action(user_id, 'typing')
        
        url = "https://api.chatanywhere.tech/v1/chat/completions"
        headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
        data = {"model": model, "messages": history}
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            reply = response.json()["choices"][0]["message"]["content"]
            history.append({"role": "assistant", "content": reply})
            if len(history) > 10:
                history.pop(0)
            
            reply += "\n\n🤖 *Бот создан SmartBot*"
            if len(reply) > 4096:
                for i in range(0, len(reply), 4096):
                    bot.reply_to(message, reply[i:i+4096], parse_mode="Markdown")
            else:
                bot.reply_to(message, reply, parse_mode="Markdown")
        else:
            bot.reply_to(message, f"Ошибка API: {response.status_code}")
            
    except requests.exceptions.Timeout:
        bot.reply_to(message, "⏳ Превышено время ожидания. Попробуй ещё раз.")
    except Exception as e:
        bot.reply_to(message, f"❌ Сбой: {str(e)[:200]}")

print("🚀 Бот с расширенным функционалом запущен...")
bot.infinity_polling()
