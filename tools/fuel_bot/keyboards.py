from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

def station_keyboard(index: int, total: int, lat: float = None, lon: float = None):
    buttons = []
    nav = []
    if index > 0:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"station:{index-1}"))
    nav.append(InlineKeyboardButton(text=f"{index+1}/{total}", callback_data="ignore"))
    if index < total - 1:
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"station:{index+1}"))
    buttons.append(nav)

    actions = [
        InlineKeyboardButton(text="📊 Отчёт", callback_data=f"report:{index}"),
        InlineKeyboardButton(text="⭐️ Оценить", callback_data=f"rate:{index}"),
        InlineKeyboardButton(text="🔄 Обновить", callback_data=f"refresh:{index}"),
    ]
    buttons.append(actions)

    if lat is not None and lon is not None:
        url = f"https://yandex.ru/maps/?rtext=~{lat},{lon}&rtt=auto"
        buttons.append([InlineKeyboardButton(text="🚗 Построить маршрут", url=url)])

    return InlineKeyboardMarkup(inline_keyboard=buttons)

def rating_keyboard():
    buttons = [InlineKeyboardButton(text=str(i), callback_data=f"vote:{i}") for i in range(1, 6)]
    return InlineKeyboardMarkup(inline_keyboard=[buttons])

def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Отправить геолокацию", request_location=True)],
            [KeyboardButton(text="⚙️ Настройки поиска")],
            [KeyboardButton(text="📊 Мои отчёты")]
        ],
        resize_keyboard=True
    )

def fuel_selection_keyboard(current_fuels: list):
    all_fuels = {
        "92": "АИ-92",
        "95": "АИ-95",
        "98": "АИ-98",
        "100": "АИ-100",
        "diesel": "ДТ"
    }
    buttons = []
    for key, label in all_fuels.items():
        checked = "✅ " if key in current_fuels else ""
        buttons.append([InlineKeyboardButton(text=f"{checked}{label}", callback_data=f"fuel_toggle:{key}")])
    buttons.append([InlineKeyboardButton(text="✔️ Готово", callback_data="fuel_done")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
