from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from keyboards import station_keyboard, rating_keyboard, main_keyboard, fuel_selection_keyboard
from services import get_nearby_stations, get_stations_along_route, build_station_text
from database import (
    add_report, vote, is_user_verified, set_user_verified,
    get_user_settings, update_user_settings,
    can_make_request, update_last_request,
    get_user_reports
)
from osm_fetcher import fetch_osm_stations
from config import REQUEST_COOLDOWN_SECONDS, FUELS
import aiohttp
import aiosqlite
from config import DB_PATH
import logging

logger = logging.getLogger(__name__)
router = Router()

class RouteStates(StatesGroup):
    waiting_destination = State()

class VerifyStates(StatesGroup):
    waiting_heart = State()

class SettingsStates(StatesGroup):
    city = State()
    fuel = State()

# ---------- Вспомогательная функция сброса верификации ----------
async def db_reset_verification(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET is_verified = 0 WHERE user_id = ?", (user_id,))
        await db.commit()

# ---------- Проверка верификации и спама ----------
async def check_verification_and_spam(message_or_call, state):
    user_id = message_or_call.from_user.id

    if not await is_user_verified(user_id):
        text = "⚠️ Для доступа к функциям бота необходимо пройти проверку.\nНажмите на ❤️ ниже:"
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="❤️", callback_data="verify_heart")]]
        )
        if isinstance(message_or_call, Message):
            await message_or_call.answer(text, reply_markup=keyboard)
        else:
            await message_or_call.message.answer(text, reply_markup=keyboard)
        await state.set_state(VerifyStates.waiting_heart)
        return False

    if not await can_make_request(user_id, REQUEST_COOLDOWN_SECONDS):
        await db_reset_verification(user_id)
        text = "⏳ Слишком много запросов. Пройдите проверку заново, нажав ❤️:"
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="❤️", callback_data="verify_heart")]]
        )
        if isinstance(message_or_call, Message):
            await message_or_call.answer(text, reply_markup=keyboard)
        else:
            await message_or_call.message.answer(text, reply_markup=keyboard)
        await state.set_state(VerifyStates.waiting_heart)
        return False

    await update_last_request(user_id)
    return True

# ---------- /start ----------
@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    user_id = message.from_user.id
    if not await is_user_verified(user_id):
        await message.answer(
            "👋 Привет! Я Fuel Bot.\n\n"
            "Для доступа к функциям бота необходимо пройти проверку.\n"
            "Нажмите на эмодзи сердце (❤️) на кнопке ниже:",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="❤️", callback_data="verify_heart")]
                ]
            )
        )
        await state.set_state(VerifyStates.waiting_heart)
        return

    await message.answer(
        "👋 Привет! Я Fuel Bot.\n\n"
        "📍 Отправь геолокацию, чтобы увидеть ближайшие АЗС.\n"
        "🚗 Используй /route (город) для поиска АЗС вдоль маршрута.\n"
        "⚙️ Настройки поиска доступны в меню.",
        reply_markup=main_keyboard()
    )

# ---------- Капча ----------
@router.callback_query(VerifyStates.waiting_heart, F.data == "verify_heart")
async def verify_heart(call: CallbackQuery, state: FSMContext):
    user_id = call.from_user.id
    await set_user_verified(user_id)
    await call.message.edit_text("✅ Проверка пройдена! Теперь вам доступны все функции.")
    await call.answer("Доступ открыт")
    await state.clear()
    await call.message.answer(
        "📍 Отправь геолокацию или используй /route.",
        reply_markup=main_keyboard()
    )

# ---------- /route ----------
@router.message(Command("route"))
async def cmd_route(message: Message, state: FSMContext):
    if not await check_verification_and_spam(message, state):
        return

    args = message.text.split(maxsplit=1)
    if len(args) > 1:
        dest = args[1]
        await process_destination(message, state, dest)
    else:
        await message.answer("Введите город или координаты (например: Санкт-Петербург)")
        await state.set_state(RouteStates.waiting_destination)

@router.message(RouteStates.waiting_destination)
async def handle_destination_text(message: Message, state: FSMContext):
    await process_destination(message, state, message.text)
    await state.clear()

async def process_destination(message: Message, state: FSMContext, dest_text: str):
    user_id = message.from_user.id

    if not await check_verification_and_spam(message, state):
        return

    settings = await get_user_settings(user_id)
    default_city = settings.get('city', '') or 'Москва'

    async def geocode(query):
        url = f"https://nominatim.openstreetmap.org/search?q={query}&format=json&limit=1"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers={"User-Agent": "FuelBot"}) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json()
                if not data:
                    return None
                return float(data[0]['lat']), float(data[0]['lon'])

    dest_coords = await geocode(dest_text)
    if not dest_coords:
        await message.answer("Место не найдено")
        return
    lat, lon = dest_coords

    start_coords = await geocode(default_city)
    if not start_coords:
        await message.answer(f"Не удалось определить город отправления: {default_city}")
        return
    start_lat, start_lon = start_coords
    await message.answer("🚗 Строю маршрут и ищу АЗС...")
    stations = await get_stations_along_route(start_lat, start_lon, lat, lon, user_id=user_id)
    if not stations:
        await message.answer("АЗС на маршруте не найдены")
        return

    await state.update_data(stations=stations, index=0)
    st = stations[0]
    await message.answer(
        build_station_text(st),
        reply_markup=station_keyboard(0, len(stations), st["lat"], st["lon"]),
        parse_mode="HTML"
    )

