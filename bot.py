# -*- coding: utf-8 -*-
# Flow Master Oracle Bot — финальная версия
# Требуется: python-telegram-bot >= 21
import os, logging, random, datetime as dt
from telegram import (
    Update, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton
)
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    filters, ContextTypes
)

# ===== ЛОГИ =====
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("flowmaster")

# ===== ОКРУЖЕНИЕ =====
BOT_TOKEN   = os.getenv("BOT_TOKEN", "").strip()
DONATE_URL  = os.getenv("DONATE_URL", "").strip()
CHANNEL_URL = os.getenv("CHANNEL_URL", "").strip()
CONTACT_URL = os.getenv("CONTACT_URL", "").strip()
YOUTUBE_URL = os.getenv("YOUTUBE_URL", "").strip()
assert BOT_TOKEN,   "Не задан BOT_TOKEN"
assert DONATE_URL,  "Не задан DONATE_URL"
assert CHANNEL_URL, "Не задан CHANNEL_URL"
assert CONTACT_URL, "Не задан CONTACT_URL"
assert YOUTUBE_URL, "Не задан YOUTUBE_URL"

# ===== ИНЛАЙН-КНОПКИ =====
def ik_donate_only() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("Энергообмен по сердцу", url=DONATE_URL)]])

def ik_about_flow() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Консультация", url=CONTACT_URL)],
        [InlineKeyboardButton("Канал YouTube", url=YOUTUBE_URL)],
        [InlineKeyboardButton("Канал Flow Master", url=CHANNEL_URL)],
        [InlineKeyboardButton("Энергообмен по сердцу", url=DONATE_URL)],
    ])

# ===== ГЛАВНОЕ МЕНЮ =====
MAIN_MENU = ReplyKeyboardMarkup([
    [KeyboardButton("Таро"), KeyboardButton("Нумерология")],
    [KeyboardButton("Гороскоп"), KeyboardButton("Совет дня")],
    [KeyboardButton("О Потоке")]
], resize_keyboard=True)

# ===== ТЕКСТЫ =====
WELCOME = (
    "Привет. Я — Flow Master Oracle.\n\n"
    "Проводник через символы, числа и звёзды.\n\n"
    "Сделай вдох. Почувствуй тело.\n"
    "Всё уже началось.\n\n"
    "Выбери направление."
)
ABOUT_FLOW = (
    "Flow Master — путь к себе через тело, энергию и сознание.\n\n"
    "Задача одна: вернуть тебя в присутствие,\n"
    "напомнить, как чувствовать и быть.\n\n"
    "Индивидуальные сессии — по запросу в личные."
)
HELP_TEXT = (
    "Навигация:\n"
    "• Таро — карта дня / три карты\n"
    "• Нумерология — повторяющиеся числа / число судьбы\n"
    "• Гороскоп — день / неделя по знаку\n"
    "• Совет дня — короткое послание\n"
    "• О Потоке — ссылки и контакты\n\n"
    "Подсказка: Овен, Телец, Близнецы…\n"
    "Дата: 13.04.1987 или 1987-04-13.\n"
    "Это пространство самопознания."
)

# ====== ТАРО ======
TAROT_ONE = [
    ("Умеренность", "Сила не в рывке, а в выравнивании. Темп задаёт дыхание. Восстанови ритм и верни простоту."),
    ("Сила", "Мягкость сильнее давления. Сохраняй достоинство и двигайся спокойно. Там, где тепло — твоя траектория."),
    ("Звезда", "Возвращение вдохновения. Доверяй тишине — из неё рождается путь. Дай себе быть видимым.")
]
TAROT_THREE = [
    ("Башня", "прямая", "вскрытие, освобождение"),
    ("Звезда", "перевёрнута", "исцеление, вдохновение, путь"),
    ("Влюблённые", "перевёрнута", "выбор сердцем, союз"),
]

# ====== НУМЕРОЛОГИЯ (повторяющиеся числа) ======
NUM_REPEAT = {
    "111": "111.\n\nПришло время выйти из тени сомнений и начать движение. Единица — решительность и запуск потока. Верни внимание в тело и сделай первый шаг сегодня.",
    "222": "222.\n\nБаланс и верный курс. Двойка — про партнёрство, равновесие и мягкую силу. Отпусти лишнее напряжение и доверься темпу жизни.",
    "333": "333.\n\nЛюбовь и творческое самовыражение. Пора быть видимым. Оформи мысль в ясный абзац и покажи миру.",
    "444": "444.\n\nПроверка на прочность и опору. Ангелы рядом. Вернись в тело: прямая спина, спокойное дыхание.",
    "555": "555.\n\nПовороты уже близко. Не дели перемены на «хорошие» и «плохие». Сохрани присутствие — жизнь переводит тебя на следующий уровень.",
    "666": "666.\n\nСмещение в материю чрезмерно. Сбрось контроль, верни ритм дыхания. Наведи порядок — и ясность вернётся.",
    "777": "777.\n\nТишина — твой союзник. Береги планы и не расплескивай энергию. Закрой одно незавершённое дело — поток пойдёт свободнее.",
    "888": "888.\n\nЗавершение цикла. Возможны перемены, переезд, новая работа. Прими плоды пути и упорядочь ресурсы.",
    "999": "999.\n\nВозврат к уроку. Заверши мягко то, что тянется. Опыт становится знанием, когда ты закрываешь круг осознанно.",
    "0000": "0000.\n\nПолное обнуление. Чистый лист. Не надо ничего доказывать — разреши новому проявиться естественно.",
}

