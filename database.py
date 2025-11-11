import sqlite3

class Database:
    def __init__(self):
        # check_same_thread=False — позволяет работать с БД из разных потоков (Aiogram использует асинхронность)
        self.con = sqlite3.connect('shop.db', check_same_thread=False)
        self.cursor = self.con.cursor()

        # Включаем поддержку внешних ключей (Foreign Keys)
        self.cursor.execute("PRAGMA foreign_keys = ON;")

    def create_tables(self):
        # --- Пользователи ---
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id VARCHAR(15) UNIQUE,
            username VARCHAR(255) NULL,
            phone VARCHAR(20),
            latitude REAL,
            longitude REAL
        );
        """)

        # --- Категории ---
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(255) UNIQUE
        );
        """)

        # --- Продукты ---
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER,
            name VARCHAR(255),
            price FLOAT,
            image VARCHAR(255),
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
        );
        """)

        # --- Корзина ---
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS cart(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id VARCHAR(15),
            product_id INTEGER,
            count INTEGER DEFAULT 1,
            total_price INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        );
        """)

        # --- Заказы ---
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id VARCHAR(15),
            ism VARCHAR(255) NULL,
            telefon VARCHAR(20) NULL,
            manzil TEXT NULL,
            total_price REAL,
            order_type TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );
        """)

        self.con.commit()

    # ---------------- Пользователи ----------------
    def add_user(self, user_id, username=None, phone=None):
        self.cursor.execute(
            "INSERT OR IGNORE INTO users (user_id, username, phone) VALUES (?, ?, ?)",
            (user_id, username, phone)
        )
        self.con.commit()

    def get_user(self, user_id):
        self.cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        return self.cursor.fetchone()

    def update_location(self, user_id, latitude, longitude):
        if not self.get_user(user_id):
            self.add_user(user_id)
        self.cursor.execute(
            "UPDATE users SET latitude=?, longitude=? WHERE user_id=?",
            (latitude, longitude, user_id)
        )
        self.con.commit()

    def get_user_ids(self):
        """Возвращает список всех user_id для рассылки рекламы"""
        self.cursor.execute("SELECT user_id FROM users")
        return self.cursor.fetchall()

    # ---------------- Категории и продукты ----------------
    def add_category(self, name):
        self.cursor.execute("INSERT OR IGNORE INTO categories (name) VALUES (?)", (name,))
        self.con.commit()

    def get_categories(self):
        self.cursor.execute("SELECT * FROM categories")
        return self.cursor.fetchall()

    def add_product(self, category_id, name, price, photo_path):
        self.cursor.execute(
            "INSERT INTO products (category_id, name, price, image) VALUES (?, ?, ?, ?)",
            (category_id, name, price, photo_path)
        )
        self.con.commit()

    def get_products_by_category(self, category_id):
        self.cursor.execute("SELECT * FROM products WHERE category_id = ?", (category_id,))
        return self.cursor.fetchall()

    def get_product(self, product_id):
        self.cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        return self.cursor.fetchone()

    # ---------------- Корзина ----------------
    def add_cart_item(self, user_id, product_id, count, total_price):
        self.cursor.execute(
            "SELECT count, total_price FROM cart WHERE user_id = ? AND product_id = ?",
            (user_id, product_id)
        )
        existing = self.cursor.fetchone()

        if existing:
            new_count = existing[0] + count
            new_total_price = existing[1] + total_price
            self.cursor.execute(
                "UPDATE cart SET count = ?, total_price = ? WHERE user_id = ? AND product_id = ?",
                (new_count, new_total_price, user_id, product_id)
            )
        else:
            self.cursor.execute(
                "INSERT INTO cart (user_id, product_id, count, total_price) VALUES (?, ?, ?, ?)",
                (user_id, product_id, count, total_price)
            )
        self.con.commit()

    def get_cart_items(self, user_id):
        self.cursor.execute("SELECT * FROM cart WHERE user_id = ?", (user_id,))
        return self.cursor.fetchall()

    def clear_cart(self, user_id):
        self.cursor.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
        self.con.commit()

    # ---------------- Заказы ----------------
    def create_order(self, user_id, total_price, order_type):
        """Создает заказ и возвращает его ID"""
        self.cursor.execute(
            "INSERT INTO orders (user_id, total_price, order_type) VALUES (?, ?, ?)",
            (user_id, total_price, order_type)
        )
        self.con.commit()
        return self.cursor.lastrowid

    def mark_order_delivered(self, order_id):
        """Отмечает заказ как доставленный"""
        self.cursor.execute(
            "UPDATE orders SET status='delivered' WHERE id = ?",
            (order_id,)
        )
        self.con.commit()

    # ---------------- Закрытие соединения ----------------
    def close(self):
        self.con.close()


# --- Пример использования ---
if __name__ == "__main__":
    db = Database()
    db.create_tables()
    print("✅ База данных успешно готова к работе!")