# ---------- Геолокация ----------
@router.message(F.location)
async def handle_location(message: Message, state: FSMContext):
    if not await check_verification_and_spam(message, state):
        return

    lat = message.location.latitude
    lon = message.location.longitude
    await message.answer("🔎 Ищу ближайшие АЗС...")
    stations = await get_nearby_stations(lat, lon, fetch_osm_stations, user_id=message.from_user.id)
    if not stations:
        await message.answer("АЗС не найдены")
        return
    await state.update_data(stations=stations, index=0)
    st = stations[0]
    await message.answer(
        build_station_text(st),
        reply_markup=station_keyboard(0, len(stations), st["lat"], st["lon"]),
        parse_mode="HTML"
    )

# ---------- Переключение станций ----------
@router.callback_query(F.data.startswith("station:"))
async def switch_station(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    index = int(call.data.split(":")[1])
    data = await state.get_data()
    stations = data.get("stations", [])
    if not stations:
        await call.answer("Нет данных")
        return
    st = stations[index]
    await state.update_data(index=index)
    await call.message.edit_text(
        build_station_text(st),
        reply_markup=station_keyboard(index, len(stations), st["lat"], st["lon"]),
        parse_mode="HTML"
    )
    await call.answer()

# ---------- Отчёт ----------
@router.callback_query(F.data.startswith("report:"))
async def report(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    data = await state.get_data()
    index = data.get("index", 0)
    await state.update_data(report_index=index)
    await call.message.answer("📊 Отправь данные в формате:\n1|0|92,95,diesel")
    await call.answer()

# ---------- Оценка ----------
@router.callback_query(F.data.startswith("rate:"))
async def rate(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    data = await state.get_data()
    index = data.get("index", 0)
    await state.update_data(rate_index=index)
    await call.message.answer("⭐️ Оцени станцию", reply_markup=rating_keyboard)
    await call.answer()

@router.callback_query(F.data.startswith("vote:"))
async def vote_handler(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    value = int(call.data.split(":")[1])
    data = await state.get_data()
    stations = data.get("stations", [])
    rate_index = data.get("rate_index", 0)
    if stations:
        station_id = stations[rate_index]["id"]
        await vote(station_id, value, user_id=call.from_user.id)
    await call.answer("Спасибо за оценку!")
    await state.update_data(rate_index=None)

# ---------- Обновление ----------
@router.callback_query(F.data.startswith("refresh:"))
async def refresh(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    data = await state.get_data()
    stations = data.get("stations", [])
    index = data.get("index", 0)
    if not stations:
        await call.answer("Нет данных")
        return
    st = stations[index]
    await call.message.edit_text(
        build_station_text(st),
        reply_markup=station_keyboard(index, len(stations), st["lat"], st["lon"]),
        parse_mode="HTML"
    )
    await call.answer()

@router.callback_query(F.data == "ignore")
async def ignore(call: CallbackQuery):
    await call.answer()

# ---------- НАСТРОЙКИ ----------
@router.message(F.text == "⚙️ Настройки поиска")
async def settings_button(message: Message, state: FSMContext):
    await cmd_settings(message, state)

@router.message(Command("settings"))
async def cmd_settings(message: Message, state: FSMContext):
    if not await check_verification_and_spam(message, state):
        return

    user_id = message.from_user.id
    settings = await get_user_settings(user_id)
    city = settings.get('city', 'не указан')
    fuel_types = settings.get('fuel_types', 'все')
    await message.answer(
        f"🔧 Настройки поиска:\n"
        f"🏙 Город по умолчанию: {city}\n"
        f"⛽️ Топливо: {fuel_types}\n\n"
        f"Выберите действие:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🏙 Изменить город", callback_data="settings_city")],
                [InlineKeyboardButton(text="⛽️ Изменить топливо", callback_data="settings_fuel")],
                [InlineKeyboardButton(text="🔙 Назад", callback_data="settings_back")]
            ]
        )
    )

@router.callback_query(F.data == "settings_city")
async def settings_city(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    await call.message.edit_text("Введите город, который будет использоваться как начальная точка маршрута (например, Москва):")
    await state.set_state(SettingsStates.city)
    await call.answer()

@router.message(SettingsStates.city)
async def set_city(message: Message, state: FSMContext):
    user_id = message.from_user.id
    city = message.text.strip()
    await update_user_settings(user_id, city=city)
    await message.answer(f"🏙 Город сохранён: {city}")
    await state.clear()
    await cmd_settings(message, state)

@router.callback_query(F.data == "settings_fuel")
async def settings_fuel(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    user_id = call.from_user.id
    settings = await get_user_settings(user_id)
    current_fuels = settings.get('fuel_types', '').split(',')
    current_fuels = [f.strip() for f in current_fuels if f.strip()]
    await call.message.edit_text(
        "Выберите виды топлива, которые вас интересуют (нажмите для переключения):",
        reply_markup=fuel_selection_keyboard(current_fuels)
    )
    await state.set_state(SettingsStates.fuel)
    await call.answer()

@router.callback_query(F.data.startswith("fuel_toggle:"))
async def toggle_fuel(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    fuel_key = call.data.split(":")[1]
    user_id = call.from_user.id
    settings = await get_user_settings(user_id)
    current = settings.get('fuel_types', '').split(',')
    current = [f.strip() for f in current if f.strip()]
    if fuel_key in current:
        current.remove(fuel_key)
    else:
        current.append(fuel_key)
    new_fuels = ','.join(current)
    await update_user_settings(user_id, fuel_types=new_fuels)
    await call.message.edit_reply_markup(reply_markup=fuel_selection_keyboard(current))
    await call.answer(f"{fuel_key} переключен")

@router.callback_query(F.data == "fuel_done")
async def fuel_done(call: CallbackQuery, state: FSMContext):
    if not await check_verification_and_spam(call, state):
        return
    await call.message.edit_text("✅ Настройки топлива сохранены")
    await state.clear()
    await cmd_settings(call.message, state)

@router.callback_query(F.data == "settings_back")
async def settings_back(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await call.message.delete()
    await call.message.answer("Главное меню", reply_markup=main_keyboard())
    await call.answer()

# ---------- МОИ ОТЧЁТЫ ----------
@router.message(F.text == "📊 Мои отчёты")
async def my_reports(message: Message, state: FSMContext):
    if not await check_verification_and_spam(message, state):
        return

    user_id = message.from_user.id
    reports = await get_user_reports(user_id, limit=10)

    if not reports:
        await message.answer("📭 У вас пока нет отправленных отчётов.")
        return

    text = "📋 Ваши последние отчёты:\n\n"
    for r in reports:
        fuel_label = {
            "92": "АИ-92",
            "95": "АИ-95",
            "98": "АИ-98",
            "100": "АИ-100",
            "diesel": "ДТ"
        }.get(r["fuel_type"], r["fuel_type"])
        queue_text = {0: "Нет", 1: "Маленькая", 2: "Средняя", 3: "Большая"}.get(r["queue"], "Неизвестно")
        date_str = r["reported_at"][:16] if r["reported_at"] else "неизвестно"
        text += f"⛽️ {r['station_name']}\n"
        if r['price']:
            text += f"   {fuel_label}: {r['price']:.2f} ₽\n"
        else:
            text += "   Цена не указана\n"
        text += f"   Очередь: {queue_text}\n"
        text += f"   📅 {date_str}\n\n"

    await message.answer(text)

# ---------- ОБРАБОТЧИК ОТЧЁТОВ (текстовый) – ДОЛЖЕН БЫТЬ ПОСЛЕДНИМ ----------
@router.message()
async def handle_report(message: Message, state: FSMContext):
    data = await state.get_data()
    report_index = data.get("report_index")
    if report_index is None:
        return
    try:
        parts = [p.strip() for p in message.text.split("|")]
        station_id = data["stations"][report_index]["id"]
        if len(parts) < 3:
            raise ValueError("нужно 3 поля: открыта(0/1)|очередь(0-3)|топливо:цена,топливо:цена")
        queue = int(parts[1])
        if queue not in (0, 1, 2, 3):
            raise ValueError("очередь должна быть 0-3")
        fuel_items = [f for f in parts[2].split(",") if f.strip()]
        if not fuel_items:
            raise ValueError("укажите хотя бы один вид топлива")
        added = 0
        for item in fuel_items:
            if ":" in item:
                ftype, fprice = item.split(":", 1)
                ftype = ftype.strip()
                fprice = float(fprice.replace(",", ".").strip())
            else:
                ftype = item.strip()
                fprice = 0.0
            if ftype not in FUELS:
                raise ValueError(f"неизвестное топливо: {ftype}")
            await add_report(station_id, ftype, fprice, queue, user_id=message.from_user.id)
            added += 1
        await message.answer(f"✅ Отчёт принят ({added} видов топлива)")
    except Exception as e:
        await message.answer(f"❌ Ошибка формата: {e}")
    await state.update_data(report_index=None)