# ====== ЧИСЛО СУДЬБЫ ======
def calc_destiny_number(d: dt.date) -> int:
    s = sum(map(int, f"{d.year}{d.month:02d}{d.day:02d}"))
    while s > 9:
        s = sum(map(int, str(s)))
    return s

DESTINY_TEXT = {
    1: ("Воля и старт. Право вести.", "Давление и одиночество.", "Один приоритет — один шаг."),
    2: ("Партнёрство и баланс.", "Сомнения и зависимость от чужих ожиданий.", "Скажи «да» живому и «нет» лишнему."),
    3: ("Голос и творчество.", "Разброс внимания.", "Собери мысль в одну фразу и выложи."),
    4: ("Система и опора.", "Контроль ради контроля.", "Создай структуру, что разгрузит тебя."),
    5: ("Движение и перемены.", "Импульсивность.", "Определи коридор свободы и три опоры: сон, вода, ритуал."),
    6: ("Забота и ответственность.", "Спасательство.", "Где твоё — там тепло без истощения."),
    7: ("Глубина и тишина.", "Изоляция.", "Дай телу слово: тишина + одно действие."),
    8: ("Сила и ресурс.", "Контроль.", "Деньги идут к чистым договорённостям."),
    9: ("Завершение и служение.", "Откладывание жизни.", "Закрой одно незавершённое дело."),
}

# ====== СОВЕТ ДНЯ ======
ADVICE = [
    "Не спеши. Ясность рождается в паузе.",
    "Один точный шаг — без суеты.",
    "Меньше шума, больше присутствия.",
    "Убери лишнее. Оставь главное.",
    "Сохрани прямую спину и мягкое сердце.",
    "Почувствуй стопы. Здесь и сейчас — опора.",
    "Где напряжение — там ложная цель.",
    "Проясни намерение в одном предложении.",
    "Побудь в тишине семь минут.",
    "Сделай пространство чище — увидишь направление.",
]

# ====== ГОРОСКОП ======
ZODIACS = ["овен","телец","близнецы","рак","лев","дева","весы","скорпион","стрелец","козерог","водолей","рыбы"]

HORO_QUAL = {
    "овен": ("энергия действия и прямота", "спешка и давление", "собранность и точность"),
    "телец": ("устойчивость и терпение", "застой и упрямство", "мягкое постоянство"),
    "близнецы": ("гибкость ума", "разброс внимания", "одна мысль — одно действие"),
    "рак": ("глубина и дом", "обида и закрытость", "честный диалог"),
    "лев": ("сияние и лидерство", "драматизация", "достоинство без шума"),
    "дева": ("точность и ремесло", "перфекционизм", "системность и простые стандарты"),
    "весы": ("равновесие и красота", "угождение всем", "ясные решения без оправданий"),
    "скорпион": ("глубина и трансформация", "жёсткость", "честность к себе"),
    "стрелец": ("смысл и горизонт", "обещания без дела", "маленький шаг к большому курсу"),
    "козерог": ("структура и ответственность", "жёсткость", "дисциплина с теплом"),
    "водолей": ("новизна и сообщество", "оторванность от тела", "инновация в практике"),
    "рыбы": ("сострадание и интуиция", "растворение", "мягкие границы и ритм"),
}

def horo_text(sign: str, mode: str) -> str:
    s = sign.lower()
    q,p,v = HORO_QUAL.get(s, ("энергия и курс", "суета", "точность"))
    core = "Сегодня темп задаёт тело. Делай меньше — чувствуй больше." if mode=="day" \
        else "Неделя про выравнивание и завершение старых циклов."
    return f"Гороскоп {'дня' if mode=='day' else 'на неделю'} — {sign.capitalize()}.\n\n{sign.capitalize()} — {q}.\nРиск: {p}.\nКурс: {v}.\n\n{core}"

# ====== ХЕНДЛЕРЫ ======
async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME, reply_markup=MAIN_MENU)

async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT, reply_markup=MAIN_MENU)

async def on_about(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ABOUT_FLOW, reply_markup=MAIN_MENU)
    await update.message.reply_text("Открыть ресурсы Flow Master:", reply_markup=ik_about_flow())

async def on_advice(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(ADVICE), reply_markup=ik_donate_only())

async def on_tarot(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Таро — выбери формат:\n• Карта дня\n• Три карты",
        reply_markup=ReplyKeyboardMarkup([[KeyboardButton("Карта дня")],[KeyboardButton("Три карты")],[KeyboardButton("Назад")]], resize_keyboard=True))

