from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def get_main_menu_kb() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="📝 Оставить заявку")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)

def get_admin_main_kb() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="🛠 Панель администратора")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True)

def get_skip_photo_kb() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="Пропустить фото")
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)
