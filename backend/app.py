from flask import Flask, jsonify, render_template_string, request, send_file, session, redirect, url_for, g, flash



import pandas as pd



from pathlib import Path

import sqlite3

from datetime import datetime

import math

import io
import os
import re
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash



from services.forecasting import predict_demand, get_stores, get_products
from services.store_forecasting import forecast_store_product, analyze_store_stock



app = Flask(__name__)
app.secret_key = os.environ.get("SMARTRETAIL_SECRET_KEY", "change-this-development-key-before-deployment")

# Authentication pages are intentionally kept inside this file so the existing
# inline-template application does not depend on the empty templates directory.
# ==========================================================
# SMARTRETAIL AI - AUTHENTICATION DESIGN
# ==========================================================

AUTH_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* { box-sizing: border-box; }

body {
    margin: 0;
    min-height: 100vh;
    font-family: 'Inter', Arial, sans-serif;
    background: #080f20;
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 25px;
}

.auth-container {
    width: 100%;
    max-width: 1050px;
    min-height: 620px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    background: #111c33;
    border: 1px solid #263653;
    border-radius: 22px;
    overflow: hidden;
    box-shadow: 0 25px 80px rgba(0,0,0,.4);
}

.auth-left {
    padding: 55px 45px;
    background: linear-gradient(145deg,#123b80,#0752a5,#0879a8);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.brand {
    font-size: 25px;
    font-weight: 800;
}

.brand span { color: #67e8f9; }

.left-content h1 {
    font-size: 38px;
    line-height: 1.2;
}

.left-content p {
    color: #dbeafe;
    line-height: 1.8;
    font-size: 15px;
}

.features { margin-top: 35px; }

.feature {
    display: flex;
    gap: 12px;
    align-items: center;
    margin: 20px 0;
    color: #e0f2fe;
    font-size: 14px;
}

.feature-icon {
    width: 35px;
    height: 35px;
    background: rgba(255,255,255,.15);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.left-footer {
    color: #bfdbfe;
    font-size: 12px;
}

.auth-right {
    padding: 55px 50px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.auth-right h2 {
    font-size: 30px;
    margin: 0 0 10px;
}

.subtitle {
    color: #94a3b8;
    font-size: 14px;
    margin-bottom: 28px;
}

.auth-msg {
    background: #263b5e;
    color: #dbeafe;
    padding: 12px;
    border-radius: 9px;
    margin-bottom: 18px;
    font-size: 13px;
}

.auth-form label {
    display: block;
    margin: 17px 0 8px;
    color: #dbeafe;
    font-size: 13px;
    font-weight: 600;
}

.input-wrap { position: relative; }

.auth-form input {
    width: 100%;
    padding: 14px;
    background: #0b1529;
    border: 1px solid #33445f;
    border-radius: 9px;
    outline: none;
    color: white;
    font-size: 14px;
}

.auth-form input:focus {
    border-color: #38bdf8;
    box-shadow: 0 0 0 3px rgba(56,189,248,.12);
}

.password-input { padding-right: 52px !important; }

.toggle-password {
    position: absolute;
    right: 12px;
    top: 50%;
    transform: translateY(-50%);
    border: none;
    background: transparent;
    color: #94a3b8;
    cursor: pointer;
    font-size: 19px;
    padding: 5px;
}

.submit-btn {
    width: 100%;
    margin-top: 27px;
    padding: 15px;
    border: none;
    border-radius: 9px;
    background: linear-gradient(90deg,#2563eb,#0891b2);
    color: white;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
}

.submit-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(37,99,235,.3);
}

.auth-switch {
    text-align: center;
    color: #94a3b8;
    font-size: 13px;
    margin-top: 25px;
}

.auth-switch a {
    color: #38bdf8;
    text-decoration: none;
    font-weight: 700;
}

@media(max-width:750px) {
    .auth-container { grid-template-columns: 1fr; }
    .auth-left { padding: 30px; }
    .left-content h1 { font-size: 27px; }
    .auth-right { padding: 35px 25px; }
}
</style>
"""


AUTH_SCRIPT = """
<script>
function togglePassword(inputId, buttonId) {
    const input = document.getElementById(inputId);
    const button = document.getElementById(buttonId);

    if (input.type === "password") {
        input.type = "text";
        button.textContent = "🙈";
        button.setAttribute("aria-label", "Hide password");
    } else {
        input.type = "password";
        button.textContent = "👁";
        button.setAttribute("aria-label", "Show password");
    }
}
</script>
"""


REGISTER_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SmartRetail AI - Register</title>
""" + AUTH_CSS + """
</head>
<body>

<div class="auth-container">

<section class="auth-left">

<div class="brand">SmartRetail <span>AI.</span></div>

<div class="left-content">

<h1>Smarter Retail.<br>Better Decisions.</h1>

<p>
Take control of your retail business with intelligent
demand forecasting, inventory management and stockout prediction.
</p>

<div class="features">
<div class="feature"><div class="feature-icon">📊</div>AI Demand Forecasting</div>
<div class="feature"><div class="feature-icon">📦</div>Smart Inventory Management</div>
<div class="feature"><div class="feature-icon">⚡</div>Stockout Risk Detection</div>
<div class="feature"><div class="feature-icon">📈</div>Restock Recommendations</div>
</div>

</div>

<div class="left-footer">© 2026 SmartRetail AI. All rights reserved.</div>

</section>


<section class="auth-right">

<h2>Create Account</h2>

<p class="subtitle">
Join SmartRetail AI and manage your retail business smarter.
</p>

{% with messages = get_flashed_messages() %}
{% for message in messages %}
<div class="auth-msg">{{ message }}</div>
{% endfor %}
{% endwith %}

<form method="POST" class="auth-form">

<label>Full Name</label>
<input type="text" name="name"
placeholder="Enter your full name"
maxlength="80" autocomplete="name" required>

<label>Email Address</label>
<input type="email" name="email"
placeholder="Enter your email"
maxlength="254" autocomplete="email" required>

<label>Password</label>

<div class="input-wrap">

<input type="password" name="password"
id="registerPassword"
class="password-input"
placeholder="Create a password"
minlength="8" autocomplete="new-password" required>

<button type="button"
class="toggle-password"
id="registerToggle"
onclick="togglePassword('registerPassword','registerToggle')"
aria-label="Show password">👁</button>

</div>

<button type="submit" class="submit-btn">
Create Account →
</button>

</form>

<div class="auth-switch">
Already have an account?
<a href="{{ url_for('login') }}">Log In</a>
</div>

</section>
</div>

""" + AUTH_SCRIPT + """

</body>
</html>
"""


LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SmartRetail AI - Login</title>
""" + AUTH_CSS + """
</head>
<body>

<div class="auth-container">

<section class="auth-left">

<div class="brand">SmartRetail <span>AI.</span></div>

<div class="left-content">

<h1>Welcome Back<br>to Smarter Retail.</h1>

<p>
Your intelligent retail management platform is ready.
Monitor demand, predict stockouts and make better inventory decisions.
</p>

<div class="features">
<div class="feature"><div class="feature-icon">🤖</div>Machine Learning Predictions</div>
<div class="feature"><div class="feature-icon">📊</div>Business Insights</div>
<div class="feature"><div class="feature-icon">📦</div>Inventory & Restock Analysis</div>
</div>

</div>

<div class="left-footer">© 2026 SmartRetail AI. All rights reserved.</div>

</section>


<section class="auth-right">

<h2>Welcome Back!</h2>

<p class="subtitle">
Log in to continue to your SmartRetail AI dashboard.
</p>

{% with messages = get_flashed_messages() %}
{% for message in messages %}
<div class="auth-msg">{{ message }}</div>
{% endfor %}
{% endwith %}

<form method="POST" class="auth-form">

<label>Email Address</label>

<input type="email" name="email"
placeholder="Enter your registered email"
autocomplete="email" required>

<label>Password</label>

<div class="input-wrap">

<input type="password" name="password"
id="loginPassword"
class="password-input"
placeholder="Enter your password"
autocomplete="current-password" required>

<button type="button"
class="toggle-password"
id="loginToggle"
onclick="togglePassword('loginPassword','loginToggle')"
aria-label="Show password">👁</button>

</div>

<button type="submit" class="submit-btn">
Log In →
</button>

</form>

<div class="auth-switch">
Don't have an account?
<a href="{{ url_for('register') }}">Create Account</a>
</div>

</section>
</div>

""" + AUTH_SCRIPT + """

</body>
</html>
"""


# ==================================================



# PROJECT PATH



# ==================================================



BASE_DIR = Path(__file__).resolve().parent.parent



REPORT_PATH = BASE_DIR / "reports" / "automatic_restock_report.csv"

DATA_DIR = Path(
    os.environ.get("SMARTRETAIL_DATA_DIR", BASE_DIR / "data")
)

DATA_DIR.mkdir(parents=True, exist_ok=True)

INVENTORY_DB = DATA_DIR / "inventory.db"



def get_inventory_connection():

    connection = sqlite3.connect(INVENTORY_DB)

    connection.row_factory = sqlite3.Row

    return connection



def initialize_inventory_db():
    """Create authentication tables and safely migrate legacy inventory ownership."""
    with get_inventory_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS stores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                location TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id),
                UNIQUE(user_id, name)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                store_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL,
                current_stock INTEGER NOT NULL CHECK(current_stock >= 0),
                lead_time INTEGER NOT NULL CHECK(lead_time BETWEEN 1 AND 30),
                updated_at TEXT NOT NULL,
                UNIQUE(user_id, store_id, item_id),
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)
        columns = {row[1] for row in connection.execute("PRAGMA table_info(inventory)").fetchall()}
        # Upgrade the previous single-user table without discarding any records.
        if "user_id" not in columns:
            connection.execute("ALTER TABLE inventory RENAME TO inventory_legacy_migration")
            connection.execute("""CREATE TABLE inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                store_id INTEGER NOT NULL, item_id INTEGER NOT NULL,
                current_stock INTEGER NOT NULL CHECK(current_stock >= 0),
                lead_time INTEGER NOT NULL CHECK(lead_time BETWEEN 1 AND 30),
                updated_at TEXT NOT NULL, UNIQUE(user_id, store_id, item_id),
                FOREIGN KEY(user_id) REFERENCES users(id))""")
            connection.execute("""INSERT INTO inventory
                (id, user_id, store_id, item_id, current_stock, lead_time, updated_at)
                SELECT id, NULL, store_id, item_id, current_stock, lead_time, updated_at
                FROM inventory_legacy_migration""")
            connection.execute("DROP TABLE inventory_legacy_migration")


        connection.execute("""CREATE TABLE IF NOT EXISTS store_products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            store_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            category TEXT DEFAULT '',
            sku TEXT DEFAULT '',
            current_stock INTEGER NOT NULL DEFAULT 0 CHECK(current_stock >= 0),
            lead_time INTEGER NOT NULL DEFAULT 1 CHECK(lead_time BETWEEN 1 AND 30),
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(store_id) REFERENCES stores(id),
            UNIQUE(user_id, store_id, name)
        )""")
        connection.execute("""CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            store_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            sale_date TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            unit_price REAL NOT NULL DEFAULT 0 CHECK(unit_price >= 0),
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(store_id) REFERENCES stores(id),
            FOREIGN KEY(product_id) REFERENCES store_products(id)
        )""")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_sales_owner_store_date ON sales(user_id, store_id, sale_date)")


def current_user_id():
    return session.get("user_id")


def active_data_source():
    return session.get("data_source", "kaggle")


def source_is_manager():
    return active_data_source() == "manager"


@app.before_request
def require_login():
    allowed = {"login", "register", "static"}
    if request.endpoint in allowed or request.endpoint is None:
        return None
    if not current_user_id():
        if request.path.startswith("/api/"):
            return jsonify({"error": "Please log in to continue."}), 401
        return redirect(url_for("login", next=request.path))

    user_data_only = (
        request.path in {"/stores", "/products-sales", "/bulk-import"}
        or request.path.startswith("/bulk/")
        or request.path in {"/api/stores", "/api/store-products", "/api/sales"}
        or request.path.startswith("/api/stores/")
        or request.path in {"/bulk/products", "/bulk/sales"}
    )
    if user_data_only and not source_is_manager():
        if request.path.startswith("/api/") or request.path.startswith("/bulk/"):
            return jsonify({"error": "Switch to My User Data mode to manage or upload your own stores, products and sales."}), 403
        flash("Store, product and sales management is available in My User Data mode.")
        return redirect(url_for("home"))
    return None


@app.after_request
def add_account_bar(response):
    if current_user_id() and response.mimetype == "text/html" and response.status_code == 200:
        try:
            with get_inventory_connection() as connection:
                row = connection.execute("SELECT name FROM users WHERE id=?", (current_user_id(),)).fetchone()
            name = __import__("html").escape(row["name"] if row else "Account")
            sk = "selected" if active_data_source() == "kaggle" else ""
            sm = "selected" if active_data_source() == "manager" else ""
            onchange = "fetch('/select-data-source',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({source:this.value})}).then(()=>location.reload())"
            selector = ("<label class='sr-source-label'>ACTIVE DATA SOURCE</label>"
                        "<select class='sr-source-select' id='globalDataSource' onchange=\"" + onchange + "\">"
                        "<option value='kaggle' " + sk + ">Kaggle Dataset</option>"
                        "<option value='manager' " + sm + ">My User Data</option></select>")
            body = response.get_data(as_text=True)
            if 'class="sidebar"' in body and "sr-account-panel" not in body:
                # Store/product/sales management belongs only to User Data mode.
                manager_links = ("<a href='/stores'>Manage Stores</a><a href='/products-sales'>Products &amp; Sales</a>"
                                 "<a href='/bulk-import'>Upload CSV / Excel</a>") if source_is_manager() else ""
                panel = ("<section class='sr-account-panel'><div class='sr-account-name'>Signed in as <b>" + name + "</b></div>"
                         + selector + manager_links +
                         "<a class='sr-logout' href='/logout'>Log out</a></section>")
                anchor = '<a href="/restock" class="nav-item" data-page="/restock">Restock Recommendations</a>'
                if anchor in body:
                    body = body.replace(anchor, anchor + panel, 1)
                css = ("<style>.sidebar{display:flex;flex-direction:column;overflow-y:auto;box-sizing:border-box;padding-bottom:18px}"
                       ".sr-account-panel{margin-top:auto;padding:18px 2px 4px;border-top:1px solid #ffffff2b;display:flex;flex-direction:column;gap:9px}"
                       ".sr-account-name{font-size:12px;color:#cbd5e1;line-height:1.5}.sr-source-label{font-size:10px;letter-spacing:1px;font-weight:700;color:#94a3b8}"
                       ".sr-source-select{width:100%;padding:10px;border:1px solid #475569;border-radius:8px;background:#fff;color:#172033;font-size:13px}"
                       ".sr-account-panel a{display:block;padding:10px 11px;border-radius:8px;background:#ffffff12;color:#e2e8f0!important;text-decoration:none;font-size:13px}"
                       ".sr-account-panel a:hover{background:#ffffff28}.sr-account-panel a.sr-logout{background:#7f1d1d;color:#fff!important;text-align:center}"
                       "@media(max-width:700px){.sidebar{display:flex;position:relative;width:100%;height:auto}.sr-account-panel{margin-top:18px}}</style>")
                body = body.replace("</head>", css + "</head>", 1)
            elif "sr-account-panel" not in body:
                manager_links = ("<a href='/stores'>Manage Stores</a><a href='/products-sales'>Products &amp; Sales</a><a href='/bulk-import'>Upload CSV / Excel</a>") if source_is_manager() else ""
                top = ("<div class='sr-topbar'><span class='sr-brand'>SmartRetail AI <small>Signed in as " + name + "</small></span>"
                       "<div class='sr-top-source'>Data source " + selector + "</div>"
                       "<nav><a href='/'>Dashboard</a>" + manager_links + "<a class='logout' href='/logout'>Log out</a></nav></div>")
                css = ("<style>.sr-topbar{position:sticky;top:0;z-index:9999;background:#172554;color:#fff;padding:12px 22px;display:flex;align-items:center;justify-content:space-between;gap:16px;box-shadow:0 3px 14px #0f172a20;font:14px Arial;flex-wrap:wrap}"
                       ".sr-brand{font-size:17px;font-weight:700}.sr-brand small{display:block;font-size:11px;font-weight:400;color:#cbd5e1;margin-top:3px}"
                       ".sr-top-source{display:flex;align-items:center;gap:8px;color:#cbd5e1}.sr-topbar select{padding:8px 10px;border-radius:7px;border:0;background:#fff;color:#172033}"
                       ".sr-topbar nav{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.sr-topbar nav a{color:#e2e8f0;text-decoration:none;padding:9px 11px;border-radius:7px;background:#ffffff12}"
                       ".sr-topbar nav a:hover{background:#ffffff25}.sr-topbar nav a.logout{background:#7f1d1d;color:#fff}"
                       "@media(max-width:700px){.sr-topbar{align-items:flex-start;flex-direction:column}}</style>")
                body = body.replace("</head>", css + "</head>", 1)
                body = body.replace("<body>", "<body>" + top, 1)

            # Global SmartRetail AI visual layer: applies consistently to every
            # authenticated inline-template page without changing Flask routes.
            if "</head>" in body and "sr-global-theme" not in body:
                theme_css = """
<style id="sr-global-theme">
:root{color-scheme:dark;--sr-bg:#07111f;--sr-panel:#101e31;--sr-panel2:#14243a;--sr-border:#263a54;--sr-text:#e8f1fb;--sr-muted:#9db0c7;--sr-blue:#3987ff;--sr-teal:#25d6b2;--sr-shadow:0 14px 36px rgba(0,0,0,.24)}
*{scroll-behavior:smooth}
body{background:var(--sr-bg)!important;color:var(--sr-text)!important;transition:background .25s,color .25s}
body :is(h1,h2,h3,h4,strong,b,th,label){color:var(--sr-text)}
body :is(p,small,.muted,.header p,.card h3){color:var(--sr-muted)!important}
body :is(.card,.panel,.chart-card,.table-card,.auth-wrap,.box,section.card,.chart-container+div){background:var(--sr-panel)!important;color:var(--sr-text)!important;border:1px solid var(--sr-border)!important;border-radius:16px!important;box-shadow:var(--sr-shadow)!important}
body :is(input,select,textarea){background:#0a1728!important;color:var(--sr-text)!important;border:1px solid #344b68!important;border-radius:9px!important}
body :is(input,select,textarea)::placeholder{color:#7187a2!important}
body :is(button,.refresh-btn,.auth-wrap button){background:linear-gradient(135deg,#2878f0,#426bff)!important;color:#fff!important;border:0!important;border-radius:9px!important;transition:transform .18s,filter .18s,box-shadow .18s}
body button:hover{filter:brightness(1.13);transform:translateY(-2px);box-shadow:0 8px 20px #2878f055}
body a{color:#65a9ff}
body table{color:var(--sr-text)!important}
body th{background:#172b43!important;color:#dceaff!important}
body td,body th{border-color:var(--sr-border)!important}
body tr:hover td{background:#172b43!important}
.sidebar{background:#081426!important;border-right:1px solid #1c304a;box-shadow:8px 0 30px #0002}
.sidebar .nav-item.active{background:linear-gradient(100deg,#236be0,#3987ff)!important;box-shadow:0 7px 18px #2878f044}
.sidebar a:hover{background:#ffffff12;border-radius:9px}
.sr-topbar{background:#081426!important;border-bottom:1px solid #263a54;box-shadow:0 8px 28px #0003!important}
.sr-source-select{background:#102139!important;color:#e8f1fb!important;border:1px solid #344b68!important}
body :is(.high,.error){color:#ff737d!important}body :is(.medium){color:#ffbd62!important}body :is(.low,.success){color:#35d6ad!important}
.card,.panel,.chart-card,.table-card{animation:srRise .45s ease both}
@keyframes srRise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
.sr-theme-toggle{position:fixed;right:22px;bottom:22px;z-index:10050;border:1px solid #ffffff25!important;border-radius:999px!important;padding:12px 16px!important;background:#1b3760!important;box-shadow:0 8px 25px #0005!important;font-weight:700;cursor:pointer}
.sr-theme-toggle:hover{transform:translateY(-3px) scale(1.03)}
body.sr-light{color-scheme:light;--sr-bg:#f1f5fb;--sr-panel:#fff;--sr-panel2:#f8fbff;--sr-border:#dce5f0;--sr-text:#17243a;--sr-muted:#64748b;--sr-shadow:0 10px 28px rgba(23,42,69,.08)}
body.sr-light{background:var(--sr-bg)!important;color:var(--sr-text)!important}
body.sr-light :is(h1,h2,h3,h4,strong,b,th,label){color:#17243a}
body.sr-light :is(p,small,.muted,.header p){color:#64748b!important}
body.sr-light :is(.card,.panel,.chart-card,.table-card,.auth-wrap,.box,section.card){background:#fff!important;color:#17243a!important;border-color:#dce5f0!important}
body.sr-light :is(input,select,textarea){background:#fff!important;color:#17243a!important;border-color:#cbd5e1!important}
body.sr-light th{background:#eff4fa!important;color:#17243a!important}
body.sr-light td,body.sr-light th{border-color:#e2e8f0!important}
body.sr-light tr:hover td{background:#f5f8fc!important}
body.sr-light .sidebar,body.sr-light .sr-topbar{background:#10213b!important}
/* Premium analytics dashboard layer */
:root{--sr-radius:18px}
.sidebar{width:258px!important;padding:28px 18px!important;background:linear-gradient(180deg,#081426 0%,#0c1d34 100%)!important}
.sidebar .logo{font-size:23px;letter-spacing:-.6px;margin:4px 8px 42px!important;color:#f4f8ff}
.sidebar .logo span{color:#35d9c0!important}
.sidebar h4{font-size:10px!important;letter-spacing:1.8px!important;color:#7188a6!important;padding-left:12px}
.sidebar .nav-item{display:flex!important;align-items:center;gap:12px;padding:13px 14px!important;margin:5px 0!important;border:1px solid transparent;border-radius:11px!important;color:#aebfd4!important;font-size:13px;font-weight:600;transition:all .2s ease}
.sidebar .nav-item:before{display:inline-flex;width:22px;justify-content:center;font-size:16px;opacity:.95}
.sidebar .nav-item[data-page='/']:before{content:'▦'}
.sidebar .nav-item[data-page='/forecasting']:before{content:'⌁'}
.sidebar .nav-item[data-page='/inventory']:before{content:'▤'}
.sidebar .nav-item[data-page='/stockout']:before{content:'◉'}
.sidebar .nav-item[data-page='/restock']:before{content:'↗'}
.sidebar .nav-item.active,.sidebar .nav-item:hover{background:linear-gradient(100deg,#1d5ac5,#287cf0)!important;color:#fff!important;border-color:#5798ff55;box-shadow:0 8px 22px #1766d344}
.main{margin-left:258px!important;padding:34px clamp(20px,3vw,46px)!important;max-width:1800px}
.header{padding:8px 0 26px;border-bottom:1px solid var(--sr-border);margin-bottom:26px;gap:20px}
.header h1{font-size:clamp(25px,2.4vw,34px);letter-spacing:-1px;margin-bottom:8px}
.header p{font-size:13px;letter-spacing:.1px}
.refresh-btn{padding:12px 18px!important;font-size:13px;font-weight:700;box-shadow:0 8px 20px #2878f033}
.cards{grid-template-columns:repeat(auto-fit,minmax(175px,1fr))!important;gap:16px!important;margin-bottom:22px!important}
.main .cards .card{position:relative;overflow:hidden;padding:20px!important;min-height:118px;border-radius:16px!important;background:linear-gradient(145deg,#12243a,#0e1b2d)!important;transition:transform .22s,border-color .22s!important}
.main .cards .card:before{content:'';position:absolute;top:0;left:0;width:100%;height:3px;background:linear-gradient(90deg,#368bff,#29d9bd)}
.main .cards .card:hover{transform:translateY(-4px);border-color:#3987ff88!important}
.main .cards .card h3{font-size:11px!important;text-transform:uppercase;letter-spacing:1px;color:#91a8c4!important;margin-bottom:15px!important}
.main .cards .card h2{font-size:30px!important;letter-spacing:-1px;color:#f3f8ff!important}
.charts{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:18px!important}
.chart-card,.table-card{padding:23px!important;border-radius:17px!important;min-width:0}
.chart-card h3,.table-card h3{font-size:15px;letter-spacing:-.2px;margin-bottom:18px}
.chart-container{height:300px!important}
.table-card{overflow:hidden}
.table-heading{margin-bottom:18px}
.filters input{min-width:210px}
table{font-size:13px}
th{font-size:10px;text-transform:uppercase;letter-spacing:.8px}
td{padding:14px 12px!important}
/* Consistent professional layout for forecasting, inventory and analysis screens */
body:has(.container),body:has(.wrap){background:radial-gradient(ellipse at 85% 0%,#142d4d 0%,#07111f 48%)!important}
.container,.wrap{max-width:1440px!important;margin:0 auto!important;padding:34px clamp(16px,3vw,42px)!important}
.top{padding-bottom:20px;border-bottom:1px solid var(--sr-border);margin-bottom:24px}
.top h1,.container h1,.wrap h1{font-size:clamp(25px,2.4vw,34px);letter-spacing:-1px}
.panel,.wrap .card,.wrap .panel{padding:24px!important;border-radius:17px!important}
.controls{gap:16px!important}
.controls label,label{font-size:12px;letter-spacing:.3px;color:var(--sr-muted)!important}
.controls select,select,input,textarea{min-height:43px}
.container button,.wrap button{min-height:43px;font-weight:700;letter-spacing:.1px}
.container .cards{grid-template-columns:repeat(auto-fit,minmax(190px,1fr))!important}
.container .cards .card{background:linear-gradient(145deg,#12243a,#0e1b2d)!important;border:1px solid var(--sr-border)!important}
.chart-box{height:370px!important}
.error{border:1px solid #f8717155!important;border-radius:10px!important}
.sr-account-panel{padding-top:18px!important}
@media(max-width:900px){.charts{grid-template-columns:1fr!important}.main{margin-left:0!important}.sidebar{width:100%!important;height:auto!important;position:relative!important}.sidebar .logo{margin-bottom:20px!important}.main{padding:20px!important}}
@media(max-width:600px){.header{align-items:flex-start;flex-direction:column}.main .cards{grid-template-columns:repeat(2,minmax(0,1fr))!important}.filters{width:100%;flex-wrap:wrap}.filters input{min-width:0;width:100%}.chart-container{height:250px!important}.container,.wrap{padding:18px!important}}
@media(prefers-reduced-motion:reduce){.main .cards .card,.sidebar .nav-item{transition:none!important}}
@media(max-width:760px){.main{margin-left:0!important;padding:18px!important}.sidebar{z-index:1000}.sr-theme-toggle{right:12px;bottom:12px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
</style>"""
                body = body.replace("</head>", theme_css + "</head>", 1)
            if "</body>" in body and "sr-theme-toggle" not in body:
                theme_js = """
<button class="sr-theme-toggle" id="srThemeToggle" type="button" aria-label="Toggle light and dark theme">☀️ Light mode</button>
<script>
(()=> {
 const key='smartretail-theme';
 const saved=localStorage.getItem(key);
 if(saved==='light') document.body.classList.add('sr-light');
 const btn=document.getElementById('srThemeToggle');
 const paint=()=>{const light=document.body.classList.contains('sr-light');btn.textContent=light?'🌙 Dark mode':'☀️ Light mode';};
 btn.addEventListener('click',()=>{document.body.classList.toggle('sr-light');localStorage.setItem(key,document.body.classList.contains('sr-light')?'light':'dark');paint();});
 paint();
 // Add a small accessible loading state to forms and prevent accidental double submits.
 document.querySelectorAll('form').forEach(form=>form.addEventListener('submit',()=>{
   const submit=form.querySelector('button[type="submit"],button:not([type])');
   if(submit && !submit.dataset.keepLabel){submit.dataset.keepLabel=submit.textContent;submit.textContent='Please wait…';submit.style.opacity='.75';}
 }));
})();
</script>
"""
                body = body.replace("</body>", theme_js + "</body>", 1)
            response.set_data(body)
        except Exception:
            pass
    return response



@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user_id():
        return redirect(url_for("choose_data_source"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name and email, and use a password of at least 8 characters.")
            return render_template_string(REGISTER_HTML), 400
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter a valid email address.")
            return render_template_string(REGISTER_HTML), 400
        try:
            with get_inventory_connection() as connection:
                cursor = connection.execute(
                    "INSERT INTO users(name,email,password_hash,created_at) VALUES(?,?,?,?)",
                    (name, email, generate_password_hash(password), datetime.now().isoformat(timespec="seconds"))
                )
                user_id = cursor.lastrowid
                # The first account adopts existing unowned inventory from the original single-user app.
                user_count = connection.execute("SELECT COUNT(*) FROM users").fetchone()[0]
                if user_count == 1:
                    connection.execute("UPDATE inventory SET user_id=? WHERE user_id IS NULL", (user_id,))
            session.clear()
            session["user_id"] = user_id
            session["user_name"] = name
            return redirect(url_for("choose_data_source"))
        except sqlite3.IntegrityError:
            flash("An account with this email already exists. Please log in.")
            return render_template_string(REGISTER_HTML), 409
    return render_template_string(REGISTER_HTML)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user_id():
        return redirect(url_for("home"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_inventory_connection() as connection:
            user = connection.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("choose_data_source"))
        flash("Incorrect email or password.")
        return render_template_string(LOGIN_HTML), 401
    return render_template_string(LOGIN_HTML)


@app.route("/choose-data-source", methods=["GET", "POST"])
def choose_data_source():
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form
        source = str(data.get("source", "kaggle")).lower()
        if source not in ("kaggle", "manager"):
            return jsonify({"error": "Choose Kaggle or User Data."}), 400
        session["data_source"] = source
        return redirect(url_for("home")) if not request.is_json else jsonify({"message": "Data source selected.", "source": source})
    return render_template_string("""<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Select Data - SmartRetail AI</title><style>body{font-family:Arial;background:#f3f6fb;margin:0;color:#172033}.box{max-width:650px;margin:10vh auto;background:white;padding:32px;border-radius:14px;box-shadow:0 5px 25px #0001}.choices{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:25px}.choice{padding:25px;border:2px solid #dbeafe;border-radius:12px;background:#f8fbff;cursor:pointer;text-align:left}.choice:hover{border-color:#2563eb}.choice h2{margin:0 0 10px;color:#1d4ed8}.choice p{color:#64748b;line-height:1.5}@media(max-width:600px){.choices{grid-template-columns:1fr}}</style></head><body><main class='box'><h1>Select your data source</h1><p>Choose which dataset SmartRetail AI should use across the Dashboard, Demand Forecasting, Stockout Analysis, Manager Inventory and Restock Recommendations.</p><div class='choices'><form method='post'><input type='hidden' name='source' value='kaggle'><button class='choice'><h2>Kaggle Dataset</h2><p>Use the historical retail dataset and trained ML model.</p></button></form><form method='post'><input type='hidden' name='source' value='manager'><button class='choice'><h2>My User Data</h2><p>Use only the stores, products, sales and inventory created in your account.</p></button></form></div></main></body></html>""")


@app.route("/select-data-source", methods=["POST"])
def set_data_source():
    data = request.get_json(silent=True) or request.form
    source = str(data.get("source", "")).lower()
    if source not in ("kaggle", "manager"):
        return jsonify({"error": "Invalid data source."}), 400
    session["data_source"] = source
    return jsonify({"message": "Data source updated.", "source": source})


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

STORE_HTML = """<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>SmartRetail AI - Stores</title>
<style>body{font-family:Arial,sans-serif;background:#f3f6fb;color:#172033;margin:0}.wrap{max-width:900px;margin:35px auto;padding:20px}.card{background:white;padding:24px;border-radius:12px;box-shadow:0 5px 20px #17203312;margin-bottom:20px}input{padding:11px;border:1px solid #cbd5e1;border-radius:6px;margin:6px 8px 6px 0}button{padding:11px 16px;border:0;border-radius:6px;background:#2563eb;color:white;cursor:pointer}.delete{background:#dc2626}.muted{color:#64748b}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:12px;border-bottom:1px solid #e2e8f0}.msg{padding:10px;background:#eff6ff;border-radius:6px;margin:10px 0}</style></head><body>
<div class='wrap'><div class='card'><h1>Store Management</h1><p class='muted'>Create and manage stores belonging to your account. Other users cannot see these stores.</p><p><a href='/'>← Back to Dashboard</a></p><div id='msg' class='msg' style='display:none'></div>
<form id='storeForm'><input id='name' name='name' placeholder='Store name' maxlength='100' required><input id='location' name='location' placeholder='Location (optional)' maxlength='150'><button type='submit'>Create Store</button></form></div>
<div class='card'><h2>Your stores</h2><table><thead><tr><th>Store</th><th>Location</th><th>Created</th><th>Action</th></tr></thead><tbody id='stores'><tr><td colspan='4'>Loading...</td></tr></tbody></table></div></div>
<script>
async function loadStores(){const tb=document.getElementById('stores');try{const r=await fetch('/api/stores');const d=await r.json();if(!r.ok)throw Error(d.error||'Unable to load stores');tb.innerHTML=d.stores.length?d.stores.map(x=>`<tr><td>${escapeHtml(x.name)}</td><td>${escapeHtml(x.location||'—')}</td><td>${escapeHtml(x.created_at)}</td><td><button class='delete' onclick='deleteStore(${x.id})'>Delete</button></td></tr>`).join(''):'<tr><td colspan="4">You have not created any stores yet.</td></tr>'}catch(e){tb.innerHTML=`<tr><td colspan="4">${e.message}</td></tr>`}}
function escapeHtml(v){return String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
document.getElementById('storeForm').addEventListener('submit',async e=>{e.preventDefault();const msg=document.getElementById('msg');try{const r=await fetch('/api/stores',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:document.getElementById('name').value,location:document.getElementById('location').value})});const d=await r.json();if(!r.ok)throw Error(d.error||'Could not create store');msg.style.display='block';msg.textContent=d.message;document.getElementById('storeForm').reset();loadStores()}catch(err){msg.style.display='block';msg.textContent=err.message}});
async function deleteStore(id){if(!confirm('Delete this store? This cannot be undone.'))return;const r=await fetch('/api/stores/'+id,{method:'DELETE'});const d=await r.json();const msg=document.getElementById('msg');msg.style.display='block';msg.textContent=d.message||d.error;loadStores()}loadStores();
</script></body></html>"""

@app.route("/stores")
def stores_page():
    return render_template_string(STORE_HTML)

@app.route("/api/stores", methods=["GET", "POST"])
def stores_api():
    user_id = current_user_id()
    if request.method == "GET":
        with get_inventory_connection() as connection:
            rows = connection.execute(
                "SELECT id, name, location, created_at FROM stores WHERE user_id=? ORDER BY id DESC",
                (user_id,)
            ).fetchall()
        return jsonify({"stores": [dict(row) for row in rows]})
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    location = str(data.get("location", "")).strip()
    if not name or len(name) > 100 or len(location) > 150:
        return jsonify({"error": "Enter a store name (maximum 100 characters) and a location up to 150 characters."}), 400
    try:
        with get_inventory_connection() as connection:
            cursor = connection.execute(
                "INSERT INTO stores(user_id,name,location,created_at) VALUES(?,?,?,?)",
                (user_id, name, location, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            )
        return jsonify({"message": "Store created successfully.", "store_id": cursor.lastrowid}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "You already have a store with this name."}), 409

@app.route("/api/stores/<int:store_id>", methods=["DELETE"])
def store_detail_api(store_id):
    with get_inventory_connection() as connection:
        row = connection.execute("SELECT id FROM stores WHERE id=? AND user_id=?", (store_id, current_user_id())).fetchone()
        if not row:
            return jsonify({"error": "Store not found in your account."}), 404
        connection.execute("DELETE FROM stores WHERE id=? AND user_id=?", (store_id, current_user_id()))
    return jsonify({"message": "Store deleted successfully."})

PRODUCTS_SALES_HTML = """<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Products & Sales - SmartRetail AI</title>
<style>body{font-family:Arial,sans-serif;background:#f3f6fb;color:#172033;margin:0}.wrap{max-width:1100px;margin:28px auto;padding:18px}.card{background:#fff;padding:22px;border-radius:12px;box-shadow:0 5px 20px #17203312;margin:18px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}label{display:block;font-weight:600;margin:8px 0 5px}input,select{box-sizing:border-box;width:100%;padding:10px;border:1px solid #cbd5e1;border-radius:6px}button{padding:11px 16px;border:0;border-radius:6px;background:#2563eb;color:white;cursor:pointer;margin-top:12px}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:10px;border-bottom:1px solid #e2e8f0}.muted{color:#64748b}.msg{padding:10px;background:#eff6ff;border-radius:7px;display:none;margin:10px 0}.danger{background:#dc2626}.tablewrap{overflow:auto}</style></head><body><main class='wrap'><h1>Products & Sales Management</h1><p class='muted'>Products and sales are separated by store and account. Add each shop's own data here.</p><p><a href='/stores'>← Manage Stores</a> | <a href='/bulk-import'>Bulk CSV/Excel Import</a> | <a href='/'>Dashboard</a></p><div id='msg' class='msg'></div>
<section class='card'><h2>1. Add a product to a store</h2><div class='grid'><div><label>Store</label><select id='productStore'></select></div><div><label>Product name</label><input id='productName' maxlength='100' placeholder='e.g. Basmati Rice'></div><div><label>Category</label><input id='category' maxlength='80' placeholder='e.g. Grocery'></div><div><label>SKU (optional)</label><input id='sku' maxlength='50' placeholder='e.g. RICE-001'></div><div><label>Opening stock (units)</label><input id='stock' type='number' min='0' step='1' value='0'></div><div><label>Supplier lead time (days)</label><input id='lead' type='number' min='1' max='30' step='1' value='1'></div></div><button onclick='addProduct()'>Save Product</button></section>
<section class='card'><h2>2. Your store products</h2><div class='tablewrap'><table><thead><tr><th>Store</th><th>Product</th><th>Category</th><th>SKU</th><th>Stock</th><th>Lead time</th></tr></thead><tbody id='products'><tr><td colspan='6'>Loading...</td></tr></tbody></table></div></section>
<section class='card'><h2>3. Record a sale</h2><div class='grid'><div><label>Store</label><select id='saleStore' onchange='loadSaleProducts()'></select></div><div><label>Product</label><select id='saleProduct'></select></div><div><label>Sale date</label><input id='saleDate' type='date'></div><div><label>Quantity sold</label><input id='quantity' type='number' min='1' step='1' value='1'></div><div><label>Unit selling price (optional)</label><input id='price' type='number' min='0' step='0.01' value='0'></div></div><button onclick='addSale()'>Save Sale</button></section>
<section class='card'><h2>4. Recent sales</h2><div class='tablewrap'><table><thead><tr><th>Date</th><th>Store</th><th>Product</th><th>Quantity</th><th>Unit price</th></tr></thead><tbody id='sales'><tr><td colspan='5'>Loading...</td></tr></tbody></table></div></section></main>
<script>
let stores=[],products=[];const today=new Date();document.getElementById('saleDate').value=today.toISOString().slice(0,10);
function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function message(t){const m=document.getElementById('msg');m.style.display='block';m.textContent=t}
async function api(url,opts={}){const r=await fetch(url,{...opts,headers:{'Content-Type':'application/json',...(opts.headers||{})}});const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d}
async function init(){try{const d=await api('/api/stores');stores=d.stores;for(const id of ['productStore','saleStore'])document.getElementById(id).innerHTML=stores.map(x=>`<option value='${x.id}'>${esc(x.name)}</option>`).join('');if(!stores.length){message('Create a store first on the Store Management page.');return}await loadProducts();await loadSaleProducts();await loadSales()}catch(e){message(e.message)}}
async function addProduct(){try{const d=await api('/api/store-products',{method:'POST',body:JSON.stringify({store_id:+document.getElementById('productStore').value,name:document.getElementById('productName').value,category:document.getElementById('category').value,sku:document.getElementById('sku').value,current_stock:+document.getElementById('stock').value,lead_time:+document.getElementById('lead').value})});message(d.message);document.getElementById('productName').value='';document.getElementById('category').value='';document.getElementById('sku').value='';await loadProducts();await loadSaleProducts()}catch(e){message(e.message)}}
async function loadProducts(){const d=await api('/api/store-products');products=d.products;document.getElementById('products').innerHTML=products.length?products.map(x=>`<tr><td>${esc(x.store_name)}</td><td>${esc(x.name)}</td><td>${esc(x.category)}</td><td>${esc(x.sku)}</td><td>${x.current_stock}</td><td>${x.lead_time} days</td></tr>`).join(''):'<tr><td colspan="6">No products added yet.</td></tr>'}
async function loadSaleProducts(){const sid=+document.getElementById('saleStore').value;const list=products.filter(x=>x.store_id===sid);document.getElementById('saleProduct').innerHTML=list.map(x=>`<option value='${x.id}'>${esc(x.name)}</option>`).join('')||'<option value="">Add a product first</option>'}
async function addSale(){try{const d=await api('/api/sales',{method:'POST',body:JSON.stringify({store_id:+document.getElementById('saleStore').value,product_id:+document.getElementById('saleProduct').value,sale_date:document.getElementById('saleDate').value,quantity:+document.getElementById('quantity').value,unit_price:+document.getElementById('price').value})});message(d.message);await loadSales()}catch(e){message(e.message)}}
async function loadSales(){const d=await api('/api/sales');document.getElementById('sales').innerHTML=d.sales.length?d.sales.map(x=>`<tr><td>${esc(x.sale_date)}</td><td>${esc(x.store_name)}</td><td>${esc(x.product_name)}</td><td>${x.quantity}</td><td>${Number(x.unit_price).toFixed(2)}</td></tr>`).join(''):'<tr><td colspan="5">No sales recorded yet.</td></tr>'}
init();
</script></body></html>"""

@app.route("/products-sales")
def products_sales_page():
    return render_template_string(PRODUCTS_SALES_HTML)

@app.route("/api/store-products", methods=["GET", "POST"])
def store_products_api():
    user_id = current_user_id()
    with get_inventory_connection() as connection:
        if request.method == "GET":
            rows = connection.execute("""SELECT p.id,p.store_id,s.name AS store_name,p.name,p.category,p.sku,p.current_stock,p.lead_time,p.created_at
                FROM store_products p JOIN stores s ON s.id=p.store_id
                WHERE p.user_id=? ORDER BY s.name,p.name""", (user_id,)).fetchall()
            return jsonify({"products": [dict(r) for r in rows]})
        data = request.get_json(silent=True) or {}
        try:
            store_id=int(data.get("store_id")); stock=int(data.get("current_stock",0)); lead=int(data.get("lead_time",1))
        except (TypeError, ValueError):
            return jsonify({"error":"Choose a store and enter valid whole-number stock and lead time."}),400
        name=str(data.get("name","")).strip(); category=str(data.get("category","")).strip(); sku=str(data.get("sku","")).strip()
        owned=connection.execute("SELECT id FROM stores WHERE id=? AND user_id=?",(store_id,user_id)).fetchone()
        if not owned: return jsonify({"error":"That store does not belong to your account."}),403
        if not name or len(name)>100 or len(category)>80 or len(sku)>50 or stock<0 or not 1<=lead<=30:
            return jsonify({"error":"Enter a product name, non-negative stock, and lead time from 1 to 30 days."}),400
        try:
            cur=connection.execute("""INSERT INTO store_products(user_id,store_id,name,category,sku,current_stock,lead_time,created_at)
                VALUES(?,?,?,?,?,?,?,?)""",(user_id,store_id,name,category,sku,stock,lead,datetime.now().isoformat(timespec="seconds")))
            return jsonify({"message":"Product added to this store.","product_id":cur.lastrowid}),201
        except sqlite3.IntegrityError:
            return jsonify({"error":"A product with this name already exists in this store."}),409

@app.route("/api/sales", methods=["GET", "POST"])
def sales_api():
    user_id=current_user_id()
    with get_inventory_connection() as connection:
        if request.method=="GET":
            rows=connection.execute("""SELECT x.id,x.sale_date,x.quantity,x.unit_price,s.name AS store_name,p.name AS product_name
                FROM sales x JOIN stores s ON s.id=x.store_id JOIN store_products p ON p.id=x.product_id
                WHERE x.user_id=? ORDER BY x.sale_date DESC,x.id DESC LIMIT 100""",(user_id,)).fetchall()
            return jsonify({"sales":[dict(r) for r in rows]})
        data=request.get_json(silent=True) or {}
        try:
            store_id=int(data.get("store_id")); product_id=int(data.get("product_id")); quantity=int(data.get("quantity")); price=float(data.get("unit_price",0))
            sale_date=str(data.get("sale_date",""))
            datetime.strptime(sale_date,"%Y-%m-%d")
        except (TypeError,ValueError):
            return jsonify({"error":"Enter a valid store, product, date, quantity and price."}),400
        product=connection.execute("SELECT id FROM store_products WHERE id=? AND store_id=? AND user_id=?",(product_id,store_id,user_id)).fetchone()
        if not product: return jsonify({"error":"Select a product belonging to the selected store and your account."}),403
        if quantity<=0 or price<0:
            return jsonify({"error":"Quantity must be greater than zero and price cannot be negative."}),400
        connection.execute("""INSERT INTO sales(user_id,store_id,product_id,sale_date,quantity,unit_price,created_at)
            VALUES(?,?,?,?,?,?,?)""",(user_id,store_id,product_id,sale_date,quantity,price,datetime.now().isoformat(timespec="seconds")))
        return jsonify({"message":"Sale recorded successfully."}),201


@app.route("/api/store-forecast", methods=["POST"])
def store_forecast_api():
    data = request.get_json(silent=True) or {}
    try:
        store_id = int(data["store_id"])
        product_id = int(data["product_id"])
        days = int(data.get("days", 7))
        with get_inventory_connection() as connection:
            result = forecast_store_product(
                connection, current_user_id(), store_id, product_id, days
            )
        return jsonify(result)
    except KeyError:
        return jsonify({"error": "Store ID and product ID are required."}), 400
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        app.logger.exception("Store-specific forecast failed")
        return jsonify({"error": "Forecast failed. Check the application log."}), 500


@app.route("/api/store-stock-analysis", methods=["POST"])
def store_stock_analysis_api():
    data = request.get_json(silent=True) or {}
    try:
        store_id = int(data["store_id"])
        product_id = int(data["product_id"])
        with get_inventory_connection() as connection:
            result = analyze_store_stock(
                connection, current_user_id(), store_id, product_id
            )
        return jsonify(result)
    except KeyError:
        return jsonify({"error": "Store ID and product ID are required."}), 400
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        app.logger.exception("Store stock analysis failed")
        return jsonify({"error": "Stock analysis failed. Check the application log."}), 500


# ==================================================
# BULK IMPORT / EXPORT (CSV + Excel)
# ==================================================
BULK_IMPORT_HTML = r"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bulk Import - SmartRetail AI</title>
<style>body{font-family:Arial;background:#f3f6fb;color:#172033;margin:0}.wrap{max-width:1050px;margin:28px auto;padding:18px}.card{background:white;padding:22px;border-radius:12px;box-shadow:0 5px 20px #17203312;margin:18px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:18px}input,select{box-sizing:border-box;width:100%;padding:10px;border:1px solid #cbd5e1;border-radius:6px;margin:7px 0}button{padding:11px 16px;background:#2563eb;color:white;border:0;border-radius:6px;cursor:pointer}.muted{color:#64748b}.result{white-space:pre-wrap;background:#eff6ff;padding:12px;border-radius:8px;margin-top:12px}.error{background:#fff1f2;color:#9f1239}.good{background:#ecfdf5;color:#065f46}</style></head><body><main class="wrap"><h1>Bulk Data Import</h1><p class="muted">Import hundreds or thousands of rows at once. Every row is saved only to the selected store in your account.</p><p><a href="/products-sales">← Products & Sales</a> | <a href="/">Dashboard</a></p>
<div class="grid"><section class="card"><h2>1. Bulk product import</h2><p>Required columns: <b>name</b>. Optional: category, sku, current_stock, lead_time.</p><a href="/bulk/template/products">Download product CSV template</a><form id="productForm"><label>Choose store</label><select name="store_id" id="productStore" required></select><label>CSV or Excel file</label><input type="file" name="file" accept=".csv,.xlsx,.xls" required><button>Upload products</button></form><div id="productResult" class="result" hidden></div></section>
<section class="card"><h2>2. Bulk sales import</h2><p>Required columns: <b>sale_date, product_sku (or product_name), quantity</b>. Optional: unit_price.</p><a href="/bulk/template/sales">Download sales CSV template</a><form id="salesForm"><label>Choose store</label><select name="store_id" id="salesStore" required></select><label>CSV or Excel file</label><input type="file" name="file" accept=".csv,.xlsx,.xls" required><button>Upload sales</button></form><div id="salesResult" class="result" hidden></div></section></div>
<section class="card"><h2>How it works</h2><ol><li>Download the template.</li><li>Fill rows in Excel. Do not rename the column headings.</li><li>Choose the correct store and upload.</li><li>Review imported and rejected row counts.</li></ol><p class="muted">Duplicate product names/SKUs are skipped. Invalid rows are rejected and listed in the result. Existing data is not deleted.</p></section></main>
<script>
async function loadStores(){let r=await fetch('/api/stores'),d=await r.json();if(!r.ok)throw Error(d.error||'Could not load stores');for(let id of ['productStore','salesStore']){let s=document.getElementById(id);s.innerHTML='<option value="">Select store</option>'+d.stores.map(x=>`<option value="${x.id}">${esc(x.name)} — ${esc(x.location||'')}</option>`).join('')}}
function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function upload(formId,url,resultId){let f=document.getElementById(formId),out=document.getElementById(resultId),fd=new FormData(f);out.hidden=false;out.className='result';out.textContent='Uploading and validating rows...';try{let r=await fetch(url,{method:'POST',body:fd}),d=await r.json();out.className='result '+(r.ok?'good':'error');out.textContent=(d.message||d.error||'Import finished')+'\n\nImported: '+(d.imported??0)+'\nSkipped / failed: '+(d.failed??0)+(d.errors?.length?'\n\nFirst row errors:\n'+d.errors.join('\n'):'');if(r.ok)f.querySelector('input[type=file]').value=''}catch(e){out.className='result error';out.textContent=e.message}}
document.getElementById('productForm').addEventListener('submit',e=>{e.preventDefault();upload('productForm','/bulk/products','productResult')});document.getElementById('salesForm').addEventListener('submit',e=>{e.preventDefault();upload('salesForm','/bulk/sales','salesResult')});loadStores().catch(e=>alert(e.message));
</script></body></html>"""

def read_uploaded_table(file_storage):
    filename = (file_storage.filename or '').lower()
    if not filename:
        raise ValueError('Choose a file first.')
    if filename.endswith('.csv'):
        frame = pd.read_csv(file_storage)
    elif filename.endswith(('.xlsx', '.xls')):
        frame = pd.read_excel(file_storage)
    else:
        raise ValueError('Only CSV, XLSX and XLS files are supported.')
    frame.columns = [str(c).strip().lower().replace(' ', '_') for c in frame.columns]
    return frame.fillna('')

@app.route('/bulk-import')
def bulk_import_page():
    return render_template_string(BULK_IMPORT_HTML)

@app.route('/bulk/template/<kind>')
def bulk_template(kind):
    templates = {
      'products': 'name,category,sku,current_stock,lead_time\nRice,Grocery,RICE001,100,3\nSugar,Grocery,SUG001,80,2\n',
      'sales': 'sale_date,product_sku,product_name,quantity,unit_price\n2026-11-01,RICE001,,15,60\n2026-11-02,,Sugar,10,45\n'
    }
    if kind not in templates: return jsonify({'error':'Unknown template.'}),404
    return send_file(io.BytesIO(templates[kind].encode('utf-8-sig')), mimetype='text/csv', as_attachment=True, download_name=f'smartretail_{kind}_template.csv')

@app.route('/bulk/products', methods=['POST'])
def bulk_products_import():
    user_id=current_user_id(); errors=[]; imported=failed=0
    try:
        store_id=int(request.form.get('store_id',''))
        frame=read_uploaded_table(request.files.get('file'))
    except Exception as e: return jsonify({'error':str(e)}),400
    if len(frame)>20000: return jsonify({'error':'Maximum 20,000 rows per upload.'}),400
    if 'name' not in frame.columns: return jsonify({'error':'Missing required column: name'}),400
    with get_inventory_connection() as con:
        if not con.execute('SELECT 1 FROM stores WHERE id=? AND user_id=?',(store_id,user_id)).fetchone(): return jsonify({'error':'Selected store is not in your account.'}),403
        for idx,row in frame.iterrows():
            line=idx+2
            try:
                name=str(row.get('name','')).strip(); category=str(row.get('category','')).strip(); sku=str(row.get('sku','')).strip()
                stock=int(float(row.get('current_stock',0) or 0)); lead=int(float(row.get('lead_time',1) or 1))
                if not name or len(name)>100 or stock<0 or not 1<=lead<=30: raise ValueError('invalid name, stock, or lead_time')
                con.execute('INSERT INTO store_products(user_id,store_id,name,category,sku,current_stock,lead_time,created_at) VALUES(?,?,?,?,?,?,?,?)',(user_id,store_id,name,category,sku,stock,lead,datetime.now().isoformat(timespec='seconds')))
                imported+=1
            except sqlite3.IntegrityError: failed+=1; errors.append(f'Row {line}: duplicate product name in this store.')
            except Exception as e: failed+=1; errors.append(f'Row {line}: {e}')
            if len(errors)>=50: break
    return jsonify({'message':'Product import completed. Existing records were preserved.','imported':imported,'failed':failed,'errors':errors})

@app.route('/bulk/sales', methods=['POST'])
def bulk_sales_import():
    user_id=current_user_id(); errors=[]; imported=failed=0
    try:
        store_id=int(request.form.get('store_id','')); frame=read_uploaded_table(request.files.get('file'))
    except Exception as e: return jsonify({'error':str(e)}),400
    if len(frame)>50000: return jsonify({'error':'Maximum 50,000 rows per upload.'}),400
    if 'sale_date' not in frame.columns or 'quantity' not in frame.columns or not ({'product_sku','product_name'} & set(frame.columns)):
        return jsonify({'error':'Required columns: sale_date, quantity, and product_sku or product_name.'}),400
    with get_inventory_connection() as con:
        if not con.execute('SELECT 1 FROM stores WHERE id=? AND user_id=?',(store_id,user_id)).fetchone(): return jsonify({'error':'Selected store is not in your account.'}),403
        for idx,row in frame.iterrows():
            line=idx+2
            try:
                sku=str(row.get('product_sku','')).strip(); name=str(row.get('product_name','')).strip()
                if sku: product=con.execute('SELECT id FROM store_products WHERE user_id=? AND store_id=? AND sku=?',(user_id,store_id,sku)).fetchone()
                else: product=con.execute('SELECT id FROM store_products WHERE user_id=? AND store_id=? AND name=?',(user_id,store_id,name)).fetchone()
                if not product: raise ValueError('product not found in selected store (check SKU/name)')
                date_value=str(row.get('sale_date','')).strip()
                # Accept common Excel date display and ISO date formats.
                parsed=pd.to_datetime(date_value,errors='raise')
                sale_date=parsed.strftime('%Y-%m-%d')
                quantity=int(float(row.get('quantity',''))); price=float(row.get('unit_price',0) or 0)
                if quantity<=0 or price<0: raise ValueError('quantity must be > 0 and price must be >= 0')
                con.execute('INSERT INTO sales(user_id,store_id,product_id,sale_date,quantity,unit_price,created_at) VALUES(?,?,?,?,?,?,?)',(user_id,store_id,product['id'],sale_date,quantity,price,datetime.now().isoformat(timespec='seconds')))
                imported+=1
            except Exception as e: failed+=1; errors.append(f'Row {line}: {e}')
            if len(errors)>=50: break
    return jsonify({'message':'Sales import completed. Existing records were preserved.','imported':imported,'failed':failed,'errors':errors})


initialize_inventory_db()



# ==================================================*

# LIVE INVENTORY + FORECAST CALCULATIONS*

# ==================================================*



def get_inventory_records():

    connection = get_inventory_connection()

    try:

        rows = connection.execute("""

            SELECT store_id, item_id, current_stock, lead_time, updated_at

            FROM inventory

            WHERE user_id = ?

            ORDER BY store_id, item_id

        """, (current_user_id(),)).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()





def calculate_inventory_record(record):

    store_id = int(record["store_id"])

    item_id = int(record["item_id"])

    current_stock = int(record["current_stock"])

    lead_time = int(record["lead_time"])



    forecast = predict_demand(store_id, item_id, lead_time)

    expected_demand = float(forecast["total_predicted_demand"])

    average_daily = float(forecast["average_daily_demand"])

    safety_stock = average_daily * 0.5

    required_stock = expected_demand + safety_stock

    recommended_order = max(0, math.ceil(required_stock - current_stock))



    if current_stock < expected_demand:

        risk = "HIGH"

    elif current_stock < required_stock:

        risk = "MEDIUM"

    else:

        risk = "LOW"



    return {

        "store_id": store_id,

        "item_id": item_id,

        "product": f"Product {item_id}",

        "current_stock": current_stock,

        "lead_time": lead_time,

        "expected_demand": round(expected_demand, 2),

        "average_daily_demand": round(average_daily, 2),

        "safety_stock": round(safety_stock, 2),

        "required_stock": round(required_stock, 2),

        "recommended_order": recommended_order,

        "risk": risk,

        "risk_status": risk,

        "forecasts": forecast["forecasts"],

        "updated_at": record.get("updated_at")

    }





def build_live_restock_data():

    results, errors = [], []

    for record in get_inventory_records():

        try:

            results.append(calculate_inventory_record(record))

        except Exception as error:

            errors.append({

                "store_id": record["store_id"],

                "item_id": record["item_id"],

                "error": str(error)

            })

    results.sort(key=lambda item: (

        {"HIGH": 0, "MEDIUM": 1, "LOW": 2}[item["risk"]],

        -item["recommended_order"]

    ))

    return results, errors



# ==================================================



# LOAD CSV FILE



# ==================================================



def load_report():



    if not REPORT_PATH.exists():



        raise FileNotFoundError(



            f"Report file not found: {REPORT_PATH}"



        )



    df = pd.read_csv(REPORT_PATH)



    if df.empty:



        raise ValueError("The restock report is empty.")



    df.columns = [



        str(column).strip().lower().replace(" ", "_")



        for column in df.columns



    ]



    return df



# ==================================================



# FIND CSV COLUMNS



# ==================================================



def find_column(df, possible_names):



    for name in possible_names:



        if name in df.columns:



            return name



    return None



# ==================================================



# PREPARE DASHBOARD DATA



# ==================================================



def prepare_dashboard_data():



    df = load_report()



    # Find required columns



    product_col = find_column(



        df,



        ["product", "product_id", "product_name", "item", "item_id"]



    )



    stock_col = find_column(



        df,



        ["current_stock", "stock", "available_stock"]



    )



    demand_col = find_column(



        df,



        ["expected_demand", "forecast_demand", "predicted_demand"]



    )



    safety_col = find_column(



        df,



        ["safety_stock"]



    )



    required_col = find_column(



        df,



        ["required_stock", "required_inventory"]



    )



    risk_col = find_column(



        df,



        ["risk_status", "risk", "risk_level", "stockout_risk"]



    )



    order_col = find_column(



        df,



        [



            "recommended_order",



            "order_quantity",



            "recommended_order_quantity",



            "order_qty"



        ]



    )



    # Check required columns



    required_columns = {



        "Product": product_col,



        "Current Stock": stock_col,



        "Expected Demand": demand_col,



        "Safety Stock": safety_col,



        "Required Stock": required_col,



        "Risk Status": risk_col,



        "Recommended Order": order_col



    }



    missing = [



        name



        for name, column in required_columns.items()



        if column is None



    ]



    if missing:



        raise ValueError(



            "Missing CSV columns: "



            + ", ".join(missing)



            + ". Available columns: "



            + ", ".join(df.columns)



        )



    # Create clean dataframe



    result = pd.DataFrame()



    result["product"] = df[product_col].astype(str)



    result["current_stock"] = pd.to_numeric(



        df[stock_col], errors="coerce"



    ).fillna(0)



    result["expected_demand"] = pd.to_numeric(



        df[demand_col], errors="coerce"



    ).fillna(0)



    result["safety_stock"] = pd.to_numeric(



        df[safety_col], errors="coerce"



    ).fillna(0)



    result["required_stock"] = pd.to_numeric(



        df[required_col], errors="coerce"



    ).fillna(0)



    result["recommended_order"] = pd.to_numeric(



        df[order_col], errors="coerce"



    ).fillna(0)



    # Read risk status



    result["risk"] = (



        df[risk_col]



        .fillna("UNKNOWN")



        .astype(str)



        .str.strip()



        .str.upper()



    )



    # Standardize risk names



    result["risk"] = result["risk"].replace({



        "HIGH RISK": "HIGH",



        "MEDIUM RISK": "MEDIUM",



        "LOW RISK": "LOW"



    })



    result["risk"] = result["risk"].where(



        result["risk"].isin(["HIGH", "MEDIUM", "LOW"]),



        "UNKNOWN"



    )



    return result



# ==================================================



# DASHBOARD HTML



# ==================================================



DASHBOARD_HTML = """



<!DOCTYPE html>



<html lang="en">



<head>



<meta charset="UTF-8">



<meta name="viewport"



content="width=device-width, initial-scale=1.0">



<title>SmartRetail AI Dashboard</title>



<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>



<style>



* {



    margin: 0;



    padding: 0;



    box-sizing: border-box;



}



html {



    scroll-behavior: auto;



    overflow-anchor: none;



}



body {



    font-family: Arial, sans-serif;



    background: #f4f6fb;



    color: #1e293b;



}



/* SIDEBAR */



.sidebar {



    width: 240px;



    height: 100vh;



    background: #172554;



    color: white;



    position: fixed;



    left: 0;



    top: 0;



    padding: 25px 18px;



}



.logo {



    font-size: 22px;



    font-weight: bold;



    margin-bottom: 45px;



}



.logo span {



    color: #38bdf8;



}



.sidebar h4 {



    font-size: 13px;



    color: #94a3b8;



    margin-bottom: 20px;



}



.nav-item {



    padding: 14px;



    margin-bottom: 10px;



    border-radius: 8px;



    color: #e2e8f0;



}



.sidebar a {



    display: block;



    text-decoration: none;



    color: #e2e8f0;



}



.nav-item.active {



    background: #2563eb;



    color: white;



}



/* MAIN */



.main {



    margin-left: 240px;



    padding: 30px;



    min-height: 100vh;



}



.header {



    display: flex;



    justify-content: space-between;



    align-items: center;



    margin-bottom: 30px;



    gap: 15px;



}



.header h1 {



    font-size: 28px;



}



.header p {



    color: #64748b;



    margin-top: 8px;



}



.refresh-btn {



    background: #2563eb;



    color: white;



    border: none;



    padding: 12px 20px;



    border-radius: 8px;



    cursor: pointer;



    font-size: 14px;



}



.refresh-btn:hover {



    background: #1d4ed8;



}



/* ERROR */



.error {



    display: none;



    color: #b91c1c;



    background: #fee2e2;



    padding: 15px;



    border-radius: 8px;



    margin-bottom: 20px;



}



/* SUMMARY CARDS */



.cards {



    display: grid;



    grid-template-columns: repeat(4, 1fr);



    gap: 20px;



    margin-bottom: 25px;



}



.card {



    background: white;



    padding: 23px;



    border-radius: 12px;



    box-shadow: 0 3px 12px rgba(0,0,0,0.05);



}



.card h3 {



    font-size: 14px;



    color: #64748b;



    margin-bottom: 15px;



}



.card h2 {



    font-size: 30px;



}



.high {



    color: #dc2626;



}



.medium {



    color: #d97706;



}



.low {



    color: #16a34a;



}



/* CHARTS */



.charts {



    display: grid;



    grid-template-columns: 1fr 1fr;



    gap: 20px;



    margin-bottom: 25px;



}



.chart-card {



    background: white;



    padding: 22px;



    border-radius: 12px;



    box-shadow: 0 3px 12px rgba(0,0,0,0.05);



    min-width: 0;



}



.chart-card h3 {



    margin-bottom: 20px;



}



.chart-container {



    position: relative;



    width: 100%;



    height: 320px;



    overflow: hidden;



}



/* TABLE */



.table-card {



    background: white;



    padding: 22px;



    border-radius: 12px;



    box-shadow: 0 3px 12px rgba(0,0,0,0.05);



    margin-bottom: 30px;



}



.table-heading {



    display: flex;



    justify-content: space-between;



    align-items: center;



    flex-wrap: wrap;



    gap: 15px;



    margin-bottom: 20px;



}



.filters {



    display: flex;



    gap: 10px;



}



input, select {



    padding: 10px;



    border: 1px solid #cbd5e1;



    border-radius: 7px;



    outline: none;



}



input:focus, select:focus {



    border-color: #2563eb;



}



.table-wrapper {



    width: 100%;



    overflow-x: auto;



}



table {



    width: 100%;



    border-collapse: collapse;



    min-width: 900px;



}



th, td {



    padding: 14px;



    text-align: left;



    border-bottom: 1px solid #e2e8f0;



    font-size: 14px;



}



th {



    background: #f8fafc;



    color: #475569;



}



.badge {



    padding: 6px 12px;



    border-radius: 20px;



    font-size: 12px;



    font-weight: bold;



}



.badge.HIGH {



    background: #fee2e2;



    color: #b91c1c;



}



.badge.MEDIUM {



    background: #fef3c7;



    color: #92400e;



}



.badge.LOW {



    background: #dcfce7;



    color: #166534;



}



.badge.UNKNOWN {



    background: #e2e8f0;



    color: #475569;



}



/* RESPONSIVE */



@media(max-width: 1100px) {



    .cards {



        grid-template-columns: repeat(2, 1fr);



    }



    .charts {



        grid-template-columns: 1fr;



    }



}



@media(max-width: 700px) {



    .sidebar {



        display: none;



    }



    .main {



        margin-left: 0;



        padding: 15px;



    }



    .cards {



        grid-template-columns: 1fr;



    }



    .header {



        flex-direction: column;



        align-items: flex-start;



    }



    .filters {



        flex-wrap: wrap;



    }



}



</style>



</head>



<body>



<!-- SIDEBAR -->



<div class="sidebar">



    <div class="logo">



        SmartRetail <span>AI</span>



    </div>



    <h4>MAIN MENU</h4>



    <a href="/" class="nav-item" data-page="/">Dashboard</a>



    <a href="/forecasting" class="nav-item" data-page="/forecasting">Demand Forecasting</a>



    <a href="/inventory" class="nav-item" data-page="/inventory">Manager Inventory Input</a>



    <a href="/stockout" class="nav-item" data-page="/stockout">Stockout Analysis</a>



    <a href="/restock" class="nav-item" data-page="/restock">Restock Recommendations</a>



</div>



<!-- MAIN CONTENT -->



<div class="main">



    <div class="header">



        <div>



            <h1>Inventory Dashboard</h1>



            <p>



                Intelligent Demand Forecasting



                and Stockout Prevention System



            </p>



        </div>



        <button class="refresh-btn" onclick="loadDashboard()">



            Refresh Dashboard



        </button>



    </div>



    <div id="errorMessage" class="error"></div>



    <!-- LIVE SUMMARY CARDS -->
    <div class="cards">
        <div class="card"><h3>Total Products</h3><h2 id="totalProducts">0</h2></div>
        <div class="card"><h3>Inventory Records</h3><h2 id="inventoryRecords">0</h2></div>
        <div class="card"><h3>Pending Inventory</h3><h2 id="pendingInventory">0</h2></div>
        <div class="card"><h3>HIGH Risk</h3><h2 id="highRisk">0</h2></div>
        <div class="card"><h3>MEDIUM Risk</h3><h2 id="mediumRisk">0</h2></div>
        <div class="card"><h3>LOW Risk</h3><h2 id="lowRisk">0</h2></div>
        <div class="card"><h3>Total Units to Order</h3><h2 id="totalOrder">0</h2></div>
    </div>



    <!-- CHARTS -->



    <div class="charts">



        <div class="chart-card">



            <h3>Inventory Risk Analysis</h3>

            <div class="chart-container">
                <canvas id="riskChart"></canvas>
            </div>



        </div>



        <div class="chart-card">



            <h3>Top 10 Products by Forecast Demand</h3>



            <div class="chart-container">



                <canvas id="orderChart"></canvas>



            </div>



        </div>



    </div>



    <!-- TABLE -->



    <div class="table-card">



        <div class="table-heading">



            <h3>Product Inventory Readiness</h3>



            <div class="filters">



                <input



                    type="text"



                    id="searchInput"



                    placeholder="Search product..."



                    oninput="filterTable()"



                >



                <select



                    id="riskFilter"



                    onchange="filterTable()"



                >



                    <option value="ALL">All Products</option>



                    <option value="HIGH">High Risk</option>



                    <option value="MEDIUM">Medium Risk</option>



                    <option value="LOW">Low Risk</option>



                    <option value="UNKNOWN">Unknown</option>



                </select>



            </div>



        </div>



        <div class="table-wrapper">



            <table>



                <thead>



                    <tr>



                        <th>Store</th>
                        <th>Product</th>
                        <th>Current Stock</th>



                        <th>Expected Demand</th>



                        <th>Safety Stock</th>



                        <th>Required Stock</th>



                        <th>Recommended Order</th>



                        <th>Inventory Status</th>



                    </tr>



                </thead>



                <tbody id="productTable"></tbody>



            </table>



        </div>



    </div>



</div>



<script>



// ==================================================



// GLOBAL VARIABLES



// ==================================================



let dashboardData = [];



let riskChart = null;



let orderChart = null;



// ==================================================



// NUMBER FORMAT



// ==================================================



function formatNumber(value) {



    return Number(value || 0).toFixed(2);



}



// ==================================================



// LOAD DASHBOARD



// ==================================================



async function loadDashboard() {
    const errorBox = document.getElementById("errorMessage");
    errorBox.style.display = "none";
    try {
        const response = await fetch("/api/dashboard");
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Dashboard loading failed.");

        dashboardData = data.products || [];
        document.getElementById("totalProducts").textContent = data.summary.total_products;
        document.getElementById("inventoryRecords").textContent = data.summary.inventory_records;
        document.getElementById("pendingInventory").textContent = data.summary.pending_inventory;
        document.getElementById("highRisk").textContent = data.summary.high_risk;
        document.getElementById("mediumRisk").textContent = data.summary.medium_risk;
        document.getElementById("lowRisk").textContent = data.summary.low_risk;
        document.getElementById("totalOrder").textContent = data.summary.total_order;

        createRiskChart(data.summary);
        createOrderChart(data.forecast_products || []);
        displayTable(dashboardData);
    } catch (error) {
        errorBox.textContent = error.message;
        errorBox.style.display = "block";
    }
}


// RISK DOUGHNUT CHART



// ==================================================



function createRiskChart(summary) {



    const ctx = document.getElementById("riskChart");



    if (riskChart !== null) {



        riskChart.destroy();



    }



    riskChart = new Chart(ctx, {



        type: "doughnut",



        data: {



            labels: [



                "High Risk",



                "Medium Risk",



                "Low Risk"



            ],



            datasets: [{



                data: [



                    summary.high_risk,



                    summary.medium_risk,



                    summary.low_risk



                ],



                backgroundColor: [



                    "#ef4444",



                    "#f59e0b",



                    "#22c55e"



                ],



                borderWidth: 2



            }]



        },



        options: {



            responsive: true,



            maintainAspectRatio: false,



            animation: false,



            plugins: {



                legend: {



                    position: "bottom"



                }



            }



        }



    });



}



// ==================================================



// TOP 10 PRODUCTS BAR CHART



// ==================================================



function createOrderChart(products) {



    const topProducts = [...products]



        .sort(



            (a, b) =>



                Number(b.expected_demand || 0) - Number(a.expected_demand || 0)



        )



        .slice(0, 10);



    const labels = topProducts.map(



        product => product.product



    );



    const values = topProducts.map(



        product => Number(product.expected_demand || 0)



    );



    const ctx = document.getElementById("orderChart");



    if (orderChart !== null) {



        orderChart.destroy();



    }



    orderChart = new Chart(ctx, {



        type: "bar",



        data: {



            labels: labels,



            datasets: [{



                label: "Forecast Demand",



                data: values,



                backgroundColor: "#3b82f6",



                borderRadius: 6



            }]



        },



        options: {



            responsive: true,



            maintainAspectRatio: false,



            animation: false,



            plugins: {



                legend: {



                    display: false



                }



            },



            scales: {



                y: {



                    beginAtZero: true



                }



            }



        }



    });



}



// ==================================================



// DISPLAY TABLE



// ==================================================



function displayTable(products) {
    const table = document.getElementById("productTable");
    table.innerHTML = "";
    if (!products || products.length === 0) {
        table.innerHTML = '<tr><td colspan="8">No saved inventory records yet. Add inventory from Manager Inventory Input.</td></tr>';
        return;
    }
    products.forEach(product => {
        const row = document.createElement("tr");
        const values = [
            "Store " + product.store_id,
            product.product,
            product.current_stock,
            formatNumber(product.expected_demand),
            formatNumber(product.safety_stock),
            formatNumber(product.required_stock),
            product.recommended_order
        ];
        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });
        const riskCell = document.createElement("td");
        const badge = document.createElement("span");
        badge.className = "badge " + product.risk;
        badge.textContent = product.risk;
        riskCell.appendChild(badge);
        row.appendChild(riskCell);
        table.appendChild(row);
    });
}


// SEARCH AND FILTER



// ==================================================



function filterTable() {



    const searchValue = document



        .getElementById("searchInput")



        .value



        .toLowerCase();



    const riskValue = document



        .getElementById("riskFilter")



        .value;



    const filtered = dashboardData.filter(product => {



        const matchesSearch =



            (String(product.product).toLowerCase().includes(searchValue) || String(product.store_id).includes(searchValue));



        const matchesRisk =



            riskValue === "ALL" ||



            product.risk === riskValue;



        return matchesSearch && matchesRisk;



    });



    displayTable(filtered);



}



// ==================================================



// LOAD DATA WHEN PAGE OPENS



// NO AUTOMATIC REFRESH



// ==================================================



document.addEventListener("DOMContentLoaded", function() {



    // Highlight the menu item that matches the page currently open.



    const currentPage = window.location.pathname;



    document.querySelectorAll(".nav-item[data-page]").forEach(function(item) {



        item.classList.toggle("active", item.dataset.page === currentPage);



    });



    // Give immediate visual feedback when a menu item is clicked.



    document.querySelectorAll(".nav-item[data-page]").forEach(function(item) {



        item.addEventListener("click", function() {



            document.querySelectorAll(".nav-item[data-page]").forEach(function(nav) {



                nav.classList.remove("active");



            });



            this.classList.add("active");



        });



    });



    loadDashboard();



});



</script>



</body>



</html>



"""



# ==================================================



FORECAST_HTML = """
<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SmartRetail AI - Demand Forecasting</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
*{box-sizing:border-box}body{margin:0;padding:30px;font-family:Arial,sans-serif;background:#f4f6fb;color:#1e293b}
.container{max-width:1100px;margin:auto}.top{display:flex;justify-content:space-between;align-items:center;gap:15px;margin-bottom:25px;flex-wrap:wrap}
a{color:#2563eb;text-decoration:none;font-weight:bold}.panel{background:white;padding:25px;border-radius:12px;box-shadow:0 3px 12px rgba(0,0,0,.05);margin-bottom:22px}
.controls{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;align-items:end}label{display:block;font-weight:bold;margin-bottom:8px}
select,button{width:100%;padding:12px;border:1px solid #cbd5e1;border-radius:7px;font-size:15px}button{background:#2563eb;color:white;border:0;cursor:pointer;font-weight:bold}button:disabled{opacity:.6;cursor:wait}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}.card{background:#eff6ff;padding:18px;border-radius:9px}.card small{color:#64748b;display:block;margin-bottom:8px}.card strong{font-size:25px}.chart-box{height:350px}
table{width:100%;border-collapse:collapse}th,td{padding:12px;border-bottom:1px solid #e2e8f0;text-align:left}th{background:#f8fafc}
.error{color:#991b1b;background:#fee2e2;padding:12px;border-radius:7px;display:none;margin-top:15px}.muted{color:#64748b}
@media(max-width:700px){body{padding:15px}.controls,.cards{grid-template-columns:1fr}.top{align-items:flex-start;flex-direction:column}}
</style></head><body><div class="container">
<div class="top"><div><h1>Demand Forecasting</h1><p class="muted">Forecast demand for products in your own stores using their recorded sales history.</p></div><a href="/">← Back to Dashboard</a></div>
<div class="panel"><h2>Choose Store and Product</h2><div class="controls">
<div><label for="store">Store</label><select id="store"><option value="">Loading stores...</option></select></div>
<div><label for="product">Product</label><select id="product"><option value="">Select a store first</option></select></div>
<div><label for="days">Forecast period</label><select id="days"><option value="1">Next 1 day</option><option value="7" selected>Next 7 days</option><option value="14">Next 14 days</option><option value="30">Next 30 days</option><option value="90">Next 3 months (90 days)</option><option value="180">Next 6 months (180 days)</option><option value="365">Next 1 year (365 days)</option></select></div>
</div><br><button id="predictButton" onclick="runForecast()">Predict Demand</button><div id="error" class="error"></div>
<p class="muted">This page uses sales recorded for the selected product in your account. At least 7 distinct sales dates are required.</p></div>
<div id="results" style="display:none"><div class="panel"><h2>Forecast Summary</h2><div class="cards">
<div class="card"><small>Total Predicted Demand</small><strong id="totalDemand">0</strong></div><div class="card"><small>Average Daily Demand</small><strong id="averageDemand">0</strong></div><div class="card"><small>Forecast Period</small><strong id="forecastDays">0</strong></div></div>
<p id="methodText" class="muted"></p></div>
<div class="panel"><h2>Predicted Demand Chart</h2><div class="chart-box"><canvas id="forecastChart"></canvas></div></div>
<div class="panel"><h2>Daily Forecast Details</h2><table><thead><tr><th>Date</th><th>Predicted Demand (units)</th></tr></thead><tbody id="forecastTable"></tbody></table></div></div>
</div>
<script>
let forecastChart=null, allProducts=[];
function showError(message){const box=document.getElementById('error');box.textContent=message;box.style.display='block';}
function clearError(){const box=document.getElementById('error');box.textContent='';box.style.display='none';}
async function getJson(url,options={}){const response=await fetch(url,options);const data=await response.json();if(!response.ok)throw new Error(data.error||'Request failed.');return data;}
async function loadStores(){const storeSelect=document.getElementById('store');try{const data=await getJson('/api/active/stores');storeSelect.innerHTML='';if(!data.stores||!data.stores.length){storeSelect.innerHTML='<option value="">No stores available</option>';document.getElementById('product').innerHTML='<option value="">No products available</option>';return;}
data.stores.forEach(store=>{const option=document.createElement('option');option.value=store.id;option.textContent=store.name;storeSelect.appendChild(option);});await loadProducts();}catch(error){showError(error.message);storeSelect.innerHTML='<option value="">Could not load stores</option>';}}
async function loadProducts(){const storeId=Number(document.getElementById('store').value),select=document.getElementById('product');select.innerHTML='<option value="">Loading products...</option>';document.getElementById('results').style.display='none';if(!storeId){select.innerHTML='<option value="">Select a store first</option>';return;}
try{const data=await getJson('/api/active/products/'+storeId);allProducts=data.products||[];const products=allProducts.filter(product=>Number(product.store_id)===storeId);select.innerHTML='';if(!products.length){select.innerHTML='<option value="">No products in this store</option>';return;}products.forEach(product=>{const option=document.createElement('option');option.value=product.id;option.textContent=product.name;select.appendChild(option);});}catch(error){select.innerHTML='<option value="">Unable to load products</option>';showError(error.message);}}
async function runForecast(){clearError();const storeId=Number(document.getElementById('store').value),productId=Number(document.getElementById('product').value),days=Number(document.getElementById('days').value);if(!storeId||!productId){showError('Please select a store and product.');return;}
const button=document.getElementById('predictButton');button.disabled=true;button.textContent='Predicting...';try{const data=await getJson('/api/active/forecast',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({store_id:storeId,product_id:productId,days})});
document.getElementById('results').style.display='block';document.getElementById('totalDemand').textContent=Number(data.total_predicted_demand).toFixed(2)+' units';document.getElementById('averageDemand').textContent=Number(data.average_daily_demand).toFixed(2)+' units/day';document.getElementById('forecastDays').textContent=data.forecast_days+' day(s)';document.getElementById('methodText').textContent='Product: '+data.product_name+' | Method: '+data.forecast_method+' | Sales history: '+data.history_days+' calendar days'+(data.forecast_confidence?' | '+data.forecast_confidence:'');
document.getElementById('forecastTable').innerHTML=data.forecasts.map(row=>'<tr><td>'+row.date+'</td><td>'+Number(row.predicted_demand).toFixed(2)+'</td></tr>').join('');if(forecastChart)forecastChart.destroy();forecastChart=new Chart(document.getElementById('forecastChart'),{type:'line',data:{labels:data.forecasts.map(row=>row.date),datasets:[{label:'Predicted demand (units)',data:data.forecasts.map(row=>row.predicted_demand),borderWidth:3,tension:.25,fill:false}]},options:{responsive:true,maintainAspectRatio:false,animation:false,scales:{y:{beginAtZero:true}}}});
}catch(error){document.getElementById('results').style.display='none';showError(error.message);}finally{button.disabled=false;button.textContent='Predict Demand';}}
document.getElementById('store').addEventListener('change',loadProducts);document.addEventListener('DOMContentLoaded',loadStores);
</script></body></html>
"""

# HOME ROUTE



# ==================================================



@app.route("/")



def home():



    return render_template_string(DASHBOARD_HTML)



# ==================================================



# DASHBOARD API



# ==================================================



@app.route("/api/active/stores")
def active_stores_api():
    if source_is_manager():
        with get_inventory_connection() as connection:
            rows = connection.execute("SELECT id, name FROM stores WHERE user_id=? ORDER BY name", (current_user_id(),)).fetchall()
        return jsonify({"stores": [dict(row) for row in rows]})
    return jsonify({"stores": [{"id": int(x), "name": f"Store {x}"} for x in get_stores()]})


@app.route("/api/active/products/<int:store_id>")
def active_products_api(store_id):
    if source_is_manager():
        with get_inventory_connection() as connection:
            rows = connection.execute("SELECT id, store_id, name, current_stock, lead_time FROM store_products WHERE user_id=? AND store_id=? ORDER BY name", (current_user_id(), store_id)).fetchall()
        return jsonify({"products": [dict(row) for row in rows]})
    with get_inventory_connection() as connection:
        stock_rows = connection.execute("SELECT item_id,current_stock,lead_time FROM inventory WHERE user_id=? AND store_id=?", (current_user_id(), store_id)).fetchall()
    stock_map = {int(row["item_id"]): dict(row) for row in stock_rows}
    return jsonify({"products": [{"id": int(x), "store_id": store_id, "name": f"Product {x}", "current_stock": stock_map.get(int(x), {}).get("current_stock", ""), "lead_time": stock_map.get(int(x), {}).get("lead_time", "")} for x in get_products(store_id)]})


def forecast_manager_horizon(connection, user_id, store_id, product_id, forecast_days):
    """
    Extended user/manager-data forecast (up to 365 days).
    Uses daily sales history, recent weighted averages, weekday seasonality,
    and a trend that gradually decays toward a stable baseline.
    """
    if forecast_days not in (1, 7, 14, 30, 90, 180, 365):
        raise ValueError("Choose 1, 7, 14, 30, 90, 180 or 365 days.")

    product = connection.execute(
        """SELECT name FROM store_products
           WHERE id=? AND store_id=? AND user_id=?""",
        (product_id, store_id, user_id)
    ).fetchone()
    if not product:
        raise ValueError("Product was not found in this store.")

    rows = connection.execute(
        """SELECT sale_date, SUM(quantity) AS quantity
           FROM sales
           WHERE user_id=? AND store_id=? AND product_id=?
           GROUP BY sale_date ORDER BY sale_date""",
        (user_id, store_id, product_id)
    ).fetchall()

    if len(rows) < 7:
        raise ValueError(
            f"This product has {len(rows)} distinct sales dates. "
            "At least 7 distinct sales dates are required."
        )

    import pandas as pd
    import numpy as np

    history = pd.DataFrame(
        [(str(row["sale_date"]), float(row["quantity"])) for row in rows],
        columns=["date", "sales"]
    )
    history["date"] = pd.to_datetime(history["date"], errors="coerce")
    history = history.dropna(subset=["date"]).groupby("date", as_index=True)["sales"].sum().sort_index()
    if len(history) < 7:
        raise ValueError("At least 7 valid distinct sales dates are required.")

    # Fill missing calendar days with zero sales so rolling averages are daily.
    daily = history.asfreq("D", fill_value=0.0)
    recent7 = daily.tail(7)
    recent14 = daily.tail(14)
    mean7 = float(recent7.mean())
    mean14 = float(recent14.mean())
    baseline = max(0.0, 0.70 * mean7 + 0.30 * mean14)

    # Compare the latest week with the preceding week; cap and damp the trend.
    prior7 = daily.iloc[-14:-7]
    if len(prior7) == 7 and float(prior7.mean()) > 0:
        raw_ratio = mean7 / float(prior7.mean())
    else:
        raw_ratio = 1.0
    trend_ratio = min(1.20, max(0.80, raw_ratio))

    # Estimate weekday seasonality from available history; shrink toward 1
    # so a short history cannot create extreme weekday multipliers.
    weekday_means = daily.groupby(daily.index.dayofweek).mean()
    overall_mean = max(float(daily.mean()), 0.01)
    last_date = daily.index.max()
    forecasts = []
    for step in range(1, forecast_days + 1):
        future_date = last_date + pd.Timedelta(days=step)
        weekday_mean = float(weekday_means.get(future_date.dayofweek, overall_mean))
        raw_seasonality = weekday_mean / overall_mean
        seasonality = min(1.35, max(0.65, 0.5 * raw_seasonality + 0.5))
        damped_trend = 1.0 + (trend_ratio - 1.0) * math.exp(-step / 30.0)
        predicted = max(0.0, baseline * seasonality * damped_trend)
        forecasts.append({
            "date": future_date.strftime("%Y-%m-%d"),
            "predicted_demand": round(predicted, 2)
        })

    total = sum(item["predicted_demand"] for item in forecasts)
    return {
        "product_name": product["name"],
        "forecasts": forecasts,
        "forecast_days": forecast_days,
        "total_predicted_demand": round(total, 2),
        "average_daily_demand": round(total / forecast_days, 2),
        "forecast_method": "Weighted moving average + weekday seasonality + damped trend",
        "history_days": int((daily.index.max() - daily.index.min()).days + 1),
        "forecast_confidence": (
            "Short-term estimate" if forecast_days <= 30 else
            "Long-range estimate — uncertainty increases with forecast horizon"
        )
    }


@app.route("/api/active/forecast", methods=["POST"])
def active_forecast_api():
    data = request.get_json(silent=True) or {}
    try:
        store_id, product_id = int(data["store_id"]), int(data["product_id"])
        days = int(data.get("days", 7))
        if days not in (1, 7, 14, 30, 90, 180, 365):
            return jsonify({"error": "Choose 1, 7, 14, 30, 90, 180 or 365 days."}), 400
        if source_is_manager():
            with get_inventory_connection() as connection:
                result = forecast_manager_horizon(
                    connection, current_user_id(), store_id, product_id, days
                )
            return jsonify(result)
        # Kaggle model predicts recursively one day at a time, updating lag
        # and rolling features after each prediction. Long horizons are
        # supported, but recursive uncertainty grows as predictions feed
        # into later predictions.
        result = predict_demand(store_id, product_id, days)
        result["forecast_confidence"] = (
            "Long-range estimate — recursive uncertainty increases over time"
            if days > 30 else "Short/medium-term model forecast"
        )
        return jsonify(result)
    except (KeyError, TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        return jsonify({"error": str(error)}), 500


@app.route("/api/active/stock-analysis", methods=["POST"])
def active_stock_analysis_api():
    data = request.get_json(silent=True) or {}
    try:
        store_id, product_id = int(data["store_id"]), int(data["product_id"])
        if source_is_manager():
            with get_inventory_connection() as connection:
                result = analyze_store_stock(connection, current_user_id(), store_id, product_id)
            result.setdefault("risk_status", result.get("risk", "UNKNOWN"))
            with get_inventory_connection() as connection:
                product_row = connection.execute("SELECT name, current_stock, lead_time FROM store_products WHERE id=? AND store_id=? AND user_id=?", (product_id, store_id, current_user_id())).fetchone()
            if product_row:
                result.setdefault("product_name", product_row["name"])
                result.setdefault("current_stock", product_row["current_stock"])
                result.setdefault("lead_time", product_row["lead_time"])
            result.setdefault("average_daily_demand", round(float(result.get("expected_demand", 0) or 0) / max(1, int(result.get("lead_time", 1) or 1)), 2))
            result.setdefault("forecasts", result.get("daily_forecasts", []))
            return jsonify(result)
        with get_inventory_connection() as connection:
            saved = connection.execute("SELECT store_id,item_id,current_stock,lead_time,updated_at FROM inventory WHERE user_id=? AND store_id=? AND item_id=?", (current_user_id(),store_id,product_id)).fetchone()
        if saved is None:
            return jsonify({"error": "Save this Kaggle store/product in Manager Inventory before stockout analysis."}), 404
        result = calculate_inventory_record(dict(saved))
        result["product_name"] = result.get("product", f"Product {product_id}")
        return jsonify(result)
    except (KeyError, TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        return jsonify({"error": str(error)}), 500


@app.route("/api/dashboard")
def dashboard_api():
    try:
        if source_is_manager():
            products, errors = build_user_restock_data()
            with get_inventory_connection() as connection:
                total_products = connection.execute("SELECT COUNT(*) FROM store_products WHERE user_id=?", (current_user_id(),)).fetchone()[0]
                sales_dates = connection.execute("SELECT COUNT(DISTINCT sale_date) FROM sales WHERE user_id=?", (current_user_id(),)).fetchone()[0]
            summary = {
                "total_products": int(total_products),
                "inventory_records": int(total_products),
                "pending_inventory": 0,
                "high_risk": sum(1 for x in products if x["risk"] == "HIGH"),
                "medium_risk": sum(1 for x in products if x["risk"] == "MEDIUM"),
                "low_risk": sum(1 for x in products if x["risk"] == "LOW"),
                "total_order": int(sum(x["recommended_order"] for x in products)),
                "sales_dates": int(sales_dates)
            }
            forecast_products = [{"product": x["product"], "expected_demand": x["expected_demand"]} for x in products]
            return jsonify({"summary": summary, "products": products, "forecast_products": forecast_products, "errors": errors, "source": "manager"})

        report_df = prepare_dashboard_data()
        live_products, errors = build_live_restock_data()
        records = get_inventory_records()
        total_products = int(len(report_df))
        covered_items = len({int(item["item_id"]) for item in records})
        summary = {
            "total_products": total_products, "inventory_records": len(records),
            "pending_inventory": max(0, total_products - covered_items),
            "high_risk": sum(1 for item in live_products if item["risk"] == "HIGH"),
            "medium_risk": sum(1 for item in live_products if item["risk"] == "MEDIUM"),
            "low_risk": sum(1 for item in live_products if item["risk"] == "LOW"),
            "total_order": int(sum(item["recommended_order"] for item in live_products))
        }
        return jsonify({"summary": summary, "products": live_products, "forecast_products": report_df.to_dict(orient="records"), "errors": errors, "source": "kaggle"})
    except Exception as error:
        return jsonify({"error": str(error)}), 500


# ==================================================



# ==================================================



# DEMAND FORECASTING ROUTES



# ==================================================



@app.route("/forecasting")
def forecasting_page():
    # Store and product options are loaded from this user's SQLite records by the page JavaScript.
    return render_template_string(FORECAST_HTML)



@app.route("/api/products/<int:store_id>")



def products_api(store_id):



    try:



        return jsonify({"products": get_products(store_id)})



    except Exception as error:



        return jsonify({"error": str(error)}), 500



@app.route("/api/forecast", methods=["POST"])



def forecast_api():



    try:



        data = request.get_json(silent=True) or {}



        store_id = int(data["store_id"])



        item_id = int(data["item_id"])



        days = int(data["days"])



        if days not in [1, 7, 14, 30, 90, 180, 365]:
            return jsonify({"error": "Choose 1, 7, 14, 30, 90, 180 or 365 days."}), 400



        return jsonify(predict_demand(store_id, item_id, days))



    except KeyError as error:



        return jsonify({"error": f"Missing required field: {error}"}), 400



    except Exception as error:



        return jsonify({"error": str(error)}), 400



# ==================================================



# STOCKOUT ANALYSIS PAGE



# ==================================================



STOCKOUT_HTML = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SmartRetail AI - Stockout Analysis</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:#f4f6fb;color:#1e293b}.container{max-width:1120px;margin:35px auto;padding:25px}.top{display:flex;justify-content:space-between;align-items:center;gap:15px;flex-wrap:wrap}a{color:#2563eb;text-decoration:none;font-weight:bold}.panel,.result{background:#fff;padding:25px;border-radius:12px;margin-top:22px;box-shadow:0 3px 12px rgba(0,0,0,.05)}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}label{display:block;font-weight:bold;margin-bottom:8px}select,input{width:100%;padding:12px;border:1px solid #cbd5e1;border-radius:7px;font-size:15px;background:white}input[readonly]{background:#f8fafc}button{margin-top:20px;padding:13px 22px;border:0;border-radius:7px;background:#2563eb;color:white;font-size:15px;cursor:pointer}button:disabled{opacity:.6;cursor:wait}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}.card{background:#f8fafc;padding:18px;border-radius:9px}.card p{color:#64748b;margin:0 0 8px}.card h2{margin:0;font-size:25px}.risk{display:inline-block;padding:8px 16px;border-radius:20px;font-weight:bold}.HIGH{background:#fee2e2;color:#b91c1c}.MEDIUM{background:#fef3c7;color:#92400e}.LOW{background:#dcfce7;color:#166534}#error{color:#b91c1c;margin-top:15px}.note{color:#64748b;font-size:13px;line-height:1.5;margin-top:18px}table{width:100%;border-collapse:collapse;margin-top:10px}th,td{text-align:left;padding:10px;border-bottom:1px solid #e2e8f0}@media(max-width:700px){.form-grid,.cards{grid-template-columns:1fr}.container{padding:15px}}

/* Stockout page: polished enterprise analytics treatment */
body:has(#forecastRows){
  background:
    radial-gradient(900px 520px at 85% -10%,rgba(37,99,235,.18),transparent 60%),
    radial-gradient(700px 420px at 5% 20%,rgba(20,184,166,.10),transparent 55%),
    #071426 !important;
  color:#e8f0fb !important;
}
body:has(#forecastRows) .container{
  width:min(100% - 48px,1500px) !important;
  max-width:1500px !important;
  margin:26px auto 56px !important;
  padding:0 0 32px !important;
}
body:has(#forecastRows) .top{
  padding:24px 28px !important;
  margin:0 0 22px !important;
  border:1px solid rgba(148,163,184,.16);
  border-radius:18px;
  background:linear-gradient(120deg,rgba(17,36,61,.96),rgba(12,27,47,.92));
  box-shadow:0 16px 38px rgba(0,0,0,.18);
}
body:has(#forecastRows) .top h1{
  margin:0 0 7px !important;color:#f4f8ff !important;
  font-size:clamp(25px,2.3vw,34px) !important;font-weight:750;
  letter-spacing:-1px !important;
}
body:has(#forecastRows) .top p{margin:0;color:#9fb2ca !important;font-size:14px}
body:has(#forecastRows) a{color:#75b8ff}
body:has(#forecastRows) .panel,
body:has(#forecastRows) .result{
  background:linear-gradient(145deg,rgba(17,35,58,.98),rgba(11,26,45,.98)) !important;
  color:#eaf2ff !important;
  border:1px solid rgba(135,164,199,.20) !important;
  border-radius:18px !important;
  padding:26px !important;
  margin-top:18px !important;
  box-shadow:0 18px 44px rgba(0,0,0,.22) !important;
}
body:has(#forecastRows) .panel h3,
body:has(#forecastRows) .result h2,
body:has(#forecastRows) .result h3{
  color:#f2f7ff !important;font-weight:700;letter-spacing:-.35px;
}
body:has(#forecastRows) label{color:#b6c7dc !important;font-size:12px !important;font-weight:700 !important;letter-spacing:.55px !important;text-transform:uppercase}
body:has(#forecastRows) select,
body:has(#forecastRows) input{
  min-height:48px !important;padding:12px 14px !important;
  background:#0a192c !important;color:#edf5ff !important;
  border:1px solid #2a405d !important;border-radius:10px !important;
  outline:none;transition:border-color .2s,box-shadow .2s;
}
body:has(#forecastRows) select:focus,
body:has(#forecastRows) input:focus{
  border-color:#4d9bff !important;box-shadow:0 0 0 3px rgba(59,130,246,.16);
}
body:has(#forecastRows) input[readonly]{color:#a9bdd5 !important;background:#0d2036 !important}
body:has(#forecastRows) #analyzeButton{
  min-height:48px !important;padding:0 22px !important;margin-top:22px !important;
  border-radius:10px !important;color:white !important;
  background:linear-gradient(105deg,#2563eb,#0d9488) !important;
  box-shadow:0 9px 24px rgba(37,99,235,.25);
  transition:transform .2s,filter .2s;
}
body:has(#forecastRows) #analyzeButton:hover{transform:translateY(-2px);filter:brightness(1.12)}
body:has(#forecastRows) .result{margin-top:22px !important}
body:has(#forecastRows) .result>h2{font-size:23px !important;margin:0 0 14px}
body:has(#forecastRows) #riskLine{color:#aebfd4 !important;margin:0 0 20px;font-size:14px}
body:has(#forecastRows) .risk{padding:7px 13px;border:1px solid transparent}
body:has(#forecastRows) .LOW{background:rgba(16,185,129,.14)!important;color:#5ee3b2!important;border-color:rgba(52,211,153,.28)}
body:has(#forecastRows) .MEDIUM{background:rgba(245,158,11,.14)!important;color:#ffd078!important;border-color:rgba(245,158,11,.28)}
body:has(#forecastRows) .HIGH{background:rgba(239,68,68,.14)!important;color:#ff9292!important;border-color:rgba(248,113,113,.28)}
body:has(#forecastRows) .result .cards{
  display:grid !important;grid-template-columns:repeat(auto-fit,minmax(175px,1fr)) !important;
  gap:14px !important;margin:0 0 26px !important;
}
body:has(#forecastRows) .result .card{
  position:relative;overflow:hidden;min-height:126px;
  padding:19px !important;border-radius:14px !important;
  background:linear-gradient(145deg,#142c49,#10223a) !important;
  border:1px solid rgba(112,153,201,.22) !important;
  box-shadow:0 8px 20px rgba(0,0,0,.12);
  transition:transform .2s,border-color .2s;
}
body:has(#forecastRows) .result .card:before{
  content:"";position:absolute;left:0;top:0;width:100%;height:3px;
  background:linear-gradient(90deg,#3b82f6,#2dd4bf);
}
body:has(#forecastRows) .result .card:hover{transform:translateY(-3px);border-color:#4b91df88!important}
body:has(#forecastRows) .result .card p{color:#9eb3cc !important;font-size:12px;line-height:1.45;margin:0 0 12px !important}
body:has(#forecastRows) .result .card h2{color:#f3f8ff !important;font-size:29px !important;font-weight:750;letter-spacing:-.8px}
body:has(#forecastRows) #forecastRows{overflow-x:auto;border:1px solid rgba(135,164,199,.18);border-radius:12px}
body:has(#forecastRows) #forecastRows table{width:100%;margin:0;border-collapse:collapse;background:#0d1e33}
body:has(#forecastRows) #forecastRows th{padding:14px 16px!important;background:#193553!important;color:#cfe2fa!important;font-size:10px!important;letter-spacing:1px;text-transform:uppercase}
body:has(#forecastRows) #forecastRows td{padding:13px 16px!important;color:#d7e5f6!important;border-bottom:1px solid rgba(135,164,199,.14)!important}
body:has(#forecastRows) #forecastRows tr:last-child td{border-bottom:0!important}
body:has(#forecastRows) #forecastRows tbody tr:hover td{background:#142d49!important}
body:has(#forecastRows) .note{padding:14px 16px;margin-top:18px!important;border-left:3px solid #2dd4bf;border-radius:0 8px 8px 0;background:rgba(45,212,191,.06);color:#9eb3cc!important;line-height:1.65}
body:has(#forecastRows) #error{padding:0;color:#ff9b9b}
body.sr-light:has(#forecastRows){background:#f1f5fb!important;color:#17243a!important}
body.sr-light:has(#forecastRows) .top,
body.sr-light:has(#forecastRows) .panel,
body.sr-light:has(#forecastRows) .result{background:#fff!important;color:#17243a!important;border-color:#dce5f0!important;box-shadow:0 12px 30px rgba(23,42,69,.07)!important}
body.sr-light:has(#forecastRows) .top h1,
body.sr-light:has(#forecastRows) .panel h3,
body.sr-light:has(#forecastRows) .result h2,
body.sr-light:has(#forecastRows) .result h3{color:#17243a!important}
body.sr-light:has(#forecastRows) .top p,
body.sr-light:has(#forecastRows) #riskLine,
body.sr-light:has(#forecastRows) .note{color:#64748b!important}
body.sr-light:has(#forecastRows) select,
body.sr-light:has(#forecastRows) input{background:#fff!important;color:#17243a!important;border-color:#cbd5e1!important}
body.sr-light:has(#forecastRows) .result .card{background:linear-gradient(145deg,#f7faff,#edf4fc)!important;border-color:#dce5f0!important}
body.sr-light:has(#forecastRows) .result .card p{color:#64748b!important}
body.sr-light:has(#forecastRows) .result .card h2{color:#17243a!important}
body.sr-light:has(#forecastRows) #forecastRows table{background:#fff!important}
body.sr-light:has(#forecastRows) #forecastRows th{background:#eaf1fa!important;color:#334155!important}
body.sr-light:has(#forecastRows) #forecastRows td{color:#334155!important;border-color:#e2e8f0!important}
@media(max-width:760px){
 body:has(#forecastRows) .container{width:calc(100% - 28px)!important;margin:14px auto 32px!important}
 body:has(#forecastRows) .top,body:has(#forecastRows) .panel,body:has(#forecastRows) .result{padding:18px!important}
 body:has(#forecastRows) .result .cards{grid-template-columns:repeat(2,minmax(0,1fr))!important}
}
@media(max-width:430px){body:has(#forecastRows) .result .cards{grid-template-columns:1fr!important}}
</style></head>
<body><main class="container">
<div class="top"><div><h1>Stockout Analysis</h1><p>Analyze stockout risk using the currently selected data source.</p></div><a href="/">← Back to Dashboard</a></div>
<section class="panel"><h3>Choose Store Product</h3>
<div class="form-grid">
<div><label for="store">Store</label><select id="store"><option value="">Loading stores...</option></select></div>
<div><label for="product">Product</label><select id="product" disabled><option value="">Select a store first</option></select></div>
<div><label for="stock">Current Stock (units)</label><input id="stock" type="number" readonly placeholder="Loaded from saved product"></div>
<div><label for="lead">Supplier Lead Time (days)</label><input id="lead" type="number" readonly placeholder="Loaded from saved product"></div>
</div>
<button id="analyzeButton" onclick="analyzeStockout()">Analyze Stockout Risk</button><div id="error" role="alert"></div>
</section>
<section id="result" class="result" hidden><h2>Stockout Analysis Result</h2><p id="riskLine"></p>
<div class="cards">
<div class="card"><p>Forecast Demand During Lead Time</p><h2 id="demand">-</h2></div>
<div class="card"><p>Safety Stock</p><h2 id="safety">-</h2></div>
<div class="card"><p>Required Stock</p><h2 id="required">-</h2></div>
<div class="card"><p>Current Stock</p><h2 id="current">-</h2></div>
<div class="card"><p>Recommended Order</p><h2 id="order">-</h2></div>
<div class="card"><p>Average Daily Demand (30-day forecast)</p><h2 id="average">-</h2></div>
</div><h3>Daily Forecast (next 30 days)</h3><div id="forecastRows"></div>
<p class="note">Forecasts are calculated from this product's recorded daily sales using a weighted recent-sales average and a capped trend. At least 7 distinct sales dates are required. Safety stock is estimated as 50% of average daily forecast demand; risk is a rule-based estimate, not a calibrated probability.</p>
</section></main>
<script>
let stores=[],products=[];
const $=id=>document.getElementById(id);
function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function getJSON(url){const r=await fetch(url);const d=await r.json();if(!r.ok)throw Error(d.error||'Could not load data.');return d}
async function loadStores(){try{const d=await getJSON('/api/active/stores');stores=d.stores||[];$('store').innerHTML='<option value="">Select store</option>'+stores.map(s=>`<option value="${s.id}">${esc(s.name)}</option>`).join('');if(!stores.length)$('error').textContent='No stores found. Create a store first.';}catch(e){$('error').textContent=e.message}}
async function loadProducts(){const sid=Number($('store').value);$('product').disabled=true;$('product').innerHTML='<option value="">Loading products...</option>';$('stock').value='';$('lead').value='';$('result').hidden=true;if(!sid){$('product').innerHTML='<option value="">Select a store first</option>';return}try{const d=await getJSON('/api/active/products/'+sid);products=(d.products||[]).filter(p=>Number(p.store_id)===sid);$('product').innerHTML='<option value="">Select product</option>'+products.map(p=>`<option value="${p.id}">${esc(p.name)}</option>`).join('');$('product').disabled=!products.length;if(!products.length)$('error').textContent='No products in this store yet. Add one from Products & Sales.';else $('error').textContent='';}catch(e){$('product').innerHTML='<option value="">Could not load products</option>';$('error').textContent=e.message}}
function selectProduct(){const p=products.find(x=>Number(x.id)===Number($('product').value));$('stock').value=p?p.current_stock:'';$('lead').value=p?p.lead_time:'';$('result').hidden=true;$('error').textContent=''}
async function analyzeStockout(){const sid=Number($('store').value),pid=Number($('product').value);$('error').textContent='';if(!sid||!pid){$('error').textContent='Please select both a store and a product.';return}const b=$('analyzeButton');b.disabled=true;b.textContent='Analyzing...';try{const r=await fetch('/api/active/stock-analysis',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({store_id:sid,product_id:pid})});const d=await r.json();if(!r.ok)throw Error(d.error||'Stock analysis failed.');$('result').hidden=false;$('riskLine').innerHTML=`Risk Level: <span class="risk ${esc(d.risk_status)}">${esc(d.risk_status)}</span> — ${esc(d.product_name)}`;$('demand').textContent=Number(d.expected_demand).toFixed(2);$('safety').textContent=Number(d.safety_stock).toFixed(2);$('required').textContent=Number(d.required_stock).toFixed(2);$('current').textContent=d.current_stock;$('order').textContent=d.recommended_order;$('average').textContent=Number(d.average_daily_demand).toFixed(2);$('forecastRows').innerHTML='<table><thead><tr><th>Date</th><th>Predicted Demand (units)</th></tr></thead><tbody>'+(d.forecasts||[]).map(x=>`<tr><td>${esc(x.date)}</td><td>${Number(x.predicted_demand).toFixed(2)}</td></tr>`).join('')+'</tbody></table>';}catch(e){$('result').hidden=true;$('error').textContent=e.message;}finally{b.disabled=false;b.textContent='Analyze Stockout Risk'}}
$('store').addEventListener('change',loadProducts);$('product').addEventListener('change',selectProduct);loadStores();
</script></body></html>'''

@app.route("/stockout")



def stockout_page():



    try:



        return render_template_string(STOCKOUT_HTML, stores=get_stores())



    except Exception as error:



        return f"Could not load stockout page: {error}", 500



@app.route("/api/stockout", methods=["POST"])

def stockout_api():

    try:

        data = request.get_json(silent=True) or {}

        store_id = int(data["store_id"])

        item_id = int(data["item_id"])



        # Prefer the manager's saved SQLite inventory record.*

        connection = get_inventory_connection()

        try:

            saved = connection.execute("""

                SELECT store_id, item_id, current_stock, lead_time, updated_at

                FROM inventory WHERE user_id = ? AND store_id = ? AND item_id = ?

            """, (current_user_id(), store_id, item_id)).fetchone()

        finally:

            connection.close()



        if saved is not None:

            result = calculate_inventory_record(dict(saved))

            return jsonify(result)



        # Manual analysis remains available for products not yet saved.*

        if "current_stock" not in data or "lead_time" not in data:

            return jsonify({

                "error": "No saved inventory found. Save this store and product in Manager Inventory Input first, or provide current_stock and lead_time for manual analysis."

            }), 404



        current_stock = int(data["current_stock"])

        lead_time = int(data["lead_time"])

        if current_stock < 0:

            return jsonify({"error": "Current stock cannot be negative."}), 400

        if not 1 <= lead_time <= 30:

            return jsonify({"error": "Lead time must be between 1 and 30 days."}), 400



        result = calculate_inventory_record({

            "store_id": store_id,

            "item_id": item_id,

            "current_stock": current_stock,

            "lead_time": lead_time

        })

        return jsonify(result)



    except KeyError as error:

        return jsonify({"error": f"Missing required field: {error}"}), 400

    except (TypeError, ValueError) as error:

        return jsonify({"error": f"Invalid input: {error}"}), 400

    except Exception as error:

        return jsonify({"error": str(error)}), 500



# ==================================================



# RESTOCK RECOMMENDATIONS PAGE



# ==================================================



RESTOCK_HTML = """



<!DOCTYPE html>



<html lang="en">



<head>



<meta charset="UTF-8">



<meta name="viewport" content="width=device-width, initial-scale=1.0">



<title>SmartRetail AI - Restock Recommendations</title>



<style>



* { box-sizing: border-box; }



body { margin:0; font-family:Arial,sans-serif; background:#f4f6fb; color:#1e293b; }



.container { max-width:1200px; margin:30px auto; padding:22px; }



.header { display:flex; justify-content:space-between; align-items:center; gap:15px; flex-wrap:wrap; }



a { color:#2563eb; text-decoration:none; font-weight:bold; }



.panel { background:white; padding:22px; border-radius:12px; margin-top:22px; box-shadow:0 3px 12px rgba(0,0,0,.05); }



.summary { display:grid; grid-template-columns:repeat(5,1fr); gap:15px; }



.card { background:#f8fafc; padding:18px; border-radius:9px; }



.card p { color:#64748b; margin:0 0 9px; }



.card h2 { margin:0; font-size:26px; }



button { padding:11px 17px; border:0; border-radius:7px; background:#2563eb; color:white; cursor:pointer; font-size:14px; }



button:hover { background:#1d4ed8; }



.controls { display:flex; gap:12px; flex-wrap:wrap; align-items:center; }



input,select { padding:10px; border:1px solid #cbd5e1; border-radius:7px; font-size:14px; }



table { width:100%; border-collapse:collapse; margin-top:15px; min-width:760px; }



th,td { padding:12px; text-align:left; border-bottom:1px solid #e2e8f0; }



th { background:#f8fafc; }



.table-wrap { overflow-x:auto; }



.badge { padding:5px 10px; border-radius:15px; font-weight:bold; font-size:12px; }



.HIGH { background:#fee2e2; color:#b91c1c; }



.MEDIUM { background:#fef3c7; color:#92400e; }



.LOW { background:#dcfce7; color:#166534; }



.note { color:#64748b; font-size:13px; line-height:1.5; }



#error { color:#b91c1c; }



@media(max-width:800px) { .summary { grid-template-columns:repeat(2,1fr); } }



@media(max-width:480px) { .summary { grid-template-columns:1fr; } }



</style>



</head>



<body>



<div class="container">



  <div class="header">



    <div><h1>Restock Recommendations</h1><p>Review products that may need replenishment.</p></div>



    <div class="controls">



      <a href="/">← Dashboard</a>



      <button onclick="downloadReport()">Download CSV Report</button>



    </div>



  </div>



  <div class="summary">



    <div class="card"><p>Total Products</p><h2 id="total">-</h2></div>



    <div class="card"><p>High Risk</p><h2 id="high" style="color:#dc2626">-</h2></div>



    <div class="card"><p>Medium Risk</p><h2 id="medium" style="color:#d97706">-</h2></div>



    <div class="card"><p>Low Risk</p><h2 id="low" style="color:#16a34a">-</h2></div>



    <div class="card"><p>Total Units to Order</p><h2 id="units">-</h2></div>



  </div>



  <div class="panel">



    <div class="controls">



      <input id="search" type="text" placeholder="Search product..." oninput="renderTable()">



      <select id="riskFilter" onchange="renderTable()">



        <option value="ALL">All risk levels</option>



        <option value="HIGH">High risk</option>



        <option value="MEDIUM">Medium risk</option>



        <option value="LOW">Low risk</option>



      </select>



      <button onclick="loadRestock()">Refresh</button>



    </div>



    <p id="error"></p>



    <div class="table-wrap">



      <table>



        <thead><tr>



          <th>Product</th><th>Current Stock</th><th>Forecast Demand</th>



          <th>Safety Stock</th><th>Required Stock</th><th>Risk</th><th>Order Quantity</th>



        </tr></thead>



        <tbody id="rows"><tr><td colspan="7">Loading recommendations...</td></tr></tbody>



      </table>



    </div>



    <p class="note">Recommendations are calculated using inventory records saved by the manager and demand forecasts from the trained ML model. Forecast accuracy depends on the historical dataset and model. The current demo dataset ends on December 31, 2017, so update it with recent sales data before making real purchasing decisions.</p>



  </div>



</div>



<script>



let products = [];



async function loadRestock() {



  document.getElementById('error').textContent = '';



  document.getElementById('rows').innerHTML = '<tr><td colspan="7">Loading...</td></tr>';



  try {



    const response = await fetch('/api/restock');



    const data = await response.json();



    if (!response.ok) throw new Error(data.error || 'Could not load recommendations.');



    products = data.products;



    document.getElementById('total').textContent = data.summary.total_products;



    document.getElementById('high').textContent = data.summary.high_risk;



    document.getElementById('medium').textContent = data.summary.medium_risk;



    document.getElementById('low').textContent = data.summary.low_risk;



    document.getElementById('units').textContent = data.summary.total_order;



    renderTable();



  } catch (error) {



    document.getElementById('error').textContent = error.message;



    document.getElementById('rows').innerHTML = '<tr><td colspan="7">Unable to load report.</td></tr>';



  }



}



function renderTable() {



  const query = document.getElementById('search').value.toLowerCase();



  const risk = document.getElementById('riskFilter').value;



  const filtered = products.filter(p =>



    String(p.product).toLowerCase().includes(query) &&



    (risk === 'ALL' || p.risk === risk)



  );



  const rows = filtered.map(p => `



    <tr>



      <td>${p.product}</td>



      <td>${Number(p.current_stock).toFixed(0)}</td>



      <td>${Number(p.expected_demand).toFixed(2)}</td>



      <td>${Number(p.safety_stock).toFixed(2)}</td>



      <td>${Number(p.required_stock).toFixed(2)}</td>



      <td><span class="badge ${p.risk}">${p.risk}</span></td>



      <td><strong>${Number(p.recommended_order).toFixed(0)}</strong></td>



    </tr>`).join('');



  document.getElementById('rows').innerHTML = rows ||



    '<tr><td colspan="7">No products match your search.</td></tr>';



}



function downloadReport() {



  window.location.href = '/api/restock/download';



}



loadRestock();



</script>



</body>



</html>



"""



@app.route("/restock")



def restock_page():



    return render_template_string(RESTOCK_HTML)




def build_user_restock_data():
    """Build restock rows from the signed-in user's stores, products and sales."""
    user_id = current_user_id()
    products = []
    errors = []
    with get_inventory_connection() as connection:
        rows = connection.execute("""
            SELECT p.id AS product_id, p.name AS product_name, p.current_stock,
                   p.lead_time, s.id AS store_id, s.name AS store_name
            FROM store_products p
            JOIN stores s ON s.id = p.store_id
            WHERE p.user_id = ? AND s.user_id = ?
            ORDER BY s.name, p.name
        """, (user_id, user_id)).fetchall()

        for row in rows:
            item = dict(row)
            try:
                # This service validates that at least 7 distinct sale dates exist.
                analysis = analyze_store_stock(
                    connection, user_id, item["store_id"], item["product_id"]
                )
                if not isinstance(analysis, dict):
                    raise ValueError("Stock analysis returned an unexpected result.")
                expected = analysis.get("expected_demand", analysis.get("predicted_demand", 0))
                safety = analysis.get("safety_stock", 0)
                required = analysis.get("required_stock", analysis.get("target_stock", 0))
                order = analysis.get("recommended_order", analysis.get("suggested_order"))
                if order is None:
                    order = max(0, math.ceil(float(required or 0) - float(item["current_stock"])))
                risk = str(analysis.get("risk", analysis.get("stockout_risk", "LOW"))).upper()
                if risk not in ("HIGH", "MEDIUM", "LOW"):
                    risk = "HIGH" if float(item["current_stock"]) < float(expected or 0) else "LOW"
                products.append({
                    "store": item["store_name"],
                    "store_id": item["store_id"],
                    "product": item["product_name"],
                    "product_id": item["product_id"],
                    "current_stock": int(item["current_stock"]),
                    "lead_time": int(item["lead_time"]),
                    "expected_demand": round(float(expected or 0), 2),
                    "safety_stock": round(float(safety or 0), 2),
                    "required_stock": round(float(required or 0), 2),
                    "risk": risk,
                    "recommended_order": max(0, int(math.ceil(float(order or 0)))),
                    "data_source": "User/Manager Data"
                })
            except Exception as exc:
                errors.append(f'{item["store_name"]} / {item["product_name"]}: {exc}')
    return products, errors


@app.route("/api/restock")

def restock_api():

    try:

        source = active_data_source()
        if source in ("manager", "user", "user_manager", "user/manager"):
            products, errors = build_user_restock_data()
        else:
            products, errors = build_live_restock_data()

        summary = {

            "total_products": len(products),

            "high_risk": sum(1 for item in products if item["risk"] == "HIGH"),

            "medium_risk": sum(1 for item in products if item["risk"] == "MEDIUM"),

            "low_risk": sum(1 for item in products if item["risk"] == "LOW"),

            "total_order": sum(item["recommended_order"] for item in products)

        }

        return jsonify({"summary": summary, "products": products, "errors": errors})

    except Exception as error:

        return jsonify({"error": str(error)}), 500






@app.route("/api/data-sources")
def data_sources_api():
    """Expose the two supported data sources and the user's available stores."""
    with get_inventory_connection() as connection:
        rows = connection.execute(
            "SELECT id, name FROM stores WHERE user_id=? ORDER BY name",
            (current_user_id(),)
        ).fetchall()
    return jsonify({
        "sources": [
            {"id": "kaggle", "name": "Kaggle Historical Dataset"},
            {"id": "manager", "name": "User/Manager Data"}
        ],
        "manager_stores": [dict(row) for row in rows]
    })


@app.route("/api/manager/inventory", methods=["GET", "POST"])
def manager_inventory_api():
    """Read/update stock and supplier lead time for account-owned products."""
    user_id = current_user_id()
    with get_inventory_connection() as connection:
        if request.method == "GET":
            rows = connection.execute("""
                SELECT s.name AS store, p.store_id, p.id AS product_id, p.name AS product,
                       p.current_stock, p.lead_time
                FROM store_products p JOIN stores s ON s.id=p.store_id
                WHERE p.user_id=? AND s.user_id=? ORDER BY s.name,p.name
            """, (user_id, user_id)).fetchall()
            return jsonify({"records": [dict(row) for row in rows]})

        data = request.get_json(silent=True) or {}
        try:
            store_id = int(data["store_id"])
            product_id = int(data["product_id"])
            stock = int(data["current_stock"])
            lead = int(data["lead_time"])
        except (KeyError, TypeError, ValueError):
            return jsonify({"error": "Provide store, product, non-negative stock and lead time."}), 400
        if stock < 0 or not 1 <= lead <= 30:
            return jsonify({"error": "Stock must be non-negative and lead time must be 1–30 days."}), 400
        cur = connection.execute("""
            UPDATE store_products SET current_stock=?, lead_time=?
            WHERE id=? AND store_id=? AND user_id=?
        """, (stock, lead, product_id, store_id, user_id))
        if cur.rowcount != 1:
            return jsonify({"error": "Product not found in your account."}), 404
        return jsonify({"message": "Manager inventory updated successfully."})


@app.route("/api/restock/download")

def download_restock_report():

    try:

        source = active_data_source()
        if source in ("manager", "user", "user_manager", "user/manager"):
            products, errors = build_user_restock_data()
        else:
            products, errors = build_live_restock_data()

        if not products:

            return jsonify({"error": "No usable inventory records. Save inventory first."}), 404

        df = pd.DataFrame(products)

        if "forecasts" in df.columns:

            df = df.drop(columns=["forecasts"])

        output = io.BytesIO(df.to_csv(index=False).encode("utf-8"))

        output.seek(0)

        return send_file(

            output,

            as_attachment=True,

            download_name=("smartretail_manager_restock_recommendations.csv" if active_data_source() == "manager" else "smartretail_kaggle_restock_recommendations.csv"),

            mimetype="text/csv"

        )

    except Exception as error:

        return jsonify({"error": str(error)}), 500





# ==================================================*

# MANAGER INVENTORY INPUT*

# ==================================================*



INVENTORY_HTML = """

<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>SmartRetail AI - Manager Inventory Input</title>

<style>

*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:#f4f6fb;color:#1e293b}.wrap{max-width:1100px;margin:32px auto;padding:20px}.top{display:flex;justify-content:space-between;align-items:center;gap:15px;flex-wrap:wrap}.top a{color:#2563eb;text-decoration:none;font-weight:bold}.panel{background:white;padding:25px;border-radius:12px;margin-top:22px;box-shadow:0 3px 12px rgba(0,0,0,.05)}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}label{display:block;font-weight:bold;margin-bottom:8px}select,input{width:100%;padding:12px;border:1px solid #cbd5e1;border-radius:7px;font-size:15px}button{padding:12px 20px;border:0;border-radius:7px;background:#2563eb;color:white;font-size:15px;cursor:pointer;margin-top:18px}button:hover{background:#1d4ed8}.message{margin-top:15px;font-weight:bold}.success{color:#15803d}.error{color:#b91c1c}.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;margin-top:12px}th,td{text-align:left;padding:12px;border-bottom:1px solid #e2e8f0}th{background:#f8fafc}.muted{color:#64748b;font-size:14px;line-height:1.5}@media(max-width:650px){.grid{grid-template-columns:1fr}.wrap{padding:12px}}

</style>

</head>

<body>

<div class="wrap">

 <div class="top"><div><h1>Manager Inventory Input</h1><p>Enter the manager-reported physical stock for the selected Kaggle store and product.</p></div><a href="/">← Back to Dashboard</a></div>

 <div class="panel">

  <h3>Add or Update Inventory</h3>

  <p class="muted">Kaggle historical sales provide the demand forecast. The manager only enters current physical stock and supplier lead time; saving again updates the existing inventory record.</p>

  <div class="grid">

   <div><label for="store">Store</label><select id="store">{% for store in stores %}<option value="{{ store }}">Store {{ store }}</option>{% endfor %}</select></div>

   <div><label for="item">Product</label><select id="item"><option>Loading products...</option></select></div>

   <div><label for="stock">Current Stock (units)</label><input id="stock" type="number" min="0" step="1" placeholder="Example: 45"></div>

   <div><label for="lead">Supplier Lead Time (days)</label><input id="lead" type="number" min="1" max="30" step="1" value="3"></div>

  </div>

  <button onclick="saveInventory()">Save Inventory</button><div id="message" class="message"></div>

 </div>

 <div class="panel"><h3>Saved Inventory Records</h3><div class="table-wrap"><table><thead><tr><th>Store</th><th>Product</th><th>Current Stock</th><th>Lead Time</th><th>Last Updated</th></tr></thead><tbody id="records"><tr><td colspan="5">Loading...</td></tr></tbody></table></div></div>

</div>

<script>

async function loadProducts(){const store=document.getElementById('store').value;const select=document.getElementById('item');try{const r=await fetch(`/api/products/${store}`);const d=await r.json();if(!r.ok)throw new Error(d.error||'Could not load products');select.innerHTML=d.products.map(id=>`<option value="${id}">Product ${id}</option>`).join('')}catch(e){select.innerHTML='<option value="">Unavailable</option>';document.getElementById('message').textContent=e.message;document.getElementById('message').className='message error'}}

document.getElementById('store').addEventListener('change',loadProducts);

async function loadRecords(){const body=document.getElementById('records');try{const r=await fetch('/api/inventory');const d=await r.json();if(!r.ok)throw new Error(d.error||'Could not load records');if(!d.records.length){body.innerHTML='<tr><td colspan="5">No inventory records saved yet.</td></tr>';return}body.innerHTML=d.records.map(x=>`<tr><td>Store ${x.store_id}</td><td>Product ${x.item_id}</td><td>${x.current_stock}</td><td>${x.lead_time} days</td><td>${x.updated_at}</td></tr>`).join('')}catch(e){body.innerHTML=`<tr><td colspan="5">${e.message}</td></tr>`}}

async function saveInventory(){const msg=document.getElementById('message');msg.className='message';msg.textContent='';const stock=document.getElementById('stock').value;const lead=document.getElementById('lead').value;const payload={store_id:Number(document.getElementById('store').value),item_id:Number(document.getElementById('item').value),current_stock:Number(stock),lead_time:Number(lead)};if(stock===''||!Number.isInteger(payload.current_stock)||payload.current_stock<0){msg.textContent='Enter current stock as a non-negative whole number.';msg.className='message error';return}if(lead===''||!Number.isInteger(payload.lead_time)||payload.lead_time<1||payload.lead_time>30){msg.textContent='Lead time must be between 1 and 30 days.';msg.className='message error';return}try{const r=await fetch('/api/inventory',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.error||'Could not save inventory');msg.textContent=d.message;msg.className='message success';document.getElementById('stock').value='';await loadRecords()}catch(e){msg.textContent=e.message;msg.className='message error'}}

loadProducts();loadRecords();

</script>

</body></html>

"""



@app.route("/inventory")

def inventory_page():

    try:
        if source_is_manager():
            return render_template_string("""<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>My Manager Inventory</title><style>body{font-family:Arial;background:#f4f6fb;color:#172033;margin:0}.wrap{max-width:1050px;margin:30px auto;padding:20px}.panel{background:white;padding:22px;border-radius:12px;margin:18px 0}input{padding:9px;width:90px}button{padding:9px 14px;background:#2563eb;color:white;border:0;border-radius:6px;cursor:pointer}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:12px;border-bottom:1px solid #e2e8f0}.muted{color:#64748b}</style></head><body><main class='wrap'><h1>Manager Inventory — My User Data</h1><p class='muted'>Update stock and supplier lead time for products in your own stores. Demand calculations use your recorded sales history (minimum 7 distinct sales dates).</p><p><a href='/'>Dashboard</a> | <a href='/products-sales'>Add Products / Sales</a></p><section class='panel'><table><thead><tr><th>Store</th><th>Product</th><th>Current stock</th><th>Lead time</th><th>Action</th></tr></thead><tbody id='rows'><tr><td colspan='5'>Loading...</td></tr></tbody></table><p id='msg'></p></section></main><script>async function load(){let r=await fetch('/api/manager/inventory'),d=await r.json();if(!r.ok)throw Error(d.error||'Could not load inventory');document.getElementById('rows').innerHTML=d.records.map(x=>`<tr><td>${x.store}</td><td>${x.product}</td><td><input id='s${x.product_id}' type='number' min='0' value='${x.current_stock}'></td><td><input id='l${x.product_id}' type='number' min='1' max='30' value='${x.lead_time}'></td><td><button onclick='save(${x.store_id},${x.product_id})'>Save</button></td></tr>`).join('')||'<tr><td colspan="5">No products yet. Add products under Products & Sales.</td></tr>'}async function save(store,product){let r=await fetch('/api/manager/inventory',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({store_id:store,product_id:product,current_stock:+document.getElementById('s'+product).value,lead_time:+document.getElementById('l'+product).value})}),d=await r.json();document.getElementById('msg').textContent=d.message||d.error; if(r.ok)load()}load().catch(e=>document.getElementById('msg').textContent=e.message)</script></body></html>""")

        return render_template_string(INVENTORY_HTML, stores=get_stores())

    except Exception as error:

        return f"Could not load inventory page: {error}", 500



@app.route("/api/inventory", methods=["GET", "POST"])

def inventory_api():

    try:

        if request.method == "GET":

            with get_inventory_connection() as connection:

                rows = connection.execute(

                    "SELECT store_id, item_id, current_stock, lead_time, updated_at FROM inventory WHERE user_id = ? ORDER BY store_id, item_id",
                    (current_user_id(),)

                ).fetchall()

            return jsonify({"records": [dict(row) for row in rows], "count": len(rows)})



        data = request.get_json(silent=True) or {}

        store_id = int(data["store_id"])

        item_id = int(data["item_id"])

        current_stock = int(data["current_stock"])

        lead_time = int(data["lead_time"])

        if store_id not in get_stores():

            return jsonify({"error": "Select a valid store."}), 400

        if item_id not in get_products(store_id):

            return jsonify({"error": "Select a valid product for this store."}), 400

        if current_stock < 0:

            return jsonify({"error": "Current stock cannot be negative."}), 400

        if lead_time < 1 or lead_time > 30:

            return jsonify({"error": "Lead time must be between 1 and 30 days."}), 400

        updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with get_inventory_connection() as connection:

            connection.execute(

                """INSERT INTO inventory (user_id, store_id, item_id, current_stock, lead_time, updated_at)

                   VALUES (?, ?, ?, ?, ?, ?)

                   ON CONFLICT(user_id, store_id, item_id) DO UPDATE SET

                   current_stock=excluded.current_stock, lead_time=excluded.lead_time, updated_at=excluded.updated_at""",

                (current_user_id(), store_id, item_id, current_stock, lead_time, updated_at)

            )

        return jsonify({"message": "Inventory saved successfully.", "store_id": store_id, "item_id": item_id})

    except (KeyError, TypeError, ValueError) as error:

        return jsonify({"error": f"Invalid or missing input: {error}"}), 400

    except Exception as error:

        return jsonify({"error": str(error)}), 500



# RUN FLASK



# ==================================================



if __name__ == "__main__":



    app.run(



        debug=True,



        host="127.0.0.1",



        port=5000



    )
     
