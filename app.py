import os
import sqlite3
from datetime import datetime
from flask import Flask, request, redirect, url_for, session, render_template_string, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "adraschi-amaki-secret-key-2026")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "adraschi_amaki.db")

ADMIN_PASS_1 = os.environ.get("ADMIN_PASS_1", "MASAXA20122015")
ADMIN_PASS_2 = os.environ.get("ADMIN_PASS_2", "2580")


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
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name_uz TEXT NOT NULL,
            name_ru TEXT NOT NULL,
            name_en TEXT NOT NULL,
            price INTEGER NOT NULL,
            image_url TEXT NOT NULL,
            description_uz TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone_or_contact TEXT NOT NULL,
            channel TEXT NOT NULL,
            items_summary TEXT NOT NULL,
            total_price INTEGER NOT NULL,
            created_at TEXT NOT NULL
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

    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        sample_products = [
            (
                "Qo‘lda to‘qilgan Adras mato",
                "Адрас ручной работы",
                "Handwoven Adras Fabric",
                120000,
                "https://images.unsplash.com/photo-1528459801416-a9e53bbf4e17?auto=format&fit=crop&w=800&q=80",
                "An'anaviy marg‘ilon adras matosi, sifatli va tabiiy.",
                datetime.utcnow().isoformat()
            ),
            (
                "Adras milliy ko‘ylak / libos",
                "Национальное платье из адраса",
                "National Adras Dress",
                350000,
                "https://images.unsplash.com/photo-1583391733956-6c78276477e2?auto=format&fit=crop&w=800&q=80",
                "Zamonaviy va milliy uslubdagi nafis libos.",
                datetime.utcnow().isoformat()
            ),
        ]
        c.executemany("""
            INSERT INTO products (name_uz, name_ru, name_en, price, image_url, description_uz, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, sample_products)

    conn.commit()
    conn.close()


def get_lang():
    lang = request.args.get("lang") or session.get("lang") or "uz"
    if lang not in ("uz", "ru", "en"):
        lang = "uz"
    session["lang"] = lang
    return lang


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="{{ lang }}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Adraschi amaki</title>
  <style>
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body { margin: 0; background: #f6f7f9; color: #18181b; }
    header {
      background: #111827; color: #fff; padding: 14px 18px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
    }
    .brand { font-size: 20px; font-weight: 700; text-decoration: none; color: #fff; }
    .nav a { color: #e5e7eb; text-decoration: none; margin-left: 12px; font-size: 14px; }
    .container { max-width: 1040px; margin: 20px auto; padding: 0 14px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }
    .card {
      background: #fff; border-radius: 12px; padding: 14px;
      box-shadow: 0 2px 10px rgba(0,0,0,0.06); display: flex; flex-direction: column; justify-content: space-between;
    }
    .card img { width: 100%; height: 180px; object-fit: cover; border-radius: 8px; background: #e5e7eb; }
    .price { font-weight: 700; color: #0f766e; margin: 8px 0; font-size: 16px; }
    button, .btn {
      background: #111827; color: #fff; border: none; padding: 10px 14px;
      border-radius: 8px; cursor: pointer; font-size: 14px; text-decoration: none; display: inline-block;
    }
    button.secondary { background: #374151; }
    input, select, textarea {
      width: 100%; padding: 10px; margin: 6px 0 12px; border: 1px solid #d1d5db; border-radius: 8px; font-size: 14px;
    }
    .box { background: #fff; padding: 18px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.06); margin-bottom: 18px; }
    .msg { padding: 10px 14px; border-radius: 8px; background: #dcfce7; color: #166534; margin-bottom: 14px; }
    .err { padding: 10px 14px; border-radius: 8px; background: #fee2e2; color: #991b1b; margin-bottom: 14px; }
    table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px; overflow: hidden; }
    th, td { padding: 10px; border-bottom: 1px solid #e5e7eb; text-align: left; font-size: 13px; }
  </style>
</head>
<body>
<header>
  <a class="brand" href="{{ url_for('home', lang=lang) }}">Adraschi amaki</a>
  <div class="nav">
    <a href="{{ url_for('home', lang='uz') }}">UZ</a>
    <a href="{{ url_for('home', lang='ru') }}">RU</a>
    <a href="{{ url_for('home', lang='en') }}">EN</a>
    <a href="{{ url_for('admin') }}">Admin</a>
  </div>
</header>

<div class="container">
  {% if message %}<div class="msg">{{ message }}</div>{% endif %}
  {% if error %}<div class="err">{{ error }}</div>{% endif %}

  {% if page == 'home' %}
    <h2>
      {% if lang == 'ru' %}Каталог товаров
      {% elif lang == 'en' %}Products Catalog
      {% else %}Mahsulotlar katalogi{% endif %}
    </h2>
    <div class="grid">
      {% for p in products %}
      <div class="card">
        <div>
          <img src="{{ p['image_url'] }}" alt="product" />
          <h3>
            {% if lang == 'ru' %}{{ p['name_ru'] }}
            {% elif lang == 'en' %}{{ p['name_en'] }}
            {% else %}{{ p['name_uz'] }}{% endif %}
          </h3>
          <p style="font-size: 13px; color: #4b5563;">{{ p['description_uz'] }}</p>
        </div>
        <div>
          <div class="price">{{ "{:,}".format(p['price']).replace(",", " ") }} UZS</div>
          <form method="post" action="{{ url_for('create_order') }}">
            <input type="hidden" name="product_name" value="{{ p['name_uz'] }}" />
            <input type="hidden" name="price" value="{{ p['price'] }}" />
            <input type="text" name="customer_name" placeholder="Ismingiz / Ваше имя" required />
            <input type="text" name="phone_or_contact" placeholder="Telefon yoki @username" required />
            <select name="channel">
              <option value="Telegram">Telegram</option>
              <option value="Instagram">Instagram</option>
            </select>
            <button type="submit" style="width: 100%;">
              {% if lang == 'ru' %}Заказать
              {% elif lang == 'en' %}Order Now
              {% else %}Buyurtma berish{% endif %}
            </button>
          </form>
        </div>
      </div>
      {% endfor %}
    </div>

    {% if last_order %}
    <div class="box" style="margin-top: 20px;">
      <h3>Buyurtma ma'lumoti</h3>
      <textarea id="orderText" rows="4" readonly>{{ last_order }}</textarea>
      <button type="button" onclick="copyOrder()">Nusxa olish (Copy)</button>
      <a class="btn secondary" href="https://t.me" target="_blank">Telegramga o‘tish</a>
      <a class="btn secondary" href="https://instagram.com" target="_blank">Instagramga o‘tish</a>
    </div>
    <script>
      function copyOrder() {
        const el = document.getElementById("orderText");
        el.select();
        el.setSelectionRange(0, 99999);
        if (navigator.clipboard && window.isSecureContext) {
          navigator.clipboard.writeText(el.value).catch(() => document.execCommand("copy"));
        } else {
          document.execCommand("copy");
        }
        alert("Nusxa olindi!");
      }
    </script>
    {% endif %}

  {% elif page == 'login' %}
    <div class="box" style="max-width: 420px; margin: 30px auto;">
      <h2>Admin kirish</h2>
      <form method="post" action="{{ url_for('admin') }}">
        <label>Parol</label>
        <input type="password" name="password" placeholder="Parolni kiriting" required />
        <button type="submit" style="width: 100%;">Kirish</button>
      </form>
    </div>

  {% elif page == 'admin' %}
    <div class="box">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
        <div>
          <h2>Admin panel</h2>
          <p style="margin:0; color:#4b5563;">Rol: <strong>{{ admin_role }}</strong></p>
        </div>
        <a class="btn secondary" href="{{ url_for('logout') }}">Chiqish</a>
      </div>
    </div>

    <div class="box">
      <h3>Yangi mahsulot qo‘shish</h3>
      <form method="post" action="{{ url_for('add_product') }}">
        <input type="text" name="name_uz" placeholder="Nomi (O‘zbekcha)" required />
        <input type="text" name="name_ru" placeholder="Название (Русский)" required />
        <input type="text" name="name_en" placeholder="Name (English)" required />
        <input type="number" name="price" placeholder="Narxi (so'mda, masalan: 150000)" required />
        <input type="url" name="image_url" placeholder="Rasm havolasi (https://...)" required />
        <input type="text" name="description_uz" placeholder="Qisqacha tavsif" />
        <button type="submit">Saqlash</button>
      </form>
    </div>

    <div class="box">
      <h3>Mahsulotlar ({{ products|length }})</h3>
      <table>
        <thead>
          <tr><th>ID</th><th>Nomi</th><th>Narxi</th><th>Amal</th></tr>
        </thead>
        <tbody>
          {% for p in products %}
          <tr>
            <td>{{ p['id'] }}</td>
            <td>{{ p['name_uz'] }}</td>
            <td>{{ p['price'] }}</td>
            <td>
              <form method="post" action="{{ url_for('delete_product', pid=p['id']) }}" style="margin:0;">
                <button type="submit" class="secondary">O‘chirish</button>
              </form>
            </td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>

    <div class="box">
      <h3>Buyurtmalar ({{ orders|length }})</h3>
      <table>
        <thead>
          <tr><th>ID</th><th>Mijoz</th><th>Aloqa</th><th>Kanal</th><th>Mahsulot</th><th>Summa</th></tr>
        </thead>
        <tbody>
          {% for o in orders %}
          <tr>
            <td>{{ o['id'] }}</td>
            <td>{{ o['customer_name'] }}</td>
            <td>{{ o['phone_or_contact'] }}</td>
            <td>{{ o['channel'] }}</td>
            <td>{{ o['items_summary'] }}</td>
            <td>{{ o['total_price'] }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  {% endif %}
</div>
</body>
</html>
"""


@app.route("/")
def home():
    lang = get_lang()
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    conn.close()
    last_order = session.pop("last_order", None)
    msg = session.pop("msg", None)
    err = session.pop("err", None)
    return render_template_string(
        HTML_TEMPLATE,
        page="home",
        lang=lang,
        products=products,
        last_order=last_order,
        message=msg,
        error=err
    )


@app.route("/order", methods=["POST"])
def create_order():
    lang = get_lang()
    customer_name = request.form.get("customer_name", "").strip()
    phone_or_contact = request.form.get("phone_or_contact", "").strip()
    channel = request.form.get("channel", "Telegram").strip()
    product_name = request.form.get("product_name", "").strip()
    price = int(request.form.get("price", "0") or "0")

    if not customer_name or not phone_or_contact:
        session["err"] = "Ism va aloqa ma'lumotini kiriting."
        return redirect(url_for("home", lang=lang))

    conn = get_db()
    conn.execute("""
        INSERT INTO orders (customer_name, phone_or_contact, channel, items_summary, total_price, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (customer_name, phone_or_contact, channel, product_name, price, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

    session["last_order"] = (
        f"Adraschi amaki buyurtma:\n"
        f"Mahsulot: {product_name} ({price} UZS)\n"
        f"Mijoz: {customer_name}\n"
        f"Aloqa: {phone_or_contact} ({channel})"
    )
    session["msg"] = "Buyurtmangiz qabul qilindi!"
    return redirect(url_for("home", lang=lang))


@app.route("/admin", methods=["GET", "POST"])
def admin():
    lang = get_lang()
    if request.method == "POST":
        password = request.form.get("password", "")
        conn = get_db()
        rows = conn.execute("SELECT * FROM admin_auth ORDER BY id ASC").fetchall()
        conn.close()

        matched_role = None
        for r in rows:
            if check_password_hash(r["password_hash"], password):
                matched_role = r["role"]
                break

        if matched_role:
            session["admin_logged_in"] = True
            session["admin_role"] = matched_role
            return redirect(url_for("admin"))
        return render_template_string(
            HTML_TEMPLATE, page="login", lang=lang, error="Parol noto‘g‘ri!", message=None
        )

    if not session.get("admin_logged_in"):
        return render_template_string(
            HTML_TEMPLATE, page="login", lang=lang, error=None, message=None
        )

    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
    orders = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    conn.close()

    msg = session.pop("msg", None)
    err = session.pop("err", None)
    return render_template_string(
        HTML_TEMPLATE,
        page="admin",
        lang=lang,
        admin_role=session.get("admin_role", "admin"),
        products=products,
        orders=orders,
        message=msg,
        error=err
    )


@app.route("/admin/add", methods=["POST"])
def add_product():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    name_uz = request.form.get("name_uz", "").strip()
    name_ru = request.form.get("name_ru", "").strip() or name_uz
    name_en = request.form.get("name_en", "").strip() or name_uz
    price = int(request.form.get("price", "0") or "0")
    image_url = request.form.get("image_url", "").strip()
    description_uz = request.form.get("description_uz", "").strip()

    if name_uz and image_url and price > 0:
        conn = get_db()
        conn.execute("""
            INSERT INTO products (name_uz, name_ru, name_en, price, image_url, description_uz, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name_uz, name_ru, name_en, price, image_url, description_uz, datetime.utcnow().isoformat()))
        conn.commit()
        conn.close()
        session["msg"] = "Mahsulot qo‘shildi."
    else:
        session["err"] = "Ma'lumotlarni to‘liq kiriting."
    return redirect(url_for("admin"))


@app.route("/admin/delete/<int:pid>", methods=["POST"])
def delete_product(pid):
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id = ?", (pid,))
    conn.commit()
    conn.close()
    session["msg"] = "Mahsulot o‘chirildi."
    return redirect(url_for("admin"))


@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    session.pop("admin_role", None)
    return redirect(url_for("home"))


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


setup()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
