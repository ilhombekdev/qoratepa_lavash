from aiogram import Dispatcher, Bot, types, F
from aiogram.fsm.context import FSMContext
from aiogram.filters.state import StateFilter
from aiogram.types import Message
from keyboards import step_one_order, to_main_menu, location_menu, admin_menu, odamlar_menu, phone_btn
from states import AddUserState, AddCategoryState, AddProductState, AddCartState, OrderState, AdState
from inline_keyboards import start_order_keyboard, get_categories_keyboard, get_products_keyboard, add_to_cart_btn, get_buyurtma_button, order_delivered_btn
from database import Database
from geopy.distance import geodesic
import uuid, os, asyncio

bot = Bot(token="8318974526:AAHRPekENXBB1U9NwmSSaxhXHU5v8cdkAJc")
dp = Dispatcher()
db = Database()

ADMINS = [5939452055, 23151535]

OQTEPA_BRANCHES = [
    {"name": "Qoratepa Lavash Chilonzor", "coords": (41.2855, 69.2042)},
    {"name": "Qoratepa Lavash Yunusobod", "coords": (41.3541, 69.2862)},
    {"name": "Qoratepa Lavash Sergeli", "coords": (41.2367, 69.2164)},
    {"name": "Qoratepa Lavash Mirzo Ulugbek", "coords": (41.3233, 69.3265)},
]

# ---------------- Скачивание фото ----------------
async def download_photo(file_id: str, bot: Bot, save_dir: str = "images") -> str:
    file = await bot.get_file(file_id)
    ext = file.file_path.split(".")[-1]
    file_name = f"{uuid.uuid4()}.{ext}"
    os.makedirs(save_dir, exist_ok=True)
    destination = os.path.join(save_dir, file_name)
    await bot.download_file(file.file_path, destination)
    return destination

