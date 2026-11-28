import base64
import json
import os
import sqlite3
from datetime import datetime
from flask import Flask, request, redirect, url_for, session, render_template_string, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "adraschi-amaki-secret-2026")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "adraschi_amaki.db")

ADMIN_PASS_1 = os.environ.get("ADMIN_PASS_1", "MASAXA20122015")
ADMIN_PASS_2 = os.environ.get("ADMIN_PASS_2", "2580")

TRANSLATIONS = {
    "uz": {
        "catalog": "Katalog",
        "news": "Yangiliklar",
        "cart": "Savatcha",
        "about": "Biz haqimizda",
        "all": "Barchasi",
        "loading": "Yuklanmoqda...",
        "empty_cat": "Bu bo'limda hozircha mahsulot topilmadi.",
        "empty_news": "Hozircha yangiliklar yo'q.",
        "empty_cart_title": "Savatchangiz hozircha bo'sh",
        "empty_cart_desc": "Katalogdan mato yoki kiyim tanlab, miqdorini belgilang.",
        "go_catalog": "Katalogga o'tish",
        "add_to_cart": "Savatchaga qo'shish",
        "guide_btn": "Yo'riqnomani ko'rish",
        "order_btn": "Buyurtmani rasmiylashtirish",
        "copy_btn": "Nusxa olish",
    },
    "ru": {
        "catalog": "Каталог",
        "news": "Новости",
        "cart": "Корзина",
        "about": "О нас",
        "all": "Все",
        "loading": "Загрузка...",
        "empty_cat": "В этом разделе пока нет товаров.",
        "empty_news": "Пока новостей нет.",
        "empty_cart_title": "Ваша корзина пока пуста",
        "empty_cart_desc": "Выберите ткань или одежду в каталоге и укажите количество.",
        "go_catalog": "Перейти в каталог",
        "add_to_cart": "В корзину",
        "guide_btn": "Посмотреть инструкцию",
        "order_btn": "Оформить заказ",
        "copy_btn": "Скопировать",
    },
    "en": {
        "catalog": "Catalog",
        "news": "News",
        "cart": "Cart",
        "about": "About Us",
        "all": "All",
        "loading": "Loading...",
        "empty_cat": "No products found in this section yet.",
        "empty_news": "No news yet.",
        "empty_cart_title": "Your cart is currently empty",
        "empty_cart_desc": "Pick fabric or clothing from the catalog and set the quantity.",
        "go_catalog": "Go to Catalog",
        "add_to_cart": "Add to Cart",
        "guide_btn": "View Guide",
        "order_btn": "Place Order",
        "copy_btn": "Copy",
    },
}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def setup():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS admin_auth (
            id INTEGER PRIMARY KEY CHECK (id IN (1, 2)),
            role TEXT NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            parent_id INTEGER,
            is_exclusive INTEGER DEFAULT 0,
            access_code TEXT DEFAULT '',
            icon TEXT DEFAULT '🧵'
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category_id INTEGER,
            subcategory_name TEXT DEFAULT 'Kichik bo''limsiz',
            price INTEGER NOT NULL,
            sale_price INTEGER,
            unit TEXT DEFAULT 'Metrda',
            color TEXT DEFAULT 'Zumrad',
            images_json TEXT DEFAULT '[]',
            created_at TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS news_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            contact TEXT NOT NULL,
            channel TEXT NOT NULL,
            items_summary TEXT NOT NULL,
            total_price INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS site_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS stats (
            key TEXT PRIMARY KEY,
            val INTEGER NOT NULL
        )
    """)

    users = [
        (1, "super_admin", generate_password_hash(ADMIN_PASS_1)),
        (2, "staff_admin", generate_password_hash(ADMIN_PASS_2)),
    ]
    for uid, role, p_hash in users:
        c.execute("""
            INSERT INTO admin_auth (id, role, password_hash)
            VALUES (?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                role = excluded.role,
                password_hash = excluded.password_hash
        """, (uid, role, p_hash))

    c.execute("SELECT COUNT(*) FROM categories")
    if c.fetchone()[0] == 0:
        cats = [
            ("Adras matolar", None, 0, "", "🧵"),
            ("Milliy kiyimlar", None, 0, "", "👗"),
            ("Uskuna & Inkubator", None, 0, "", "⚙️"),
            ("3D & Vizual ishlar", None, 1, "2580", "🎨"),
        ]
        c.executemany("""
            INSERT INTO categories (name, parent_id, is_exclusive, access_code, icon)
            VALUES (?, ?, ?, ?, ?)
        """, cats)

    c.execute("SELECT id FROM categories WHERE is_exclusive = 0 LIMIT 1")
    first_cat = c.fetchone()
    first_cat_id = first_cat["id"] if first_cat else 1

    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        sample_products = [
            (
                "Bahor Adras",
                first_cat_id,
                "Qo'lda to'qilgan",
                120000,
                98000,
                "Metrda",
                "Zumrad",
                '["https://images.unsplash.com/photo-1528459801416-a9e53bbf4e17?auto=format&fit=crop&w=800&q=80"]',
                datetime.utcnow().isoformat()
            ),
            (
                "Marg'ilon Shoyi-Adras",
                first_cat_id,
                "Eksklyuziv mato",
                165000,
                None,
                "Metrda",
                "Tilla / Binafsha",
                '["https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=800&q=80"]',
                datetime.utcnow().isoformat()
            ),
        ]
        c.executemany("""
            INSERT INTO products (name, category_id, subcategory_name, price, sale_price, unit, color, images_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_products)

    c.execute("SELECT COUNT(*) FROM news_posts")
    if c.fetchone()[0] == 0:
        c.execute("""
            INSERT INTO news_posts (title, body, created_at)
            VALUES (?, ?, ?)
        """, (
            "Adraschi Amaki Mini App tayyor",
            "Katalog, savatcha, yangiliklar va admin boshqaruv paneli to'liq ishga tushirildi.",
            datetime.utcnow().isoformat()
        ))

    default_meta = {
        "brand_name": "Adraschi Amaki",
        "subtitle": "Milliy matolar va kiyimlar",
        "description": "
