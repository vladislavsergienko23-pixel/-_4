from aiogram import Router, F, Bot
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from datetime import datetime

from states.form import RequestForm
from keyboards.reply import get_main_menu_kb, get_skip_photo_kb, get_admin_main_kb
from keyboards.inline import get_admin_request_kb
import database as db
import config

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    if message.from_user.id in config.ADMIN_IDS:
        await message.answer(
            "👋 Добро пожаловать, администратор!",
            reply_markup=get_admin_main_kb()
        )
    else:
        await message.answer(
            "👋 Добро пожаловать в бота заявок IT-отдела!\n"
            "Чтобы оставить заявку, нажмите кнопку ниже.",
            reply_markup=get_main_menu_kb()
        )

@router.message(F.text == "📝 Оставить заявку")
async def start_request(message: Message, state: FSMContext):
    if message.from_user.id in config.ADMIN_IDS:
        return
        
    last_time_str = await db.get_user_last_request_time(message.from_user.id)
    if last_time_str:
        last_time = datetime.strptime(last_time_str, "%Y-%m-%d %H:%M:%S")
        if (datetime.utcnow() - last_time).total_seconds() < 120:
            await message.answer("⏳ Пожалуйста, подождите пару минут перед созданием новой заявки.")
            return

    await message.answer("На каком этаже вы находитесь? (например: 1 этаж, Приемный покой)", reply_markup=ReplyKeyboardRemove())
    await state.set_state(RequestForm.floor)

@router.message(RequestForm.floor)
async def process_floor(message: Message, state: FSMContext):
    await state.update_data(floor=message.text)
    await message.answer("Укажите ваш кабинет или точное местоположение:")
    await state.set_state(RequestForm.location)

@router.message(RequestForm.location)
async def process_location(message: Message, state: FSMContext):
    await state.update_data(location=message.text)
    await message.answer("Опишите вашу проблему (например: заменить картридж, не работает принтер):")
    await state.set_state(RequestForm.description)

@router.message(RequestForm.description)
async def process_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Прикрепите фото проблемы (если есть), или нажмите 'Пропустить фото':", reply_markup=get_skip_photo_kb())
    await state.set_state(RequestForm.photo)

@router.message(RequestForm.photo, F.photo | (F.text == "Пропустить фото"))
async def process_photo(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    floor = data['floor']
    location = data['location']
    description = data['description']
    
    photo_id = message.photo[-1].file_id if message.photo else None
    
    username = f"@{message.from_user.username}" if message.from_user.username else message.from_user.full_name
    
    # Save to DB
    request_id = await db.add_request(
        user_id=message.from_user.id,
        username=username,
        floor=floor,
        location=location,
        description=description,
        photo_id=photo_id
    )
    
    await message.answer(f"✅ Ваша заявка №{request_id} успешно создана и отправлена в IT-отдел!", reply_markup=get_main_menu_kb())
    await state.clear()
    
    # Notify admins
    admin_text = (
        f"🔔 <b>Новая заявка №{request_id}</b>\n\n"
        f"<b>От:</b> {username}\n"
        f"<b>Этаж:</b> {floor}\n"
        f"<b>Кабинет/Место:</b> {location}\n"
        f"<b>Проблема:</b> {description}\n"
        f"<b>Статус:</b> Новая"
    )
    
    kb = get_admin_request_kb(request_id)
    
    for admin_id in config.ADMIN_IDS:
        try:
            if photo_id:
                await bot.send_photo(chat_id=admin_id, photo=photo_id, caption=admin_text, reply_markup=kb, parse_mode="HTML")
            else:
                await bot.send_message(chat_id=admin_id, text=admin_text, reply_markup=kb, parse_mode="HTML")
        except Exception as e:
            print(f"Failed to send to admin {admin_id}: {e}")