@dp.message(F.text=='/reklama')
async def reklama_handler(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if user_id in ADMINS:
        await message.answer("Reklama uchun rasm kiriting: ")
        await state.set_state(AdState.image)

@dp.message(AdState.image)
async def nimasansd(message: types.Message, state: FSMContext):
    file_id = message.photo[-1].file_id
    photo = await download_photo(file_id, bot)
    print(photo)
    await state.update_data(image=photo)
    await message.answer("Reklama uchun text kiriting: ")
    await state.set_state(AdState.text)

@dp.message(AdState.text)
async def nimasansd(message: types.Message, state: FSMContext):
    text = message.text
    data = await state.get_data()
    image_url = data['image']
    image = types.FSInputFile(image_url)
    for user in db.get_user_ids():
        await bot.send_photo(chat_id=user[0], photo=image, caption=text)
    state.clear()

# ---------------- Старт ----------------
@dp.message(F.text == '/start')
async def start(message: Message, state: FSMContext):
    user_id = message.from_user.id
    await state.clear()
    db.clear_cart(user_id)

    if user_id in ADMINS:
        await message.answer("Assalamu alaykum, Admin 👋", reply_markup=admin_menu)
    else:
        await message.answer("Оформим ваш заказ вместе? 🤗")
        await message.answer("Выберите одно из следующих:", reply_markup=start_order_keyboard())

@dp.message(F.text.in_(['⬅️ Назад', '⬅️ Главное меню']))
async def go_back(message: Message, state: FSMContext):
    user_id = message.from_user.id
    await state.clear()
    db.clear_cart(user_id)

    await message.answer("Оформим ваш заказ вместе? 🤗", reply_markup=to_main_menu)
    await message.answer(
        "Для заказа нажмите 🛒 Начать заказ\nOqtepa Lavash menu",
        reply_markup=start_order_keyboard()
    )

@dp.message(F.text=='Add category')
async def add_category_handler(message: types.Message, state: FSMContext):
    if message.from_user.id in ADMINS:
        await message.answer("Yangi Category nomini kitiring")
        await state.set_state(AddCategoryState.category_name)
    else:
        print("Qaysidir bot admin panelga kirib oldi")

@dp.message(AddCategoryState.category_name)
async def add_category_handler(message: types.Message, state: FSMContext):
    name = message.text
    db.add_category(name)
    await message.answer(f"Yangi {name} kategoriyasi qo'shildi")
    await state.clear()

@dp.message(F.text == 'Add product')
async def add_product_handler(message: types.Message, state: FSMContext):
    if message.from_user.id in ADMINS:
        categories = db.get_categories()
        if not categories:
            await message.answer("Iltimos avval kategoriya qo'shing")
            return
        keyboard = get_categories_keyboard()
        await message.answer("Iltimos kategoriyani tanlang", reply_markup=keyboard)
        await state.set_state(AddProductState.category_id)
    else:
        print("Qaysidir bot admin panelga kirib oldi")

@dp.callback_query(AddProductState.category_id)
async def category_chosen_handler(callback_query: types.CallbackQuery, state: FSMContext):
    category_id = int(callback_query.data.split("_")[1])
    await state.update_data(category_id=category_id)
    await callback_query.message.answer("Mahsulot nomini kiriting")
    await state.set_state(AddProductState.product_name)

@dp.message(AddProductState.product_name)
async def product_name_handler(message: types.Message, state: FSMContext):
    product_name = message.text
    await state.update_data(product_name=product_name)
    await message.answer("Mahsulot narxini kiriting")
    await state.set_state(AddProductState.product_price)

@dp.message(AddProductState.product_price)
async def product_price_handler(message: types.Message, state: FSMContext):
    product_price = float(message.text)
    await state.update_data(product_price=product_price)
    await message.answer("Mahsulot rasmini yuboring")
    await state.set_state(AddProductState.product_image)

@dp.message(AddProductState.product_image, F.photo)
async def product_image_handler(message: types.Message, state: FSMContext):
    file_id = message.photo[-1].file_id
    photo = await download_photo(file_id, bot)
    print(photo)
    await state.update_data(image=photo)
    data = await state.get_data()
    category_id = data['category_id']
    product_name = data['product_name']
    product_price = data['product_price']

    db.add_product(category_id, product_name, product_price, photo)
    await message.answer(f"{product_name} nomli mahsulot qo'shildi")
    await state.clear()    

# ---------------- Начало заказа ----------------
@dp.callback_query(F.data == "start_order")
async def handle_start_order(callback: types.CallbackQuery, state: FSMContext):
    categories = db.get_categories()
    if categories:
        await callback.message.answer("Kategoriya tanlang:", reply_markup=get_categories_keyboard())
        await state.set_state(AddCartState.category)
    else:
        await callback.message.answer("Hozircha kategoriya mavjud emas.")
    await callback.answer()

# ---------------- Категории и продукты ----------------
@dp.callback_query(F.data.startswith('category_'), StateFilter(AddCartState.category))
async def show_products_callback(call: types.CallbackQuery, state: FSMContext):
    category_id = int(call.data.split('_')[1])
    await call.message.answer("Mahsulotlardan birini tanlang:", reply_markup=get_products_keyboard(category_id))
    await state.set_state(AddCartState.product)

@dp.callback_query(F.data.startswith('product_'), StateFilter(AddCartState.product))
async def show_product_details_callback(call: types.CallbackQuery, state: FSMContext):
    product_id = int(call.data.split("_")[1])
    product = db.get_product(product_id)
    image = types.FSInputFile(product[4])
    caption = f"Nom: {product[2]}\nNarx: {product[3]} so'm"
    await call.message.answer_photo(photo=image, caption=caption, reply_markup=add_to_cart_btn(product_id))
    await state.set_state(AddCartState.add_to_cart)

# ---------------- Количество и корзина ----------------
@dp.callback_query(F.data.startswith('plus_'))
async def increase_quantity(call: types.CallbackQuery):
    product_id, count = map(int, call.data.split("_")[1:3])
    count += 1
    await call.message.edit_reply_markup(reply_markup=add_to_cart_btn(product_id, count))

@dp.callback_query(F.data.startswith('minus_'))
async def decrease_quantity(call: types.CallbackQuery):
    product_id, count = map(int, call.data.split("_")[1:3])
    if count > 1: count -= 1
    await call.message.edit_reply_markup(reply_markup=add_to_cart_btn(product_id, count))

@dp.callback_query(F.data.startswith('add_to_cart_'), StateFilter(AddCartState.add_to_cart))
async def add_to_cart_handler(call: types.CallbackQuery, state: FSMContext):
    product_id = int(call.data.split("_")[3])
    count = int(call.message.reply_markup.inline_keyboard[0][1].text)
    product = db.get_product(product_id)
    total_price = product[3] * count
    db.add_cart_item(call.from_user.id, product_id, count, total_price)
    await call.message.answer(f"✅ Mahsulot savatchaga qo'shildi: {count} ta, jami: {total_price} so'm", reply_markup=odamlar_menu)
    await state.clear()

# ---------------- Просмотр корзины ----------------
@dp.message(F.text == "Savatcha")
async def show_cart(message: Message, state: FSMContext):
    user_id = message.from_user.id
    cart_items = db.get_cart_items(user_id)
    if not cart_items:
        await message.answer("🛒 Savatchangiz bo‘sh.")
        return

    total_price = sum(item[4] for item in cart_items)
    text = "🛒 <b>Sizning savatchangiz:</b>\n\n"
    for item in cart_items:
        product = db.get_product(item[2])
        text += f"📦 <b>{product[2]}</b>\nSoni: {item[3]}\nNarxi: {product[3]:,} so‘m\nJami: {item[4]:,} so‘m\n\n"
    text += f"💰 <b>Umumiy summa:</b> {total_price:,} so‘m"
    await message.answer(text, parse_mode="HTML", reply_markup=get_buyurtma_button(total_price))

# ---------------- Оформление заказа ----------------
@dp.callback_query(F.data.startswith("buyurtma_"))
async def start_order(call: types.CallbackQuery, state: FSMContext):
    total_price = int(call.data.split("_")[1])
    await state.update_data(total_price=total_price)
    await call.message.answer("Ismingizni kiriting:")
    await state.set_state(OrderState.ism)

@dp.message(OrderState.ism)
async def order_name(message: Message, state: FSMContext):
    await state.update_data(ism=message.text)
    await message.answer("Iltimos, telefon raqamingizni ulashing:", reply_markup=phone_btn)
    await state.set_state(OrderState.phone)

@dp.message(OrderState.phone, F.contact)
async def order_phone(message: Message, state: FSMContext):
    phone = message.contact.phone_number
    user_id = message.from_user.id
    db.add_user(user_id, username=message.from_user.username, phone=phone)
    await message.answer("🚶 Samovoz yoki 🛵 Доставка?", reply_markup=step_one_order)
    await state.set_state(OrderState.type)

@dp.message(OrderState.type)
async def order_type(message: Message, state: FSMContext):
    order_type = "pickup" if message.text == "🚶 Самовывоз" else "delivery"
    await state.update_data(order_type=order_type)
    await message.answer("📍 Iltimos, lokatsiyangizni yuboring:", reply_markup=location_menu)
    await state.set_state(OrderState.location)

@dp.message(OrderState.location, F.location)
async def handle_location(message: Message, state: FSMContext):
    user_coords = (message.location.latitude, message.location.longitude)
    await state.update_data(user_coords=user_coords)
    data = await state.get_data()
    order_type = data.get("order_type")
    user_id = message.from_user.id

    # Создаём заказ в базе
    order_id = db.create_order(user_id, total_price=data.get("total_price"), order_type=order_type)

    if order_type == "pickup":
        nearest_branch = min(OQTEPA_BRANCHES, key=lambda x: geodesic(user_coords, x["coords"]).meters)
        distance = geodesic(user_coords, nearest_branch["coords"]).meters
        
        await message.answer(
            f"✅ Eng yaqin filial: <b>{nearest_branch['name']}</b>\n"
            f"Masofa: ~{int(distance)} metr",
            parse_mode="HTML",
            reply_markup=order_delivered_btn(order_id)  # кнопка "Заказ получен"
        )
        await message.answer_location(
            latitude=nearest_branch["coords"][0],
            longitude=nearest_branch["coords"][1]
        )

    else:  # доставка
        db.update_location(user_id, *user_coords)
        await message.answer(
            "✅ Lokatsiya saqlandi! Kur’er sizga tez orada yetib boradi.",
            reply_markup=order_delivered_btn(order_id)  # кнопка "Заказ получен"
        )

@dp.callback_query(F.data.startswith("delivered_"))
async def confirm_delivery(call: types.CallbackQuery):
    order_id = int(call.data.split("_")[1])
    db.mark_order_delivered(order_id)  # обновляем статус в базе
    await call.message.edit_reply_markup()  # убираем кнопку
    await call.message.answer("✅ Заказ отмечен как полученный!")
    await call.answer()

# ---------------- Запуск бота ----------------
async def main():
    print("Bot ishlayapdi...")
    await dp.start_polling(bot)

if __name__ == '__main__':
    db.create_tables()
    asyncio.run(main())
