import asyncio
import os
import random
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    LabeledPrice,
    PreCheckoutQuery
)
from google import genai
from aiohttp import web

BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
client = genai.Client(api_key=GEMINI_API_KEY)

SUBSCRIPTION_PRICE_STARS = 150

QUESTIONS = [
    "Part 1: Do you prefer spending time alone or with friends? Why?",
    "Part 1: What kind of music do you usually listen to when you are studying or working?",
    "Part 1: Are you a morning person or a night owl? Has this changed since you were a child?",
    "Part 1: Do you like reading paper books or e-books more? Why?",
    "Part 1: What is your favorite season of the year in your hometown, and what do you usually do then?",
    "Part 1: Do you think it is important to learn how to cook? Why or why not?",
    "Part 1: How often do you use public transportation, and do you like it?",
    "Part 1: What kind of apps do you use the most on your smartphone?",
    "Part 1: Did you enjoy science classes when you were in school?",
    "Part 1: Do you prefer watching movies at home or in a cinema?",
    "Part 2: Describe a book you have recently read. You should say: what kind of book it is, what it is about, and explain why you liked or disliked it.",
    "Part 2: Describe a skill that you learned when you were a child. You should say: what the skill was, who taught you, and explain why it was useful.",
    "Part 2: Describe a place you visited where the air was polluted. You should say: where the place is, when you visited it, and explain how you felt about it.",
    "Part 2: Describe a person who inspired you to do something interesting. You should say: who this person is, how you knew them, and what they inspired you to do.",
    "Part 2: Describe a piece of technology that you find difficult to use. You should say: what it is, when you got it, and explain why it is difficult to use.",
    "Part 2: Describe a time when you had to wait a long time for something. You should say: what you were waiting for, where you were, and explain how you felt.",
    "Part 2: Describe an ambition that you haven't achieved yet. You should say: what it is, why you want to achieve it, and what you need to do to make it happen.",
    "Part 2: Describe a historical building you have visited. You should say: where it is, what it looks like, and explain why you found it interesting.",
    "Part 2: Describe a goal you set for yourself and achieved. You should say: what the goal was, how you achieved it, and how you felt afterwards.",
    "Part 2: Describe a foreign country you would like to visit in the future. You should say: which country it is, what you know about it, and why you want to go there.",
    "Part 2: Describe an outdoor activity you did for the first time recently. You should say: what it was, who you did it with, and whether you enjoyed it.",
    "Part 2: Describe a rule at school or work that you agree or disagree with. You should say: what the rule is, why it exists, and explain your opinion about it.",
    "Part 2: Describe a time when someone gave you good advice. You should say: who gave it to you, what the situation was, and how it helped you.",
    "Part 2: Describe a website or app that helped you learn something new. You should say: what it is, how you found it, and what you learned from it.",
    "Part 2: Describe a crowded place you went to. You should say: where it was, when you went there, and why there were so many people.",
    "Part 3: How has artificial intelligence changed the way students learn today?",
    "Part 3: Do you think traditional libraries will disappear in the next twenty years? Why?",
    "Part 3: Why do some people prefer living in big cities despite the high cost of living and pollution?",
    "Part 3: Should governments spend more money on space exploration or on solving problems on Earth?",
    "Part 3: How does social media influence the way young people communicate in real life?"
]

user_attempts = {}
paid_users = set()

def get_next_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎲 Случайный вопрос из базы", callback_data="next_question")],
        [InlineKeyboardButton(text="✨ Придумать новый вопрос (ИИ)", callback_data="ai_question")]
    ])

def get_pay_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"⭐️ Купить безлимит ({SUBSCRIPTION_PRICE_STARS} Stars)",
            callback_data="buy_unlimited"
        )]
    ])

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    question = random.choice(QUESTIONS)
    await message.answer(
        "👋 Привет! Я твой ИИ-тренажер **IELTS Speaking**.\n\n"
        f"🎙 **Твоё задание:**\n_{question}_\n\n"
        "Запиши голосовое сообщение (от 15 секунд до 2 минут) с ответом на английском языке. "
        "У тебя есть **3 бесплатные проверки**!",
        parse_mode="Markdown",
        reply_markup=get_next_keyboard()
    )

@dp.callback_query(F.data == "next_question")
async def process_next_question(callback: types.CallbackQuery):
    question = random.choice(QUESTIONS)
    await callback.message.answer(
        f"🎙 **Новое задание:**\n_{question}_\n\n"
        "Жду твоё голосовое сообщение на английском!",
        parse_mode="Markdown",
        reply_markup=get_next_keyboard()
    )
    await callback.answer()
