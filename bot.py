import os
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# =========================
# НАСТРОЙКИ КВИЗА
# =========================

QUESTIONS = [
    {
        "text": "🏠 Вы приехали с Хазяевами в новый город. Что делаешь первым?",
        "answers": [
            ("🔥 Иду искать приключения", {"Кореш": 3, "Данила Горилла": 2}),
            ("💰 Смотрю, где можно что-нибудь замутить", {"Куертов": 3, "Парадеевич": 2}),
            ("👑 Собираю всех и решаю, чем занимаемся", {"Парадеевич": 3}),
            ("🍻 Ищу место, где будет максимальный угар", {"Плохой Парень": 3, "Frame Tamer": 2}),
            ("🧠 Сначала осматриваюсь и анализирую ситуацию", {"Exile": 3}),
        ],
    },
    {
        "text": "🎥 Тебе предлагают сняться в безумном челлендже. Что делаешь?",
        "answers": [
            ("«А когда начинаем?»", {"Кореш": 3, "Данила Горилла": 2}),
            ("«А сколько платят?»", {"Куертов": 3}),
            ("«Давайте сделаем это ещё безумнее»", {"Frame Tamer": 3, "Плохой Парень": 2}),
            ("«Если все идут — я тоже»", {"Парадеевич": 2, "Данила Горилла": 2}),
            ("«Сначала объясните правила»", {"Exile": 3}),
        ],
    },
    {
        "text": "😂 Друг попал в максимально тупую ситуацию. Твоя реакция?",
        "answers": [
            ("Сначала смеюсь, потом помогаю", {"Кореш": 3}),
            ("Снимаю происходящее — контент сам себя не сделает", {"Frame Tamer": 3}),
            ("Пытаюсь решить проблему максимально быстро", {"Парадеевич": 3}),
            ("Добавляю ещё немного хаоса", {"Плохой Парень": 3, "Данила Горилла": 2}),
            ("Сначала пытаюсь понять, как мы вообще до этого дошли", {"Exile": 3}),
        ],
    },
    {
        "text": "💸 У тебя неожиданно появляется 1 000 000 ₽. Что делаешь?",
        "answers": [
            ("Потрачу на то, о чём давно мечтал", {"Кореш": 3}),
            ("Вложу и попробую сделать ещё больше", {"Куертов": 3}),
            ("Запущу какой-нибудь проект", {"Парадеевич": 3}),
            ("Устрою легендарный отдых", {"Данила Горилла": 3}),
            ("Никому не расскажу и буду думать, как увеличить сумму", {"Exile": 3}),
        ],
    },
    {
        "text": "😈 Тебя публично провоцируют. Твоя реакция?",
        "answers": [
            ("Отшучусь", {"Кореш": 3}),
            ("Спокойно объясню свою позицию", {"Exile": 3}),
            ("Отвечу так, чтобы больше не захотели провоцировать", {"Плохой Парень": 3}),
            ("Превращу конфликт в контент", {"Frame Tamer": 3}),
            ("Использую ситуацию себе на пользу", {"Куертов": 2, "Парадеевич": 2}),
        ],
    },
    {
        "text": "🍻 Какой отдых тебе ближе?",
        "answers": [
            ("Большая компания, музыка и полный хаос", {"Плохой Парень": 3}),
            ("Путешествие и новые впечатления", {"Данила Горилла": 3}),
            ("Тусовка, где я сам задаю темп", {"Парадеевич": 3}),
            ("Дома, игры, интернет и свои люди", {"Exile": 2, "Кореш": 2}),
            ("Что-нибудь максимально спонтанное", {"Frame Tamer": 3}),
        ],
    },
    {
        "text": "🤝 Что для тебя самое важное в компании друзей?",
        "answers": [
            ("Чтобы всегда было весело", {"Кореш": 3, "Данила Горилла": 2}),
            ("Чтобы люди были настоящими", {"Exile": 3}),
            ("Чтобы вместе можно было делать большие вещи", {"Парадеевич": 3}),
            ("Чтобы никто не боялся быть собой", {"Плохой Парень": 3}),
            ("Чтобы каждый был готов к любому безумию", {"Frame Tamer": 3}),
        ],
    },
    {
        "text": "🚗 Машина сломалась посреди дороги. Что делаешь?",
        "answers": [
            ("«Ну всё, приключение началось»", {"Кореш": 3}),
            ("Ищу человека, который может быстро решить проблему", {"Парадеевич": 3}),
            ("Пытаюсь разобраться сам", {"Данила Горилла": 3}),
            ("Снимаю происходящее", {"Frame Tamer": 3}),
            ("Спокойно ищу оптимальное решение", {"Exile": 3}),
        ],
    },
    {
        "text": "💡 Что тебе ближе?",
        "answers": [
            ("Жить эмоциями", {"Кореш": 3}),
            ("Всегда искать возможность", {"Куертов": 3}),
            ("Создавать движ вокруг себя", {"Парадеевич": 3}),
            ("Делать всё по-своему", {"Плохой Парень": 3}),
            ("Постоянно искать новые приколы", {"Frame Tamer": 3}),
        ],
    },
    {
        "text": "🏆 Какой фразой друзья описали бы тебя?",
        "answers": [
            ("«С ним никогда не бывает скучно»", {"Кореш": 3}),
            ("«Он всегда что-то мутит»", {"Парадеевич": 3}),
            ("«Он умеет находить выгоду»", {"Куертов": 3}),
            ("«Ему вообще похуй»", {"Плохой Парень": 3}),
            ("«Он может превратить всё в прикол»", {"Frame Tamer": 3}),
        ],
    },
]


