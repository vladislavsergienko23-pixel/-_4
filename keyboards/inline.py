from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_admin_request_kb(request_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⏳ В работу", callback_data=f"status_В работе_{request_id}")
    builder.button(text="✅ Выполнено", callback_data=f"status_Выполнено_{request_id}")
    builder.button(text="⏸ Отложено", callback_data=f"status_Отложено_{request_id}")
    builder.adjust(1)
    return builder.as_markup()

def get_admin_menu_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📋 Активные заявки (по этажам)", callback_data="admin_active_requests")
    return builder.as_markup()
