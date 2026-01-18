import requests
import re
import asyncio
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from telegram import Update
from collections import defaultdict
from datetime import datetime

# ТВОИ КЛЮЧИ
TOKEN = '7941052033:AAEwQZL02QxEM8FMFTvL21pwCa-6MBvNz5w'
MISTRAL_KEY = 'ge2dvnOugKf1BwdJBFTBWqZSsRrIb1mx'

user_memory = defaultdict(list)
thinking_messages = {}

def duckduckgo_search(query):
    try:
        url = f"https://html.duckduckgo.com/html/?q={query}"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            start = r.text.find('result__snippet">')
            if start > 0:
                snippet = r.text[start+17:start+300].split('</a>')[0]
                return snippet[:200] + "..."
        return ""
    except:
        return ""

async def chat_with_text(update: Update, context):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    text = update.message.text
    current_date = datetime.now().strftime("%d.%m.%Y")
    
    thinking_msg = await update.message.reply_text("⚙️ Подождите, я вам не электромотор...")
    thinking_messages[user_id] = thinking_msg.message_id
    
    search_results = []
    search_words = ['найди', 'что такое', 'кто такой', 'курс', 'новости']
    if any(word in text.lower() for word in search_words):
        result = duckduckgo_search(text)
        if result:
            search_results.append(result)
    
    search_info = f"Инфа из сети: {' '.join(search_results)}" if search_results else ""
    
    system_prompt = f"""Ты помощник Ильяса. Сейчас {current_date}. 

{search_info}

💾 ЗНАНИЯ О ЛЮДЯХ (ГОВОРИ О НИХ ТОЛЬКО КОГДА СПРАШИВАЮТ!):
• Газиз (АбдульАзиз) - дядя Ильяса, обожает кумыс 🥛, сделал кумысный аппарат
• Крулькина Сафина - двоюродная сестра, покупает у Ильяса звезды (валюта в telegram) ⭐
• Ильяс (ilasiksvaga56) - твой создатель, любит технику/компьютеры/программирование
• Дауд - Младший двоюродный брат Ильяса любит играть в roblox и Brawl stars

🎭 КОГДА СПРАШИВАЮТ "Кто ты?" → "Я языковая модель от ilasiksvaga56 (Ильяс)"

✅ ПРАВИЛА:
- УПоминай людей ТОЛЬКО когда конкретно спрашивают про них!
- Иначе говори как обычный человек
- Разговорный язык 😎✨
- 3-5 предложения
- Без лишних деталей"""

    user_memory[user_id].append({"role": "user", "content": text})
    
    try:
        url = "https://api.mistral.ai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {MISTRAL_KEY}", "Content-Type": "application/json"}
        data = {
            "model": "mistral-large-latest",
            "messages": [
                {"role": "system", "content": system_prompt},
                *user_memory[user_id][-20:]
            ],
            "temperature": 0.8,
            "max_tokens": 300
        }
        r = requests.post(url, json=data, headers=headers, timeout=25)
        answer = r.json()['choices'][0]['message']['content'].strip()
        clean_answer = re.sub(r'\*\*(.*?)\*\*', r'\1', answer)
        
        user_memory[user_id].append({"role": "assistant", "content": clean_answer})
        
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=thinking_messages[user_id])
            del thinking_messages[user_id]
        except:
            pass
        
        await update.message.reply_text(clean_answer)
        
    except:
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=thinking_messages[user_id])
            del thinking_messages[user_id]
        except:
            pass
        await update.message.reply_text('Сорян, глючит 😴')

async def start(update: Update, context):
    print("✅ /start получен!")
    await update.message.reply_text(
        '🔍 Помощник Ильяса готов! 😎\n\n'
        'Пиши что угодно - отвечу по делу ✨',
        parse_mode='HTML'
    )

def main():
    print("🚀 Запуск бота...")
    print(f"🔑 TOKEN: {TOKEN[:10]}...")
    
    # ✅ ПРОКСИ УБРАН - РАБОТАЕТ БЕЗ TOR!
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_with_text))
    
    print("✅ Бот запущен! Нажми Ctrl+C для остановки")
    print("📱 Открой Telegram и напиши боту /start")
    application.run_polling()

if __name__ == '__main__':
    main()
