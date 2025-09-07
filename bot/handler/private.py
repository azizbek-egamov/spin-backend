import os
import django
from aiogram import Router, F, Bot
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.filters.command import CommandStart, Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    FSInputFile
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from asgiref.sync import sync_to_async
from api.models import *
# from ..settings.states import *
from ..settings.buttons import *
from datetime import datetime
from api.models import *
from core.settings import channels, BOT_TOKEN
import logging
import re

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

user_private_router = Router()
dp = user_private_router
from core.settings import BOT_TOKEN
from aiogram.client.bot import DefaultBotProperties

async def joinchat(user_id: int) -> bool:
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    """Check if user is subscribed to all mandatory channels"""
    btn = InlineKeyboardBuilder()
    jt = "✔️ Bot xizmatlaridan foydalanish uchun pastdagi kanallarga obuna bo'lishingiz kerak."
    is_subscribed = True

    for ch in channels:
        try:
            user_status = await bot.get_chat_member(f"@{ch}", user_id)
        except Exception as e:
            logging.error(f"Error checking user status in channel {ch}: {e}")
            continue

        if user_status.status not in ["creator", "administrator", "member"]:
            btn.add(
                InlineKeyboardButton(
                    text="Obuna bo'lish", url=f"https://t.me/{ch}"
                )
            )
            is_subscribed = False

    btn.add(InlineKeyboardButton(text="✅ Tekshirish", callback_data="result"))
    btn.adjust(1)

    if not is_subscribed:
        await bot.send_message(
            chat_id=user_id,
            text=f"<b>{jt}</b>",
            reply_markup=btn.as_markup(),
        )
        return False
    return True

@dp.message(CommandStart())
async def StartCommand(message: Message, state: FSMContext):
    start_param = message.text.split()
    ref_id = 0
    
    # Check if there's a referral parameter
    if len(start_param) > 1:
        try:
            ref_id = int(start_param[1])
        except ValueError:
            ref_id = 0
    
    # Get or create user
    if await sync_to_async(Users.objects.filter(user_id=message.from_user.id).exists)():
        user = await sync_to_async(Users.objects.filter(user_id=message.from_user.id).first)()
        # User already exists, so we don't need to process referral again
        is_new_user = False
    else:
        user = await sync_to_async(Users.objects.create)(
            user_id=message.from_user.id,
            ref_id=ref_id
        )
        is_new_user = True
        
        # If this is a new user with a referral, update the referrer's stats
        # Only count the referral if it's a new user and not self-referral
        if ref_id != 0 and ref_id != message.from_user.id:
            referrer = await sync_to_async(Users.objects.filter(user_id=ref_id).first)()
            if referrer:
                referrer.ref += 1
                await sync_to_async(referrer.save)()
    
    if await joinchat(message.from_user.id):
        # Only give bonus if this is a new user who was referred
        if is_new_user and ref_id != 0 and ref_id != message.from_user.id:
            referrer = await sync_to_async(Users.objects.filter(user_id=ref_id).first)()
            if referrer:
                referrer.balance += 500  # Add 500 som to referrer's balance
                await sync_to_async(referrer.save)()
                
                # Notify referrer about the bonus
                bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
                try:
                    await bot.send_message(
                        chat_id=ref_id,
                        text=f"<b>🎉 Tabriklaymiz! Sizning do'stingiz botga qo'shildi va kanallarga obuna bo'ldi.\n\n💰 Sizning hisobingizga 500 so'm qo'shildi!</b>"
                    )
                except Exception as e:
                    logging.error(f"Error sending message to referrer: {e}")
        
        await message.answer(text=f"<b>👋 Assalomu alaykum {message.from_user.full_name}.\n\n🏘 Asosiy bo'limdasiz.</b>", reply_markup=main(user.pk))

@dp.callback_query(F.data == "result")
async def check_subscription(call: CallbackQuery, state: FSMContext):
    user = await sync_to_async(Users.objects.filter(user_id=call.message.chat.id).first)()
    await call.message.delete()
    
    # Check if user was previously subscribed
    was_previously_subscribed = getattr(user, 'was_subscribed', False)
    
    # Check current subscription status
    is_now_subscribed = await joinchat(call.message.chat.id)
    
    if is_now_subscribed:
        # Only give bonus if user wasn't subscribed before and has a valid referrer
        if not was_previously_subscribed and user.ref_id != 0 and user.ref_id != call.message.chat.id:
            referrer = await sync_to_async(Users.objects.filter(user_id=user.ref_id).first)()
            if referrer:
                # Mark user as having been counted for referral bonus
                user.was_subscribed = True
                await sync_to_async(user.save)()
                
                referrer.balance += 500  # Add 500 som to referrer's balance
                await sync_to_async(referrer.save)()
                
                # Notify referrer about the bonus
                bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
                try:
                    await bot.send_message(
                        chat_id=user.ref_id,
                        text=f"<b>🎉 Tabriklaymiz! Sizning do'stingiz botga qo'shildi va kanallarga obuna bo'ldi.\n\n💰 Sizning hisobingizga 500 so'm qo'shildi!</b>"
                    )
                except Exception as e:
                    logging.error(f"Error sending message to referrer: {e}")
        
        await call.message.answer(text=f"<b>👋 Assalomu alaykum {call.from_user.full_name}.\n\n🏘 Asosiy bo'limdasiz.</b>", reply_markup=main(user.pk))

