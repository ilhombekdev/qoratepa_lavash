from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

phone_btn = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Share Phone Number", request_contact=True)]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)

admin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text='Add category'),
            KeyboardButton(text='Add product')
        ]
    ], resize_keyboard=True
)

step_one_order = ReplyKeyboardMarkup(
    keyboard=[
        [
                KeyboardButton(text="🛵 Доставка"),
                KeyboardButton(text="🚶 Самовывоз")
        ],
        [
                KeyboardButton(text="⬅️ Назад")
        ]
    ], resize_keyboard=True
)

to_main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
                KeyboardButton(text="⬅️ Главное меню")
        ]
    ], resize_keyboard=True
)

location_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📍 Отправить геолокацию", request_location=True)
        ],
        [
                KeyboardButton(text="⬅️ Назад")
        ]
    ], resize_keyboard=True
)

odamlar_menu = ReplyKeyboardMarkup(
    keyboard=[
        [
                KeyboardButton(text="Maxsulotlar"),
                KeyboardButton(text="Savatcha"),
                KeyboardButton(text="Buyurtmalarim")
        ]
    ], resize_keyboard=True
)