@dp.callback_query(F.data == "ai_question")
async def process_ai_question(callback: types.CallbackQuery):
    await callback.answer("Генерирую уникальный вопрос...")
    wait_msg = await callback.message.answer("✨ Придумываю свежий вопрос уровня IELTS...")
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=(
                "Generate ONE authentic, fresh IELTS Speaking cue card (Part 2) or discussion question (Part 3) in English. "
                "Output ONLY the question text without any intro, quotes, or translations. "
                "Make the topic interesting for high school and university students."
            )
        )
        await wait_msg.edit_text(
            f"🎙 **Уникальное задание от ИИ:**\n_{response.text.strip()}_\n\n"
            "Записывай голосовое сообщение на английском!",
            parse_mode="Markdown",
            reply_markup=get_next_keyboard()
        )
    except Exception:
        fallback_q = random.choice(QUESTIONS)
        await wait_msg.edit_text(
            f"🎙 **Новое задание:**\n_{fallback_q}_\n\n"
            "Записывай голосовое сообщение на английском!",
            parse_mode="Markdown",
            reply_markup=get_next_keyboard()
        )

@dp.callback_query(F.data == "buy_unlimited")
async def send_invoice(callback: types.CallbackQuery):
    await callback.message.answer_invoice(
        title="Безлимитный доступ к IELTS AI",
        description="Неограниченное количество проверок устной речи с разбором ошибок от ИИ.",
        payload="unlimited_access_sub",
        currency="XTR",
        prices=[LabeledPrice(label="Безлимитный доступ", amount=SUBSCRIPTION_PRICE_STARS)]
    )
    await callback.answer()

@dp.pre_checkout_query()
async def process_pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@dp.message(F.successful_payment)
async def process_successful_payment(message: types.Message):
    user_id = message.from_user.id
    paid_users.add(user_id)
    await message.answer(
        "🎉 **Оплата прошла успешно!**\n\n"
        "Теперь у тебя **безлимитный доступ** к тренажеру IELTS Speaking. "
        "Записывай голосовые сообщения без ограничений!",
        parse_mode="Markdown",
        reply_markup=get_next_keyboard()
    )

@dp.message(F.voice)
async def handle_voice(message: types.Message):
    user_id = message.from_user.id
    is_paid = user_id in paid_users
    attempts = user_attempts.get(user_id, 0)

    if not is_paid and attempts >= 3:
        await message.answer(
            "🔒 **Бесплатные попытки закончились!**\n\n"
            "Оформи безлимитный доступ прямо в боте, чтобы продолжить подготовку и поднять свой балл:",
            parse_mode="Markdown",
            reply_markup=get_pay_keyboard()
        )
        return

    wait_msg = await message.answer("⏳ Слушаю ответ и готовлю простой разбор...")

    file = await bot.get_file(message.voice.file_id)
    file_path = f"voice_{user_id}.ogg"
    await bot.download_file(file.file_path, file_path)

    try:
        uploaded_file = client.files.upload(file=file_path)
        prompt = (
            "Ты дружелюбный репетитор английского языка для подростков и студентов. "
            "Прослушай ответ ученика и объясни ошибки максимально простым, живым языком без сложных лингвистических терминов. "
            "Сделай ответ коротким, структурированным и удобным для чтения с телефона: "
            "1) Твой примерный балл (Band Score от 1.0 до 9.0). "
            "2) Что круто (1-2 предложения похвалы). "
            "3) Топ-3 ошибки: как сказал ученик -> как лучше сказать носителю, и почему (в 5-7 простых словах). "
            "4) Слово дня: 1 полезная английская фраза по теме."
        )

        models_to_try = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3-flash"]
        response = None
        last_error = None

        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[uploaded_file, prompt]
                )
                break
            except Exception as err:
                last_error = err
                await asyncio.sleep(1)

        if response is None:
            raise last_error

        if is_paid:
            status_text = "💎 Статус: **Безлимит (PRO)**"
        else:
            user_attempts[user_id] = attempts + 1
            left = 3 - user_attempts[user_id]
            status_text = f"📊 Осталось бесплатных проверок: **{left}**"

        await wait_msg.edit_text(
            f"{response.text}\n\n{status_text}",
            parse_mode="Markdown",
            reply_markup=get_next_keyboard()
        )
    except Exception as e:
        await wait_msg.edit_text(f"Серверы ИИ сейчас перегружены, попробуй через минуту. Ошибка: {e}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

async def handle_ping(request):
    return web.Response(text="Bot is alive!")

async def main():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

    await bot.delete_webhook(drop_pending_updates=True)
    print("Бот запущен 24/7!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