async def on_tarot_one(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    n,m = random.choice(TAROT_ONE)
    txt = f"Карта дня — {n}.\n\n{m}\nПочувствуй опору в теле. Сделай один точный шаг."
    await update.message.reply_text(txt, reply_markup=ik_donate_only())

async def on_tarot_three(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    lines = ["Три карты"]
    heads = ["Прошлое","Настоящее","Будущее"]
    for i,(n,pos,mean) in enumerate(TAROT_THREE,1):
        lines.append(f"{heads[i-1]} — {n} ({pos}).\n\nСмысл: {mean}.")
    lines.append("Дыши ровно. Выбери один простой шаг — сегодня.")
    await update.message.reply_text("\n\n".join(lines), reply_markup=ik_donate_only())

async def on_num(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Нумерология — выбери шаг:\n• Повторяющиеся числа\n• Число судьбы",
        reply_markup=ReplyKeyboardMarkup([[KeyboardButton("Повторяющиеся числа")],[KeyboardButton("Число судьбы")],[KeyboardButton("Назад")]], resize_keyboard=True))

async def on_num_repeat(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["await_num_repeat"]=True
    await update.message.reply_text("Введи паттерн: 111, 1313, 22:22, 0000…", reply_markup=MAIN_MENU)

async def on_num_destiny(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["await_destiny"]=True
    await update.message.reply_text("Введи дату рождения: ДД.ММ.ГГГГ или ГГГГ-ММ-ДД.", reply_markup=MAIN_MENU)

async def on_horo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Гороскоп — выбери формат:\n• Гороскоп дня\n• Гороскоп на неделю",
        reply_markup=ReplyKeyboardMarkup([[KeyboardButton("Гороскоп дня")],[KeyboardButton("Гороскоп на неделю")],[KeyboardButton("Назад")]], resize_keyboard=True))

# ====== РОУТЕР ======
async def on_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg=(update.message.text or "").strip()
    if msg=="Назад": await update.message.reply_text("Главное меню. Выбери направление.", reply_markup=MAIN_MENU); return
    if msg=="Таро": await on_tarot(update,ctx); return
    if msg=="Нумерология": await on_num(update,ctx); return
    if msg=="Гороскоп": await on_horo(update,ctx); return
    if msg=="Совет дня": await on_advice(update,ctx); return
    if msg=="О Потоке": await on_about(update,ctx); return
    if msg=="Карта дня": await on_tarot_one(update,ctx); return
    if msg=="Три карты": await on_tarot_three(update,ctx); return
    if msg=="Повторяющиеся числа": await on_num_repeat(update,ctx); return
    if msg=="Число судьбы": await on_num_destiny(update,ctx); return
    if msg=="Гороскоп дня": ctx.user_data["horo_mode"]="day"; await update.message.reply_text("Напиши знак: Овен, Телец, Близнецы…", reply_markup=MAIN_MENU); return
    if msg=="Гороскоп на неделю": ctx.user_data["horo_mode"]="week"; await update.message.reply_text("Напиши знак: Овен, Телец, Близнецы…", reply_markup=MAIN_MENU); return

    # --- обработка ввода
    if ctx.user_data.get("await_num_repeat"):
        ctx.user_data["await_num_repeat"]=False
        key=msg.replace(":","").replace(" ","")
        ans=NUM_REPEAT.get(key)
        await update.message.reply_text(ans or "Не нашёл. Попробуй 111, 333, 0000…", reply_markup=ik_donate_only()); return

    if ctx.user_data.get("await_destiny"):
        ctx.user_data["await_destiny"]=False
        try:
            d=dt.date.fromisoformat(msg) if "-" in msg else dt.datetime.strptime(msg,"%d.%m.%Y").date()
            n=calc_destiny_number(d); s,t,p=DESTINY_TEXT.get(n,("Путь","Тень","Поток"))
            await update.message.reply_text(f"Число судьбы: {n}\n\nСуть: {s}\nТень: {t}\nПоток: {p}", reply_markup=ik_donate_only())
        except Exception: await update.message.reply_text("Формат даты: ДД.ММ.ГГГГ или ГГГГ-ММ-ДД.", reply_markup=MAIN_MENU)
        return

    mode=ctx.user_data.get("horo_mode")
    if mode:
        s=msg.lower()
        if s not in ZODIACS:
            await update.message.reply_text("Не вижу такой знак. Пример: Овен, Телец, Близнецы…", reply_markup=MAIN_MENU); return
        await update.message.reply_text(horo_text(s,mode), reply_markup=ik_donate_only())
        ctx.user_data["horo_mode"]=None
        return

    await update.message.reply_text("Выбери раздел в меню или используй /help.", reply_markup=MAIN_MENU)

# ====== СТАРТ ======
def main():
    app=ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",cmd_start))
    app.add_handler(CommandHandler("help",cmd_help))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,on_text))
    log.info("Flow Master Oracle Bot запущен.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__=="__main__":
    main()
