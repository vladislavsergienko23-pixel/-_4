from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

import database as db
import config
from keyboards.inline import get_admin_menu_kb, get_admin_request_kb

router = Router()

# Admin check filter
def is_admin(user_id: int) -> bool:
    return user_id in config.ADMIN_IDS

@router.message(Command("admin"))
@router.message(F.text == "🛠 Панель администратора")
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        return
        
    await message.answer("Панель администратора IT-отдела:", reply_markup=get_admin_menu_kb())

@router.callback_query(F.data == "admin_active_requests")
async def show_active_requests(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("У вас нет прав.", show_alert=True)
        return
        
    requests = await db.get_active_requests_by_floor()
    
    if not requests:
        await callback.message.answer("🎉 Активных заявок нет!")
        await callback.answer()
        return
        
    # Group by floor
    floors = {}
    for r in requests:
        floor = r['floor']
        if floor not in floors:
            floors[floor] = []
        floors[floor].append(r)
        
    text = "📋 <b>Активные заявки по этажам:</b>\n\n"
    for floor, reqs in floors.items():
        text += f"🏢 <b>{floor}</b>\n"
        for r in reqs:
            text += f"  🔹 <b>№{r['id']}</b> ({r['location']}) - {r['status']}\n"
            text += f"     <i>{r['description']}</i>\n"
        text += "\n"
        
    await callback.message.answer(text, parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data.startswith("status_"))
async def change_status(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("У вас нет прав.", show_alert=True)
        return
        
    # data format: status_StatusName_RequestID
    parts = callback.data.split("_")
    status = parts[1]
    request_id = int(parts[2])
    
    await db.update_request_status(request_id, status)
    
    # Update message text
    req = await db.get_request(request_id)
    if not req:
        await callback.answer("Заявка не найдена", show_alert=True)
        return
        
    text = (
        f"🔔 <b>Заявка №{req['id']}</b>\n\n"
        f"<b>От:</b> {req['username']}\n"
        f"<b>Этаж:</b> {req['floor']}\n"
        f"<b>Кабинет/Место:</b> {req['location']}\n"
        f"<b>Проблема:</b> {req['description']}\n"
        f"<b>Статус:</b> {status}"
    )
    
    kb = get_admin_request_kb(request_id)
    
    try:
        if callback.message.photo:
            await callback.message.edit_caption(caption=text, reply_markup=kb, parse_mode="HTML")
        else:
            await callback.message.edit_text(text=text, reply_markup=kb, parse_mode="HTML")
        await callback.answer(f"Статус изменен на: {status}")
        
        # Notify user
        try:
            await callback.bot.send_message(
                chat_id=req['user_id'],
                text=f"🔔 <b>Статус вашей заявки №{request_id} обновился!</b>\nНовый статус: <b>{status}</b>",
                parse_mode="HTML"
            )
        except Exception as e:
            print(f"Failed to notify user {req['user_id']}: {e}")
            
    except Exception as e:
        await callback.answer("Не удалось обновить сообщение. Возможно статус уже такой.", show_alert=True)
