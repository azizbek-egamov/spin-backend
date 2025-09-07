from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder
from core.settings import DOMAIN

def main(id: int):
    main = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="🎁 Sovga olish", web_app=WebAppInfo(url=f"{DOMAIN}?user={id}")),
            ],
            [KeyboardButton(text="📊 Balansim"), KeyboardButton(text="💰 Pul ishlash")],
        ],
        resize_keyboard=True,
    )
    return main

def referral_keyboard(bot_username, user_id):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔗 Do'stlarni taklif qilish",
                    url=f"https://t.me/share/url?url=https://t.me/{bot_username}?start={user_id}"
                )
            ],
            [
                InlineKeyboardButton(text="📊 Takliflar statistikasi", callback_data="ref_stats")
            ]
        ]
    )
    return keyboard

def balance_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🎁 Olgan sovg'alaringiz", callback_data="my_gifts")
            ],
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_main")
            ]
        ]
    )
    return keyboard

def back_to_main():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🔙 Orqaga", callback_data="back_to_main")
            ]
        ]
    )
    return keyboard

def back_to_balance():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🔙 Balansga qaytish", callback_data="back_to_balance")
            ]
        ]
    )
    return keyboard

