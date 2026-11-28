import os
import subprocess
import sys

# Telefondan Render'ga yuklaganda requirements.txt bo'lmasa, kerakli kutubxonalarni avtomatik o'rnatadi
for package in ["flask", "gunicorn"]:
    try:
        __import__(package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

from flask import Flask, Response, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="uz">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Adraschi Amaki — Milliy matolar va kiyimlar katalogi</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700;800&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg-cream: #FAF6F0;
      --surface-card: #FFFDF9;
      --surface-warm: #F3ECE0;
      --text-ink: #2A1F18;
      --text-muted: #6E5C4F;
      --border-warm: #E5D8C5;
      --amber-700: #B45309;
      --amber-800: #92400E;
      --sale-red: #DC2626;
    }

    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    html, body {
      margin: 0; padding: 0;
      background-color: var(--bg-cream);
      color: var(--text-ink);
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
      line-height: 1.45;
      overflow-x: hidden;
    }
    .font-display { font-family: 'Playfair Display', Georgia, serif; }

    .ikat-pattern {
      background-color: #F3ECE0;
      background-image:
        radial-gradient(circle at 12px 12px, rgba(180, 83, 9, 0.14) 2px, transparent 2.5px),
        radial-gradient(circle at 28px 28px, rgba(146, 64, 14, 0.10) 2px, transparent 2.5px),
        linear-gradient(135deg, rgba(255, 253, 249, 0.72), rgba(243, 236, 224, 0.92));
      background-size: 36px 36px, 36px 36px, 100% 100%;
    }

    .no-scrollbar::-webkit-scrollbar { display: none; }
    .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }

    .app-shell {
      max-width: 576px;
      margin: 0 auto;
      min-height: 100vh;
      background-color: var(--bg-cream);
      position: relative;
      padding-bottom: 96px;
    }

    .topbar {
      position: sticky; top: 0; z-index: 30;
      background: rgba(255, 253, 249, 0.95);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border-warm);
      padding: 10px 14px;
      display: flex; align-items: center; justify-content: space-between; gap: 10px;
    }
    .brand-title { font-size: 18px; font-weight: 700; margin: 0; color: var(--text-ink); }
    .brand-sub { font-size: 11px; color: var(--text-muted); margin: 0; }

    .header-actions { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
    .lang-select {
      background: var(--surface-warm); color: var(--text-ink);
      border: 1px solid var(--border-warm); border-radius: 10px;
      padding: 6px 8px; font-size: 12px; font-weight: 600; cursor: pointer;
    }

    .btn {
      border: none; border-radius: 12px; font-family: 'Inter', sans-serif;
      font-weight: 600; cursor: pointer; display: inline-flex;
      align-items: center; justify-content: center; gap: 6px;
      transition: transform 0.12s ease, opacity 0.15s ease;
    }
    .btn:active { transform: scale(0.98); }
    .btn-sm { padding: 7px 11px; font-size: 12px; border-radius: 10px; }
    .btn-amber { background: linear-gradient(135deg, #B45309, #92400E); color: #FFFDF9; }
    .btn-soft { background: var(--surface-warm); color: var(--text-ink); border: 1px solid var(--border-warm); }
    .btn-outline { background: var(--surface-card); color: var(--text-ink); border: 1px solid var(--border-warm); }
    .btn-danger { background: #FEE2E2; color: #B91C1C; border: 1px solid #FECACA; }
    .btn-ig { background: linear-gradient(90deg, #D97706 0%, #E11D48 52%, #7E22CE 100%); color: #FFFFFF; }

    .card {
      background: var(--surface-card); border: 1px solid var(--border-warm);
      border-radius: 18px; padding: 14px; box-shadow: 0 2px 10px rgba(42, 31, 24, 0.04);
    }
    .hero-banner { border-radius: 20px; border: 1px solid var(--border-warm); padding: 18px 16px; margin: 12px 14px 0; }
    .greeting-pill {
      display: inline-block; background: rgba(255, 253, 249, 0.9);
      border: 1px solid var(--border-warm); color: var(--amber-800);
      font-size: 12px; font-weight: 600; padding: 4px 10px; border-radius: 999px; margin-bottom: 8px;
    }

    .filter-row { display: flex; gap: 8px; overflow-x: auto; padding: 10px 14px 4px; }
    .chip {
      flex-shrink: 0; padding: 8px 13px; border-radius: 999px;
      font-size: 13px; font-weight: 600; border: 1px solid var(--border-warm);
      background: var(--surface-card); color: var(--text-ink); cursor: pointer;
      display: inline-flex; align-items: center; gap: 5px;
    }
    .chip.active { background: #92400E; color: #FFFDF9; border-color: #92400E; }
    .subchip {
      flex-shrink: 0; padding: 6px 11px; border-radius: 12px;
      font-size: 12px; font-weight: 600; border: 1px solid var(--border-warm);
      background: var(--surface-warm); color: var(--text-muted); cursor: pointer;
    }
    .subchip.active { background: #B45309; color: #FFFDF9; border-color: #B45309; }

    .products-list { padding: 10px 14px 14px; display: flex; flex-direction: column; gap: 14px; }
    .prod-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
    .prod-title { margin: 0; font-size: 18px; font-weight: 700; }
    .badge-sub {
      display: inline-block; margin-top: 4px; font-size: 11px; font-weight: 600;
      padding: 2px 8px; border-radius: 8px; background: var(--surface-warm);
      color: var(--amber-800); border: 1px solid var(--border-warm);
    }
    .color-row { display: flex; align-items: center; gap: 6px; margin-top: 6px; font-size: 12px; color: var(--text-muted); }
    .color-dot { width: 13px; height: 13px; border-radius: 50%; border: 1px solid rgba(42, 31, 24, 0.25); display: inline-block; flex-shrink: 0; }

    .gallery-strip { display: flex; gap: 10px; overflow-x: auto; margin-top: 10px; padding-bottom: 4px; }
    .gallery-item { position: relative; flex: 0 0 84%; border-radius: 14px; overflow: hidden; border: 1px solid var(--border-warm); background: var(--surface-warm); }
    .gallery-item img { width: 100%; height: 210px; object-fit: cover; display: block; }
    .gallery-send-btn {
      position: absolute; right: 8px; bottom: 8px; background: rgba(42, 31, 24, 0.82);
      color: #FFFDF9; border: none; border-radius: 9px; padding: 5px 9px; font-size: 11px; font-weight: 600; cursor: pointer;
    }

    .variants-wrap { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
    .var-btn {
      padding: 6px 10px; border-radius: 10px; font-size: 12px; font-weight: 600;
      border: 1px solid var(--border-warm); background: var(--surface-warm); color: var(--text-ink); cursor: pointer;
    }
    .var-btn.active { background: #92400E; color: #FFFDF9; border-color: #92400E; }

    .price-box { display: flex; align-items: baseline; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
    .price-main { font-size: 18px; font-weight: 700; color: var(--text-ink); }
    .price-sale { font-size: 20px; font-weight: 700; color: var(--sale-red); }
    .price-old { font-size: 13px; color: var(--text-muted); text-decoration: line-through; }
    .unit-label { font-size: 12px; color: var(--text-muted); }

    .qty-panel { margin-top: 10px; padding: 10px; border-radius: 14px; background: var(--surface-warm); border: 1px solid var(--border-warm); }
    .qty-controls { display: flex; align-items: center; gap: 8px; }
    .qty-step-btn {
      width: 36px; height: 36px; border-radius: 10px; border: 1px solid var(--border-warm);
      background: var(--surface-card); color: var(--text-ink); font-size: 18px; font-weight: 700; cursor: pointer;
    }
    .qty-input {
      width: 78px; height: 36px; border-radius: 10px; border: 1px solid var(--border-warm);
      background: var(--surface-card); color: var(--text-ink); text-align: center; font-size: 14px; font-weight: 700;
    }
    .quick-meters { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
    .q-btn {
      padding: 4px 9px; font-size: 11px; font-weight: 600; border-radius: 8px;
      border: 1px solid var(--border-warm); background: var(--surface-card); color: var(--amber-800); cursor: pointer;
    }
    .line-total { margin-left: auto; text-align: right; font-size: 13px; font-weight: 700; color: var(--amber-800); }

    .bottom-nav {
      position: fixed; left: 0; right: 0; bottom: 0; z-index: 35;
      background: rgba(255, 253, 249, 0.97); border-top: 1px solid var(--border-warm); backdrop-filter: blur(8px);
    }
    .bottom-nav-inner { max-width: 576px; margin: 0 auto; display: grid; grid-template-columns: repeat(4, 1fr); padding: 6px 6px 8px; }
    .nav-btn {
      position: relative; background: transparent; border: none; padding: 6px 4px; border-radius: 12px;
      display: flex; flex-direction: column; align-items: center; gap: 2px; font-size: 11px; font-weight: 600;
      color: var(--text-muted); cursor: pointer;
    }
    .nav-btn.active { color: var(--amber-800); background: var(--surface-warm); }
    .news-dot { position: absolute; top: 4px; right: 24%; width: 8px; height: 8px; border-radius: 50%; background: #DC2626; }
    .cart-badge {
      position: absolute; top: 2px; right: 18%; min-width: 17px; height: 17px; padding: 0 4px;
      border-radius: 999px; background: #DC2626; color: #FFFFFF; font-size: 10px; font-weight: 700;
      display: inline-flex; align-items: center; justify-content: center;
    }

    .modal-backdrop {
      position: fixed; inset: 0; z-index: 60; background: rgba(42, 31, 24, 0.56);
      display: none; align-items: center; justify-content: center; padding: 14px; overflow-y: auto;
    }
    .modal-backdrop.open { display: flex; }
    .modal-card {
      width: 100%; max-width: 540px; max-height: 90vh; overflow-y: auto;
      background: var(--surface-card); border: 1px solid var(--border-warm); border-radius: 20px; padding: 18px;
    }
    .input, .textarea, .select {
      width: 100%; padding: 10px 12px; border-radius: 12px; border: 1px solid var(--border-warm);
      background: var(--bg-cream); color: var(--text-ink); font-family: 'Inter', sans-serif; font-size: 14px; margin-top: 4px;
    }
    .field-label { display: block; font-size: 12px; font-weight: 600; color: var(--text-muted); margin-top: 10px; }

    .toast {
      position: fixed; left: 50%; bottom: 84px; transform: translateX(-50%) translateY(20px);
      z-index: 90; background: #2A1F18; color: #FFFDF9; padding: 10px 16px; border-radius: 14px;
      font-size: 13px; font-weight: 600; opacity: 0; pointer-events: none; transition: opacity 0.2s, transform 0.2s;
      max-width: 90%; text-align: center;
    }
    .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

    .admin-tabs { display: flex; gap: 6px; overflow-x: auto; padding-bottom: 6px; margin: 10px 0; }
    .stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 10px; }
    .stat-box { background: var(--surface-warm); border: 1px solid var(--border-warm); border-radius: 12px; padding: 10px; text-align: center; }
    .stat-val { font-size: 17px; font-weight: 700; color: var(--amber-800); }
    .stat-lbl { font-size: 11px; color: var(--text-muted); }
    .thumb-grid { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
    .thumb-box { position: relative; width: 68px; height: 68px; border-radius: 10px; overflow: hidden; border: 1px solid var(--border-warm); }
    .thumb-box img { width: 100%; height: 100%; object-fit: cover; }
    .thumb-del { position: absolute; top: 2px; right: 2px; width: 20px; height: 20px; border-radius: 50%; border: none; background: rgba(220, 38, 38, 0.9); color: #FFF; font-size: 11px; cursor: pointer; }
  </style>
</head>
<body>
  <div id="app" class="app-shell">
    <header class="topbar">
      <div>
        <h1 id="headerBrandName" class="brand-title font-display">Adraschi Amaki</h1>
        <p id="headerSubtitle" class="brand-sub">Milliy matolar va kiyimlar</p>
      </div>
      <div class="header-actions">
        <select id="langSelect" class="lang-select">
          <option value="uz">O'z</option>
          <option value="kir">Кил</option>
          <option value="ru">Рус</option>
          <option value="en">Eng</option>
        </select>
        <button id="openAdminBtn" type="button" class="btn btn-sm btn-soft">Admin</button>
      </div>
    </header>

    <main id="mainContent"></main>

    <nav class="bottom-nav">
      <div class="bottom-nav-inner">
        <button id="nav-catalog" type="button" class="nav-btn active" data-tab="catalog">
          <span>🧵</span><span id="navLabelCatalog">Katalog</span>
        </button>
        <button id="nav-news" type="button" class="nav-btn" data-tab="news">
          <span id="newsBadgeDot" class="news-dot" style="display:none;"></span>
          <span>📰</span><span id="navLabelNews">Yangiliklar</span>
        </button>
        <button id="nav-cart" type="button" class="nav-btn" data-tab="cart">
          <span id="cartBadge" class="cart-badge" style="display:none;">0</span>
          <span>🛒</span><span id="navLabelCart">Savatcha</span>
        </button>
        <button id="nav-about" type="button" class="nav-btn" data-tab="about">
          <span>ℹ️</span><span id="navLabelAbout">Biz haqimizda</span>
        </button>
      </div>
    </nav>
  </div>

  <div id="exclusiveModal" class="modal-backdrop">
    <div class="modal-card">
      <h3 id="exModalTitle" class="font-display" style="margin:0 0 8px;font-size:20px;">Eksklyuziv bo'lim</h3>
      <p id="exModalDesc" style="margin:0 0 10px;font-size:13px;color:var(--text-muted);">Bo'limga kirish uchun maxfiy kodni kiriting.</p>
      <input id="exCodeInput" type="password" class="input" placeholder="Kod..." />
      <p id="exErrorText" style="color:#DC2626;font-size:12px;font-weight:600;margin:6px 0 0;display:none;"></p>
      <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:14px;">
        <button id="exCancelBtn" type="button" class="btn btn-sm btn-soft">Bekor qilish</button>
        <button id="exSubmitBtn" type="button" class="btn btn-sm btn-amber">Kirish</button>
      </div>
    </div>
  </div>

  <div id="igOrderModal" class="modal-backdrop">
    <div class="modal-card">
      <h3 id="igModalTitle" class="font-display" style="margin:0 0 8px;font-size:20px;">Skopirovat qilindi!</h3>
      <p id="igModalDesc" style="margin:0 0 10px;font-size:13px;color:var(--text-muted);">Buyurtma matni nusxalandi. Instagram ochilgach sotuvchining Direct'iga qo'yib yuboring.</p>
      <div style="padding:10px;border-radius:12px;background:var(--surface-warm);border:1px solid var(--border-warm);font-size:13px;margin-bottom:10px;">
        <strong id="igHandleDisplay">@adraschi_amaki</strong>
      </div>
      <textarea id="igPreviewText" class="textarea" rows="7" readonly></textarea>
      <div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-end;margin-top:14px;">
        <button id="igCopyAgainBtn" type="button" class="btn btn-sm btn-soft">Matnni nusxalash</button>
        <button id="igCloseBtn" type="button" class="btn btn-sm btn-outline">Yopish</button>
        <button id="igOpenBtn" type="button" class="btn btn-sm btn-ig">Instagramga o'tish</button>
      </div>
    </div>
  </div>

  <div id="onboardingModal" class="modal-backdrop">
    <div class="modal-card">
      <h3 id="onbTitle" class="font-display" style="margin:0 0 10px;font-size:22px;">Adraschi Amaki</h3>
      <div style="display:flex;flex-direction:column;gap:10px;font-size:13px;">
        <div class="card" style="padding:10px;background:var(--surface-warm);">
          <strong id="onbStep1Title">1. Metr / Donasini Tanlang</strong>
          <p id="onbStep1Desc" style="margin:4px 0 0;color:var(--text-muted);">Kerakli o'lcham, rang va metr yoki dona miqdorini belgilang.</p>
        </div>
        <div class="card" style="padding:10px;background:var(--surface-warm);">
          <strong id="onbStep2Title">2. Savatchaga Qo'shing</strong>
          <p id="onbStep2Desc" style="margin:4px 0 0;color:var(--text-muted);">Tanlangan mahsulotlarni savatchaga yig'ing va jami summani ko'ring.</p>
        </div>
        <div class="card" style="padding:10px;background:var(--surface-warm);">
          <strong id="onbStep3Title">3. Sotuvchiga Yuboring</strong>
          <p id="onbStep3Desc" style="margin:4px 0 0;color:var(--text-muted);">Buyurtma matnini nusxalab, Instagram Direct orqali yuboring.</p>
        </div>
      </div>
      <div style="margin-top:14px;display:flex;justify-content:flex-end;">
        <button id="onbStartBtn" type="button" class="btn btn-amber" style="padding:10px 18px;font-size:14px;">Boshlash</button>
      </div>
    </div>
  </div>

  <div id="latestNewsModal" class="modal-backdrop">
    <div class="modal-card">
      <span id="lnBadge" class="badge-sub">Yangilik</span>
      <h3 id="lnTitle" class="font-display" style="margin:8px 0 6px;font-size:20px;"></h3>
      <p id="lnDate" style="margin:0 0 8px;font-size:12px;color:var(--text-muted);"></p>
      <p id="lnText" style="margin:0 0 14px;font-size:14px;"></p>
      <div style="display:flex;gap:8px;justify-content:flex-end;">
        <button id="lnAllNewsBtn" type="button" class="btn btn-sm btn-soft">Barcha yangiliklar</button>
        <button id="lnCloseBtn" type="button" class="btn btn-sm btn-amber">Tushunarli</button>
      </div>
    </div>
  </div>

  <div id="adminModal" class="modal-backdrop">
    <div id="adminModalContent" class="modal-card"></div>
  </div>

  <div id="toast" class="toast"></div>

  <script>
    (function () {
      "use strict";

      var STORAGE_KEYS = {
        state: "adraschi_amaki_state_v1",
        analytics: "adraschi_amaki_analytics_v1",
        customer: "adraschi_amaki_customer_v1",
        onboarded: "adraschi_amaki_onboarded_v1"
      };

      var memoryStorage = {};
      var localStorageAvailable = true;

      try {
        var testKey = "__aa_test__";
        window.localStorage.setItem(testKey, "1");
        window.localStorage.removeItem(testKey);
      } catch (err) {
        localStorageAvailable = false;
      }

      function safeGetStorage(key, fallbackValue) {
        try {
          if (localStorageAvailable && window.localStorage) {
            var val = window.localStorage.getItem(key);
            if (val !== null && val !== undefined) return JSON.parse(val);
          }
        } catch (err) { localStorageAvailable = false; }
        return Object.prototype.hasOwnProperty.call(memoryStorage, key) ? memoryStorage[key] : fallbackValue;
      }

      function safeSetStorage(key, value) {
        memoryStorage[key] = value;
        if (!localStorageAvailable) return;
        try {
          window.localStorage.setItem(key, JSON.stringify(value));
        } catch (err) {
          localStorageAvailable = false;
        }
      }

      var I18N = {
        uz: {
          brandName: "Adraschi Amaki", subtitle: "Milliy matolar va kiyimlar", adminBtn: "Admin",
          navCatalog: "Katalog", navNews: "Yangiliklar", navCart: "Savatcha", navAbout: "Biz haqimizda",
          greeting: "Assalomu alaykum", sendSectionPhoto: "Bo'lim rasmini yuborish", allFilter: "Barchasi",
          meterUnit: "metr", pieceUnit: "dona", currency: "so'm", shareBtn: "Ulashish", sendPhotoBtn: "Rasmni yuborish",
          addToCart: "Savatchaga qo'shish", addedToast: "Savatchaga qo'shildi", copiedToast: "Nusxalandi",
          cartEmptyTitle: "Savatchangiz bo'sh", cartEmptyDesc: "Katalogdan mato yoki milliy kiyim tanlab savatchaga qo'shing.",
          goCatalog: "Katalogga o'tish", clearCart: "Savatchani tozalash", customerNameLabel: "Ismingiz",
          customerNamePh: "Masalan, Azizbek", customerPhoneLabel: "Telefon raqamingiz", customerPhonePh: "+998 90 123 45 67",
          totalSumLabel: "Jami summa", sendInstagramBtn: "Instagram orqali buyurtma berish", copyOrderBtn: "Matnni nusxalash",
          igModalTitle: "Skopirovat qilindi!", igModalDesc: "Buyurtma matni nusxalandi. Instagram ochilgach sotuvchining Direct'iga qo'yib yuboring.",
          igOpenBtn: "Instagramga o'tish", closeBtn: "Yopish", aboutAddress: "Manzil", aboutDelivery: "Yetkazib berish (Dostavka)",
          aboutPhone: "Telefon", callBtn: "Qo'ng'iroq", aboutInstagram: "Instagram", openBtn: "Ochish", showGuideBtn: "Yo'riqnomani ko'rish",
          onbStep1Title: "1. Metr / Donasini Tanlang", onbStep1Desc: "Variant va kerakli metr yoki dona miqdorini tanlang.",
          onbStep2Title: "2. Savatchaga Qo'shing", onbStep2Desc: "Mahsulotlarni savatchaga qo'shing, miqdor va summani nazorat qiling.",
          onbStep3Title: "3. Sotuvchiga Yuboring", onbStep3Desc: "Buyurtma matnini nusxalab, Instagram Direct'da @adraschi_amaki ga yuboring.",
          startBtn: "Boshlash", allNewsBtn: "Barcha yangiliklar", gotItBtn: "Tushunarli", newsTypeNew: "Yangi material",
          newsTypeHoliday: "Bayram tabrigi", newsTypeSale: "Aksiya", exTitle: "Eksklyuziv bo'lim", exDesc: "Bo'limga kirish uchun maxfiy kodni kiriting.",
          exWrong: "Kod noto'g'ri. Qayta urinib ko'ring.", cancelBtn: "Bekor qilish", enterBtn: "Kirish", lineTotalLbl: "Jami",
          adminAuthTitle: "Admin panelga kirish", adminStep1Lbl: "1-bosqich: Harfli kod", adminStep2Lbl: "2-bosqich: Raqamli PIN kod",
          adminWrongCode: "Kod noto'g'ri", backBtn: "Orqaga", lockBtn: "Qulflash", visitsLbl: "Kirishlar", ordersLbl: "Buyurtma",
          convLbl: "Konversiya", tabProducts: "Mahsulot", tabCategories: "Bo'limlar", tabNews: "Yangilik", tabCodes: "Kodlar", tabCompany: "Ma'lumot",
          noProductsMsg: "Bu filtr bo'yicha mahsulot topilmadi.", noNewsMsg: "Hozircha yangiliklar yo'q."
        },
        kir: {
          brandName: "Адрасчи Амаки", subtitle: "Миллий матолар ва кийимлар", adminBtn: "Админ",
          navCatalog: "Каталог", navNews: "Янгиликлар", navCart: "Саватча", navAbout: "Биз ҳақимизда",
          greeting: "Ассалому алайкум", sendSectionPhoto: "Бўлим расмини юбориш", allFilter: "Барчаси",
          meterUnit: "метр", pieceUnit: "дона", currency: "сўм", shareBtn: "Улашиш", sendPhotoBtn: "Расмни юбориш",
          addToCart: "Саватчага қўшиш", addedToast: "Саватчага қўшилди", copiedToast: "Нусхаланди",
          cartEmptyTitle: "Саватчангиз бўш", cartEmptyDesc: "Каталогдан мато ёки миллий кийим танлаб саватчага қўшинг.",
          goCatalog: "Каталогга ўтиш", clearCart: "Саватчани тозалаш", customerNameLabel: "Исмингиз",
          customerNamePh: "Масалан, Азизбек", customerPhoneLabel: "Телефон рақамингиз", customerPhonePh: "+998 90 123 45 67",
          totalSumLabel: "Жами сумма", sendInstagramBtn: "Instagram орқали буюртма бериш", copyOrderBtn: "Матнни нусхалаш",
          igModalTitle: "Скопироват қилинди!", igModalDesc: "Буюртма матни нусхаланди. Instagram очилгач сотувчининг Direct'ига қўйиб юборинг.",
          igOpenBtn: "Instagram'га ўтиш", closeBtn: "Ёпиш", aboutAddress: "Манзил", aboutDelivery: "Етказиб бериш (Доставка)",
          aboutPhone: "Телефон", callBtn: "Қўнғироқ", aboutInstagram: "Instagram", openBtn: "Очиш", showGuideBtn: "Йўриқномани кўриш",
          onbStep1Title: "1. Метр / Донасини Танланг", onbStep1Desc: "Вариант ва керакли метр ёки дона миқдорини танланг.",
          onbStep2Title: "2. Саватчага Қўшинг", onbStep2Desc: "Маҳсулотларни саватчага қўшинг, миқдор ва суммани назорат қилинг.",
          onbStep3Title: "3. Сотувчига Юборинг", onbStep3Desc: "Буюртма матнини нусхалаб, Instagram Direct'да @adraschi_amaki га юборинг.",
          startBtn: "Бошлаш", allNewsBtn: "Барча янгиликлар", gotItBtn: "Тушунарли", newsTypeNew: "Янги материал",
          newsTypeHoliday: "Байрам табриги", newsTypeSale: "Аксия", exTitle: "Эксклюзив бўлим", exDesc: "Бўлимга кириш учун махфий кодни киритинг.",
          exWrong: "Код нотўғри. Қайта уриниб кўринг.", cancelBtn: "Бекор қилиш", enterBtn: "Кириш", lineTotalLbl: "Жами",
          adminAuthTitle: "Админ панелга кириш", adminStep1Lbl: "1-босқич: Ҳарфли код", adminStep2Lbl: "2-босқич: Рақамли PIN код",
          adminWrongCode: "Код нотўғри", backBtn: "Орқага", lockBtn: "Қулфлаш", visitsLbl: "Киришлар", ordersLbl: "Буюртма",
          convLbl: "Конверсия", tabProducts: "Маҳсулот", tabCategories: "Бўлимлар", tabNews: "Янгилик", tabCodes: "Кодлар", tabCompany: "Маълумот",
          noProductsMsg: "Бу фильтр бўйича маҳсулот топилмади.", noNewsMsg: "Ҳозирча янгиликлар йўқ."
        },
        ru: {
          brandName: "Adraschi Amaki", subtitle: "Национальные ткани и одежда", adminBtn: "Админ",
          navCatalog: "Каталог", navNews: "Новости", navCart: "Корзина", navAbout: "О нас",
          greeting: "Здравствуйте", sendSectionPhoto: "Отправить фото раздела", allFilter: "Все",
          meterUnit: "метр", pieceUnit: "шт", currency: "сум", shareBtn: "Поделиться", sendPhotoBtn: "Отправить фото",
          addToCart: "В корзину", addedToast: "Добавлено в корзину", copiedToast: "Скопировано",
          cartEmptyTitle: "Ваша корзина пуста", cartEmptyDesc: "Выберите ткань или национальную одежду из каталога.",
          goCatalog: "Перейти в каталог", clearCart: "Очистить корзину", customerNameLabel: "Ваше имя",
          customerNamePh: "Например, Азизбек", customerPhoneLabel: "Ваш телефон", customerPhonePh: "+998 90 123 45 67",
          totalSumLabel: "Итого", sendInstagramBtn: "Оформить заказ через Instagram", copyOrderBtn: "Копировать текст",
          igModalTitle: "Скопировано!", igModalDesc: "Текст заказа скопирован. После открытия Instagram вставьте его в Direct продавцу.",
          igOpenBtn: "Перейти в Instagram", closeBtn: "Закрыть", aboutAddress: "Адрес", aboutDelivery: "Доставка",
          aboutPhone: "Телефон", callBtn: "Позвонить", aboutInstagram: "Instagram", openBtn: "Открыть", showGuideBtn: "Показать инструкцию",
          onbStep1Title: "1. Выберите метры или штуки", onbStep1Desc: "Укажите вариант и нужное количество метров или штук.",
          onbStep2Title: "2. Добавьте в корзину", onbStep2Desc: "Соберите заказ в корзине и проверьте итоговую сумму.",
          onbStep3Title: "3. Отправьте продавцу", onbStep3Desc: "Скопируйте текст заказа и отправьте в Direct @adraschi_amaki.",
          startBtn: "Начать", allNewsBtn: "Все новости", gotItBtn: "Понятно", newsTypeNew: "Новый материал",
          newsTypeHoliday: "Поздравление", newsTypeSale: "Акция", exTitle: "Эксклюзивный раздел", exDesc: "Введите код доступа для входа.",
          exWrong: "Неверный код. Попробуйте снова.", cancelBtn: "Отмена", enterBtn: "Войти", lineTotalLbl: "Сумма",
          adminAuthTitle: "Вход в админ-панель", adminStep1Lbl: "Шаг 1: Буквенный код", adminStep2Lbl: "Шаг 2: Цифровой PIN-код",
          adminWrongCode: "Неверный код", backBtn: "Назад", lockBtn: "Заблокировать", visitsLbl: "Визиты", ordersLbl: "Заказы",
          convLbl: "Конверсия", tabProducts: "Товар", tabCategories: "Разделы", tabNews: "Новость", tabCodes: "Коды", tabCompany: "Инфо",
          noProductsMsg: "Товары по этому фильтру не найдены.", noNewsMsg: "Новостей пока нет."
        },
        en: {
          brandName: "Adraschi Amaki", subtitle: "Uzbek fabrics & national wear", adminBtn: "Admin",
          navCatalog: "Catalog", navNews: "News", navCart: "Cart", navAbout: "About Us",
          greeting: "Welcome", sendSectionPhoto: "Send section photo", allFilter: "All",
          meterUnit: "meter", pieceUnit: "piece", currency: "UZS", shareBtn: "Share", sendPhotoBtn: "Send photo",
          addToCart: "Add to cart", addedToast: "Added to cart", copiedToast: "Copied",
          cartEmptyTitle: "Your cart is empty", cartEmptyDesc: "Browse fabrics or garments and add items to your cart.",
          goCatalog: "Go to catalog", clearCart: "Clear cart", customerNameLabel: "Your name",
          customerNamePh: "e.g. Azizbek", customerPhoneLabel: "Your phone number", customerPhonePh: "+998 90 123 45 67",
          totalSumLabel: "Total", sendInstagramBtn: "Order via Instagram", copyOrderBtn: "Copy order text",
          igModalTitle: "Copied!", igModalDesc: "Order text is copied to clipboard. Paste it into the seller's Instagram Direct.",
          igOpenBtn: "Open Instagram", closeBtn: "Close", aboutAddress: "Address", aboutDelivery: "Delivery",
          aboutPhone: "Phone", callBtn: "Call", aboutInstagram: "Instagram", openBtn: "Open", showGuideBtn: "View guide",
          onbStep1Title: "1. Pick Meters or Pieces", onbStep1Desc: "Select variant and choose the meter or piece quantity.",
          onbStep2Title: "2. Add to Cart", onbStep2Desc: "Collect items in your cart and see total amounts.",
          onbStep3Title: "3. Send to Seller", onbStep3Desc: "Copy order text and send via Instagram Direct to @adraschi_amaki.",
          startBtn: "Get Started", allNewsBtn: "All news", gotItBtn: "Got it", newsTypeNew: "New fabric",
          newsTypeHoliday: "Holiday greeting", newsTypeSale: "Sale", exTitle: "Exclusive section", exDesc: "Enter access code to open.",
          exWrong: "Incorrect code. Please try again.", cancelBtn: "Cancel", enterBtn: "Unlock", lineTotalLbl: "Subtotal",
          adminAuthTitle: "Admin sign in", adminStep1Lbl: "Step 1: Letter code", adminStep2Lbl: "Step 2: Numeric PIN",
          adminWrongCode: "Invalid code", backBtn: "Back", lockBtn: "Lock", visitsLbl: "Visits", ordersLbl: "Orders",
          convLbl: "Conversion", tabProducts: "Products", tabCategories: "Categories", tabNews: "News", tabCodes: "Codes", tabCompany: "Info",
          noProductsMsg: "No products match this filter.", noNewsMsg: "No news available yet."
        }
      };

      var DEFAULT_STATE = {
        lang: "uz", activeTab: "catalog", selectedCategoryId: "all", selectedSubCategoryId: "all",
        unlockedExclusiveIds: [], cart: [],
        categories: [
          { id: "cat_fabrics", icon: "🧵", name: "Matolar", order: 1, isExclusive: false, exclusiveCode: "" },
          { id: "cat_clothes", icon: "🧥", name: "Milliy kiyimlar", order: 2, isExclusive: false, exclusiveCode: "" },
          { id: "cat_gifts", icon: "🎁", name: "Sovg'alar", order: 3, isExclusive: false, exclusiveCode: "" },
          { id: "cat_vip", icon: "👑", name: "Eksklyuziv", order: 4, isExclusive: true, exclusiveCode: "7777" }
        ],
        subCategories: [
          { id: "sub_adras", categoryId: "cat_fabrics", name: "Adras", order: 1 },
          { id: "sub_atlas", categoryId: "cat_fabrics", name: "Atlas", order: 2 },
          { id: "sub_beqasam", categoryId: "cat_fabrics", name: "Beqasam", order: 3 },
          { id: "sub_chopon", categoryId: "cat_clothes", name: "Choponlar", order: 1 },
          { id: "sub_doppi", categoryId: "cat_clothes", name: "Do'ppilar", order: 2 },
          { id: "sub_giftset", categoryId: "cat_gifts", name: "Sovg'a to'plamlari", order: 1 },
          { id: "sub_vip_silk", categoryId: "cat_vip", name: "Qo'lda to'qilgan ipak", order: 1 }
        ],
        products: [
          {
            id: "prod_1", name: "Marg'ilon Adras — Qahrabo naqsh", categoryId: "cat_fabrics", subCategoryId: "sub_adras",
            price: 65000, salePrice: 54000, unit: "meter", step: 0.5, colorName: "Qahrabo / Qora", colorHex: "#B45309",
            variants: ["Eni 60 sm", "Eni 80 sm"], images: [], description: "Tabiiy paxta va ipak aralashmasidan an'anaviy adras mato.", archived: false
          },
          {
            id: "prod_2", name: "Xon Atlas — Zumrad jilo", categoryId: "cat_fabrics", subCategoryId: "sub_atlas",
            price: 85000, salePrice: 0, unit: "meter", step: 0.5, colorName: "Zumrad yashil", colorHex: "#047857",
            variants: ["Eni 60 sm", "Eni 90 sm"], images: [], description: "Bayram liboslari uchun yorqin jiloli tabiiy atlas.", archived: false
          },
          {
            id: "prod_3", name: "Baxmal Chopon — Zarhal", categoryId: "cat_clothes", subCategoryId: "sub_chopon",
            price: 420000, salePrice: 360000, unit: "piece", step: 1, colorName: "To'q ko'k", colorHex: "#1E3A8A",
            variants: ["L", "XL", "XXL"], images: [], description: "To'y va marosimlar uchun zarhal naqshli milliy chopon.", archived: false
          },
          {
            id: "prod_4", name: "Chust Do'ppi — Klassik", categoryId: "cat_clothes", subCategoryId: "sub_doppi",
            price: 55000, salePrice: 0, unit: "piece", step: 1, colorName: "Qora / Oq", colorHex: "#2A1F18",
            variants: ["56", "58", "60"], images: [], description: "Qo'lda tikilgan an'anaviy Chust do'ppisi.", archived: false
          }
        ],
        news: [
          {
            id: "news_1", type: "new", date: "2026-11-20", title: "Yangi kuzgi Adras va Atlas partiyasi",
            text: "USTAxonalardan yangi rang va naqshli matolar keldi. Metrlab buyurtma bering.", colorName: "Qahrabo", colorHex: "#B45309"
          }
        ],
        company: {
          name: "Adraschi Amaki", tagline: "An'anaviy o'zbek matolari va milliy liboslar ustaxonasi",
          address: "Toshkent sh., Chorsu / Eski shahar hududi, Hunarmandlar ko'chasi",
          deliveryInfo: "O'zbekiston bo'ylab pochta va kurerlik xizmati.", phone: "+998 90 123 45 67",
          instagram: "@adraschi_amaki", masterCode: "adraschi", numericPin: "1234"
        }
      };

      var state = safeGetStorage(STORAGE_KEYS.state, null);
      if (!state || typeof state !== "object") {
        state = JSON.parse(JSON.stringify(DEFAULT_STATE));
      } else {
        state = Object.assign({}, JSON.parse(JSON.stringify(DEFAULT_STATE)), state);
        state.company = Object.assign({}, DEFAULT_STATE.company, state.company || {});
      }

      var analytics = safeGetStorage(STORAGE_KEYS.analytics, { visits: 0, ordersSent: 0 });
      analytics.visits = (Number(analytics.visits) || 0) + 1;
      safeSetStorage(STORAGE_KEYS.analytics, analytics);

      var customer = safeGetStorage(STORAGE_KEYS.customer, { name: "", phone: "" });
      var onboarded = Boolean(safeGetStorage(STORAGE_KEYS.onboarded, false));

      var uiSelection = {};
      var pendingExclusiveCatId = null;
      var adminAuth = { unlocked: false, step: 1, tempLetterOk: false, tab: "products", editingProductId: null, draftImages: [] };

      function t(key) {
        var langObj = I18N[state.lang] || I18N.uz;
        return Object.prototype.hasOwnProperty.call(langObj, key) ? langObj[key] : (I18N.uz[key] || key);
      }
      function roundNum(num) { return Math.round((Number(num) + Number.EPSILON) * 100) / 100; }
      function formatMoney(amount) { return Math.round(Number(amount) || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, " ") + " " + t("currency"); }
      function getEffectivePrice(p) { return (p.salePrice > 0 && p.salePrice < p.price) ? p.salePrice : p.price; }
      function getUnitLabel(unit) { return unit === "piece" ? t("pieceUnit") : t("meterUnit"); }
      function cleanInstagramHandle(raw) {
        var s = String(raw || "").trim().replace(/^https?:\/\/(www\.)?instagram\.com\//i, "").replace(/^@+/, "");
        return s.split("/")[0].split("?")[0].trim() || "adraschi_amaki";
      }
      function escapeHtml(str) {
        return String(str || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
      }
      function persistState() { safeSetStorage(STORAGE_KEYS.state, state); }

      var toastTimer = null;
      function showToast(msg) {
        var el = document.getElementById("toast");
        if (!el) return;
        el.textContent = msg; el.classList.add("show");
        if (toastTimer) clearTimeout(toastTimer);
        toastTimer = setTimeout(function () { el.classList.remove("show"); }, 2400);
      }

      function copyToClipboard(text) {
        var str = String(text || "");
        if (navigator.clipboard && navigator.clipboard.writeText) {
          return navigator.clipboard.writeText(str).catch(function () { return fallbackCopy(str); });
        }
        return Promise.resolve(fallbackCopy(str));
      }

      function fallbackCopy(str) {
        try {
          var ta = document.createElement("textarea");
          ta.value = str; ta.style.position = "fixed"; ta.style.left = "-9999px";
          document.body.appendChild(ta); ta.select();
          var ok = document.execCommand("copy");
          document.body.removeChild(ta);
          return Boolean(ok);
        } catch (e) { return false; }
      }

      function getProductUi(product) {
        if (!uiSelection[product.id]) {
          var vars = Array.isArray(product.variants) && product.variants.length ? product.variants : ["Standart"];
          uiSelection[product.id] = { variant: vars[0], qty: product.unit === "piece" ? 1 : (Number(product.step) || 0.5) };
        }
        return uiSelection[product.id];
      }

      function addToCart(product) {
        var sel = getProductUi(product);
        var qty = roundNum(sel.qty) || 1;
        var variant = sel.variant || "Standart";
        var existing = state.cart.find(function (c) { return c.productId === product.id && c.variant === variant; });
        if (existing) {
          existing.qty = roundNum(Number(existing.qty) + qty);
        } else {
          state.cart.push({ id: "cart_" + Date.now() + "_" + Math.random().toString(36).slice(2, 6), productId: product.id, variant: variant, qty: qty });
        }
        persistState(); updateHeaderAndNav(); showToast(t("addedToast") + ": " + product.name);
      }

      function getCartDetails() {
        var rows = [], total = 0;
        state.cart.forEach(function (c) {
          var prod = state.products.find(function (p) { return p.id === c.productId && !p.archived; });
          if (!prod) return;
          var unitPrice = getEffectivePrice(prod);
          var qty = roundNum(c.qty);
          var lineSum = roundNum(unitPrice * qty);
          total = roundNum(total + lineSum);
          rows.push({ cartItem: c, product: prod, unitPrice: unitPrice, qty: qty, lineSum: lineSum });
        });
        return { rows: rows, total: total };
      }

      function buildOrderMessageText() {
        var details = getCartDetails();
        var lines = ["🛍 " + (state.company.name || "Adraschi Amaki") + " — BUYURTMA", "--------------------------------"];
        if (customer.name.trim()) lines.push("👤 Xaridor: " + customer.name.trim());
        if (customer.phone.trim()) lines.push("📞 Telefon: " + customer.phone.trim());
        lines.push("");
        details.rows.forEach(function (r, idx) {
          lines.push((idx + 1) + ". " + r.product.name + " [" + r.cartItem.variant + "] " + (r.product.colorName ? "(" + r.product.colorName + ")" : ""));
          lines.push("   " + r.qty + " " + getUnitLabel(r.product.unit) + " × " + formatMoney(r.unitPrice) + " = " + formatMoney(r.lineSum));
        });
        lines.push("", "💰 JAMI SUMMA: " + formatMoney(details.total), "--------------------------------");
        if (state.company.phone) lines.push("☎️ Aloqa: " + state.company.phone);
        return lines.join("\n");
      }

      function sendOrderToInstagram() {
        var details = getCartDetails();
        if (!details.rows.length) return;
        safeSetStorage(STORAGE_KEYS.customer, customer);
        var orderText = buildOrderMessageText();
        analytics.ordersSent = (Number(analytics.ordersSent) || 0) + 1;
        safeSetStorage(STORAGE_KEYS.analytics, analytics);
        copyToClipboard(orderText).then(function () {
          document.getElementById("igModalTitle").textContent = t("igModalTitle");
          document.getElementById("igModalDesc").textContent = t("igModalDesc");
          document.getElementById("igHandleDisplay").textContent = "@" + cleanInstagramHandle(state.company.instagram);
          document.getElementById("igPreviewText").value = orderText;
          document.getElementById("igOrderModal").classList.add("open");
        });
      }

      function updateHeaderAndNav() {
        document.getElementById("headerBrandName").textContent = state.company.name || t("brandName");
        document.getElementById("headerSubtitle").textContent = t("subtitle");
        document.getElementById("openAdminBtn").textContent = t("adminBtn");
        document.getElementById("langSelect").value = state.lang;
        document.getElementById("navLabelCatalog").textContent = t("navCatalog");
        document.getElementById("navLabelNews").textContent = t("navNews");
        document.getElementById("navLabelCart").textContent = t("navCart");
        document.getElementById("navLabelAbout").textContent = t("navAbout");
        document.getElementById("newsBadgeDot").style.display = state.news && state.news.length ? "block" : "none";
        var badge = document.getElementById("cartBadge");
        var count = getCartDetails().rows.length;
        badge.style.display = count > 0 ? "inline-flex" : "none";
        badge.textContent = String(count);

        ["catalog", "news", "cart", "about"].forEach(function (tab) {
          var btn = document.getElementById("nav-" + tab);
          if (btn) btn.classList.toggle("active", state.activeTab === tab);
        });
      }

      function renderCatalogHtml() {
        var html = '<section class="hero-banner ikat-pattern">';
        if (customer.name.trim()) html += '<div class="greeting-pill">' + escapeHtml(t("greeting") + ", " + customer.name.trim() + "!") + '</div>';
        html += '<h2 class="font-display" style="margin:0;font-size:24px;">' + escapeHtml(state.company.name) + '</h2>';
        html += '<p style="margin:6px 0 0;font-size:13px;color:var(--text-muted);">' + escapeHtml(state.company.tagline) + '</p></section>';

        html += '<div class="filter-row no-scrollbar">';
        html += '<button type="button" class="chip ' + (state.selectedCategoryId === "all" ? "active" : "") + '" data-cat-id="all">' + escapeHtml(t("allFilter")) + '</button>';
        state.categories.sort(function(a,b){return a.order-b.order;}).forEach(function (cat) {
          var isLocked = Boolean(cat.isExclusive) && state.unlockedExclusiveIds.indexOf(cat.id) === -1;
          html += '<button type="button" class="chip ' + (state.selectedCategoryId === cat.id ? "active" : "") + '" data-cat-id="' + escapeHtml(cat.id) + '">';
          html += '<span>' + escapeHtml(cat.icon || "📁") + '</span><span>' + escapeHtml(cat.name) + '</span>' + (isLocked ? '🔒' : '') + '</button>';
        });
        html += '</div>';

        var filtered = state.products.filter(function (p) {
          if (p.archived) return false;
          if (state.selectedCategoryId !== "all" && p.categoryId !== state.selectedCategoryId) return false;
          return true;
        });

        html += '<div class="products-list">';
        if (!filtered.length) {
          html += '<div class="card" style="text-align:center;color:var(--text-muted);">' + escapeHtml(t("noProductsMsg")) + '</div>';
        } else {
          filtered.forEach(function (prod) {
            var sel = getProductUi(prod);
            var effPrice = getEffectivePrice(prod);
            html += '<article class="card">';
            html += '<h3 class="prod-title font-display">' + escapeHtml(prod.name) + '</h3>';
            html += '<div class="price-box"><span class="price-main">' + escapeHtml(formatMoney(effPrice)) + '</span><span class="unit-label">/ ' + escapeHtml(getUnitLabel(prod.unit)) + '</span></div>';
            html += '<button type="button" class="btn btn-amber act-add-cart" data-pid="' + escapeHtml(prod.id) + '" style="width:100%;padding:11px;margin-top:10px;">' + escapeHtml(t("addToCart")) + '</button>';
            html += '</article>';
          });
        }
        html += '</div>';
        return html;
      }

      function renderCartHtml() {
        var details = getCartDetails();
        var html = '<div style="padding:14px;display:flex;flex-direction:column;gap:12px;">';
        html += '<h2 class="font-display" style="margin:0;font-size:22px;">' + escapeHtml(t("navCart")) + '</h2>';
        if (!details.rows.length) {
          html += '<div class="card" style="text-align:center;padding:24px 16px;">' + escapeHtml(t("cartEmptyTitle")) + '</div></div>';
          return html;
        }
        details.rows.forEach(function (r) {
          html += '<div class="card" style="display:flex;justify-content:space-between;align-items:center;">';
          html += '<div><strong>' + escapeHtml(r.product.name) + '</strong><br><small>' + escapeHtml(r.qty + " " + getUnitLabel(r.product.unit)) + '</small></div>';
          html += '<div><strong>' + escapeHtml(formatMoney(r.lineSum)) + '</strong></div></div>';
        });
        html += '<div class="card">';
        html += '<label class="field-label">' + escapeHtml(t("customerNameLabel")) + '</label><input id="custNameInput" class="input" value="' + escapeHtml(customer.name) + '" />';
        html += '<label class="field-label">' + escapeHtml(t("customerPhoneLabel")) + '</label><input id="custPhoneInput" class="input" value="' + escapeHtml(customer.phone) + '" />';
        html += '<div style="margin-top:10px;font-weight:700;font-size:18px;">' + escapeHtml(t("totalSumLabel")) + ': ' + escapeHtml(formatMoney(details.total)) + '</div>';
        html += '<button id="sendIgOrderBtn" class="btn btn-ig" style="width:100%;padding:12px;margin-top:12px;">📸 ' + escapeHtml(t("sendInstagramBtn")) + '</button>';
        html += '</div></div>';
        return html;
      }

      function bindEvents() {
        document.querySelectorAll("[data-cat-id]").forEach(function (btn) {
          btn.addEventListener("click", function () {
            state.selectedCategoryId = btn.getAttribute("data-cat-id");
            render();
          });
        });
        document.querySelectorAll(".act-add-cart").forEach(function (btn) {
          btn.addEventListener("click", function () {
            var prod = state.products.find(function(p){return p.id === btn.getAttribute("data-pid");});
            if (prod) addToCart(prod);
          });
        });
        var sendIgBtn = document.getElementById("sendIgOrderBtn");
        if (sendIgBtn) sendIgBtn.addEventListener("click", sendOrderToInstagram);
      }

      function render() {
        updateHeaderAndNav();
        var mainEl = document.getElementById("mainContent");
        if (state.activeTab === "cart") mainEl.innerHTML = renderCartHtml();
        else mainEl.innerHTML = renderCatalogHtml();
        bindEvents();
      }

      document.getElementById("langSelect").addEventListener("change", function (e) {
        state.lang = e.target.value; persistState(); render();
      });
      document.querySelectorAll(".nav-btn").forEach(function (btn) {
        btn.addEventListener("click", function () {
          state.activeTab = btn.getAttribute("data-tab"); persistState(); render();
        });
      });
      document.getElementById("igOpenBtn").addEventListener("click", function () {
        window.open("https://www.instagram.com/" + encodeURIComponent(cleanInstagramHandle(state.company.instagram)) + "/", "_blank");
      });
      document.getElementById("igCloseBtn").addEventListener("click", function () {
        document.getElementById("igOrderModal").classList.remove("open");
      });

      render();
    })();
  </script>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    return Response(HTML_PAGE, mimetype="text/html; charset=utf-8")

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "adraschi-amaki"}), 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
