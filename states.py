from aiogram.fsm.state import StatesGroup, State

class AddUserState(StatesGroup):
    phone_number = State()

class AddCategoryState(StatesGroup):
    category_name = State()

class AddProductState(StatesGroup):
    category_id = State()
    product_name = State()
    product_price = State()
    product_image = State()

class AdState(StatesGroup):
    image = State()
    text = State()

class AddCartState(StatesGroup):
    category = State()
    product = State()
    add_to_cart = State()

class OrderState(StatesGroup):
    ism = State()      
    phone = State()     
    type = State()   
    location = State() 