RESULTS = {
    "Кореш": {
        "emoji": "🔥",
        "text": "Ты — КОРЕШ!",
        "description": "Ты живёшь эмоциями, легко влипаешь в приключения и умеешь превращать обычную ситуацию в историю, которую потом будут вспоминать месяцами.",
    },
    "Парадеевич": {
        "emoji": "👑",
        "text": "Ты — ПАРАДЕЕВИЧ!",
        "description": "Ты человек-движ. Любишь собирать людей вокруг себя, придумывать новые идеи и превращать любую ситуацию в событие.",
    },
    "Куертов": {
        "emoji": "💰",
        "text": "Ты — КУЕРТОВ!",
        "description": "Ты замечаешь возможности там, где другие их не видят. Амбиции, деньги, результат и желание двигаться дальше — это твоё.",
    },
    "Плохой Парень": {
        "emoji": "😈",
        "text": "Ты — ПЛОХОЙ ПАРЕНЬ!",
        "description": "Прямолинейность, свой характер и минимум желания подстраиваться под чужие правила. Если тебе что-то не нравится — об этом узнают.",
    },
    "Exile": {
        "emoji": "🧠",
        "text": "Ты — EXILE!",
        "description": "Ты больше наблюдатель и стратег. Не обязательно первым лезешь в хаос, зато хорошо понимаешь, что происходит вокруг и умеешь сохранять собственную позицию.",
    },
    "Frame Tamer": {
        "emoji": "🤡",
        "text": "Ты — FRAME TAMER!",
        "description": "Ты способен превратить абсолютно любую ситуацию в контент. Абсурд, провокация и неожиданные повороты — твоя стихия.",
    },
    "Данила Горилла": {
        "emoji": "🦍",
        "text": "Ты — ДАНИЛА ГОРИЛЛА!",
        "description": "Ты человек действия. Меньше разговоров — больше движухи, приключений и историй, которые начинаются со слов «а давайте попробуем».",
    },
}


def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔥 НАЧАТЬ ТЕСТ", callback_data="start_quiz")]
    ])


def question_keyboard(question_number):
    buttons = []

    for index, (answer, _) in enumerate(
        QUESTIONS[question_number]["answers"]
    ):
        buttons.append([
            InlineKeyboardButton(
                answer,
                callback_data=f"answer_{question_number}_{index}"
            )
        ])

    return InlineKeyboardMarkup(buttons)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()

    text = (
        "🏠 <b>КТО ТЫ ИЗ ХАЗЯЕВ?</b>\n\n"
        "Пройди тест из 10 вопросов и узнай, "
        "на кого из Хазяев ты больше всего похож.\n\n"
        "🔥 Кореш\n"
        "👑 Парадеевич\n"
        "💰 Куертов\n"
        "😈 Плохой Парень\n"
        "🧠 Exile\n"
        "🤡 Frame Tamer\n"
        "🦍 Данила Горилла\n\n"
        "<i>Ну что, проверим?</i>"
    )

    if update.message:
        await update.message.reply_text(
            text,
            parse_mode="HTML",
            reply_markup=main_keyboard()
        )


async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    if query.data == "start_quiz":
        context.user_data["question"] = 0
        context.user_data["scores"] = {
            name: 0 for name in RESULTS
        }

        await send_question(query, context)
        return

    if query.data == "restart":
        context.user_data.clear()
        context.user_data["question"] = 0
        context.user_data["scores"] = {
            name: 0 for name in RESULTS
        }

        await send_question(query, context)
        return

    if query.data.startswith("answer_"):
        _, question_number, answer_number = query.data.split("_")

        question_number = int(question_number)
        answer_number = int(answer_number)

        answer_scores = QUESTIONS[question_number]["answers"][
            answer_number
        ][1]

        for character, points in answer_scores.items():
            context.user_data["scores"][character] += points

        next_question = question_number + 1
        context.user_data["question"] = next_question

        if next_question >= len(QUESTIONS):
            await show_result(query, context)
        else:
            await send_question(query, context)


async def send_question(query, context):
    number = context.user_data["question"]
    question = QUESTIONS[number]

    text = (
        f"❓ <b>Вопрос {number + 1}/{len(QUESTIONS)}</b>\n\n"
        f"{question['text']}"
    )

    await query.edit_message_text(
        text,
        parse_mode="HTML",
        reply_markup=question_keyboard(number)
    )


async def show_result(query, context):
    scores = context.user_data["scores"]

    max_score = max(scores.values())
    winners = [
        name for name, score in scores.items()
        if score == max_score
    ]

    winner = random.choice(winners)
    result = RESULTS[winner]

    total_possible = sum(
        max(answer_scores.values())
        for question in QUESTIONS
        for _, answer_scores in question["answers"]
    )

    percentage = min(
        99,
        max(
            50,
            round((max_score / total_possible) * 100 + 50)
        )
    )

    text = (
        f"{result['emoji']} <b>{result['text']}</b>\n\n"
        f"{result['description']}\n\n"
        f"🔥 <b>Совпадение: {percentage}%</b>\n\n"
        "Кто из Хазяев получился у твоих друзей? 👀"
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🔄 ПРОЙТИ ЕЩЁ РАЗ",
                callback_data="restart"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 НАШ КАНАЛ",
                url="https://t.me/nablokehaby"
            )
        ]
    ])

    await query.edit_message_text(
        text,
        parse_mode="HTML",
        reply_markup=keyboard
    )


def run_bot():
    token = os.environ.get("BOT_TOKEN")

    if not token:
        raise RuntimeError(
            "Не найден BOT_TOKEN. Добавь токен в переменные окружения."
        )

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("Бот запущен!")

    app.run_polling()


if __name__ == "__main__":
    run_bot()
