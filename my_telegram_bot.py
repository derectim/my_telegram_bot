import os
import logging
import requests
from bs4 import BeautifulSoup
import openai
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Конфигурация API ключа OpenAI
openai.api_key = os.getenv('OPENAI_API_KEY')  # Убедитесь, что у вас установлена эта переменная окружения
client = openai.OpenAI()  # Создание клиента OpenAI

def fetch_article(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        article = soup.find('article')
        return article.text if article else "Статья не найдена"
    except requests.RequestException as e:
        logging.error(f"Ошибка при получении статьи: {str(e)}")
        return f"Ошибка при получении статьи: {str(e)}"

def rewrite_article(article_text):
    try:
        # Ограничиваем длину текста для обработки
        max_chars = 8000
        if len(article_text) > max_chars:
            article_text = article_text[:max_chars] + "..."

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Ты помощник, который переформулирует тексты, сохраняя смысл."},
                {"role": "user", "content": f"Переформулируй следующий текст:\n\n{article_text}"}
            ],
            max_tokens=1000,
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logging.error(f"Ошибка при рерайтинге статьи: {str(e)}")
        return f"Ошибка при рерайтинге статьи: {str(e)}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_message = (
        "👋 Привет! Я бот для рерайтинга статей.\n\n"
        "Используйте команду /send_article с URL статьи:\n"
        "/send_article https://example.com/article\n\n"
        "Если URL не указан, будет обработана статья по умолчанию."
    )
    await context.bot.send_message(chat_id=update.effective_chat.id, text=welcome_message)

async def send_rewritten_article(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Проверяем, передан ли URL в качестве аргумента команды
    if context.args and len(context.args) > 0:
        url = context.args[0]
    else:
        # URL по умолчанию
        url = 'https://colorflowers.ru/a-vy-uzhe-gotovy-k-8-marta/'

    logging.info(f"Handling /send_article command for URL: {url}")

    # Отправляем уведомление о начале обработки
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="⏳ Получаю статью и обрабатываю..."
    )

    original_article = fetch_article(url)

    if original_article.startswith("Ошибка"):
        await context.bot.send_message(chat_id=update.effective_chat.id, text=original_article)
        return

    rewritten_article = rewrite_article(original_article)

    # Разбиваем длинное сообщение на части (лимит Telegram - 4096 символов)
    max_length = 4000
    if len(rewritten_article) > max_length:
        parts = [rewritten_article[i:i+max_length] for i in range(0, len(rewritten_article), max_length)]
        for i, part in enumerate(parts, 1):
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=f"Часть {i}/{len(parts)}:\n\n{part}"
            )
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text=rewritten_article)

def main():
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        logging.error("Токен не установлен. Проверьте переменную окружения TELEGRAM_BOT_TOKEN.")
        return
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("send_article", send_rewritten_article))
    application.run_polling()

if __name__ == '__main__':
    main()