@dp.message(F.text == "📊 Balansim")
async def show_balance(message: Message):
    user = await sync_to_async(Users.objects.filter(user_id=message.from_user.id).first)()
    
    if not user:
        return
    
    await message.answer(
        text=f"<b>💰 Sizning balansingiz: {user.balance} so'm</b>",
        reply_markup=balance_keyboard()
    )

@dp.callback_query(F.data == "my_gifts")
async def show_gifts(call: CallbackQuery):
    user = await sync_to_async(Users.objects.filter(user_id=call.message.chat.id).first)()
    
    if not user:
        await call.answer("Ma'lumotlar topilmadi")
        return
    
    # Get gifts received by user
    gifts_received = await sync_to_async(lambda: list(SovgaOlganlar.objects.filter(user=user).select_related('gift')))()
    
    if not gifts_received:
        await call.message.edit_text(
            text="<b>🎁 Siz hali hech qanday sovg'a olmadingiz.</b>",
            reply_markup=back_to_balance()
        )
        return
    
    gifts_text = "<b>🎁 Olgan sovg'alaringiz:</b>\n\n"
    for i, gift_received in enumerate(gifts_received, 1):
        gifts_text += f"{i}. {gift_received.gift.name} - {gift_received.created.strftime('%d.%m.%Y')}\n"
    
    await call.message.edit_text(
        text=gifts_text,
        reply_markup=back_to_balance()
    )

@dp.callback_query(F.data == "back_to_balance")
async def back_to_balance_menu(call: CallbackQuery):
    user = await sync_to_async(Users.objects.filter(user_id=call.message.chat.id).first)()
    
    if not user:
        await call.answer("Ma'lumotlar topilmadi")
        return
    
    await call.message.edit_text(
        text=f"<b>💰 Sizning balansingiz: {user.balance} so'm</b>",
        reply_markup=balance_keyboard()
    )

@dp.message(F.text == "💰 Pul ishlash")
async def earn_money(message: Message):
    user = await sync_to_async(Users.objects.filter(user_id=message.from_user.id).first)()
    
    if not user:
        return
    
    bot = await Bot(token=BOT_TOKEN).get_me()
    
    await message.answer(
        text=f"<b>💰 Pul ishlash bo'limi\n\n"
             f"Do'stlaringizni taklif qiling va har bir taklif qilingan do'stingiz uchun 500 so'm oling!\n\n"
             f"Sizning takliflar sonigiz: {user.ref} ta\n"
             f"Sizning referral havolangiz:\n"
             f"https://t.me/{bot.username}?start={user.user_id}</b>",
        reply_markup=referral_keyboard(bot.username, user.user_id)
    )

@dp.callback_query(F.data == "ref_stats")
async def referral_statistics(call: CallbackQuery):
    user = await sync_to_async(Users.objects.filter(user_id=call.message.chat.id).first)()
    
    if not user:
        await call.answer("Ma'lumotlar topilmadi")
        return
    
    # Calculate total earnings from referrals
    total_earnings = user.ref * 500
    
    await call.message.edit_text(
        text=f"<b>📊 Referral statistika\n\n"
             f"Umumiy takliflar soni: {user.ref} ta\n"
             f"Referallardan ishlangan pul: {total_earnings} so'm</b>",
        reply_markup=back_to_main()
    )

@dp.callback_query(F.data == "back_to_main")
async def back_to_main_menu(call: CallbackQuery):
    user = await sync_to_async(Users.objects.filter(user_id=call.message.chat.id).first)()
    
    await call.message.delete()
    await call.message.answer(
        text=f"<b>🏘 Asosiy bo'limdasiz.</b>",
        reply_markup=main(user.pk)
    )


async def user_aylanishlar():
    import asyncio
    import datetime
    while True:
        if datetime.datetime.now().hour == 0 and datetime.datetime.now().minute == 0:
            users = await sync_to_async(list)(Users.objects.all())
            for i in users:
                i.rotations = 3
                await sync_to_async(i.save)()
            await asyncio.sleep(60)