"""
Shiv Shakti Computers - Flask Product Showcase
=================================================
Stack: Flask + Google Sheets (Apps Script) + Local image uploads
Author: Upgraded version with auth, security & modern UI
"""

import json
import os
import uuid
from functools import wraps
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

# ── Load .env ──────────────────────────────────────────────────────────────────
load_dotenv()

app = Flask(__name__)

# Secret key MUST be set via environment variable in production
app.secret_key = os.environ.get("SESSION_SECRET", "dev-fallback-change-me-in-production")

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent
DATA_DIR    = BASE_DIR / "data"
UPLOAD_DIR  = BASE_DIR / "static" / "uploads"
PRODUCTS_FILE = DATA_DIR / "products.json"
CONFIG_FILE   = DATA_DIR / "config.json"

# ── Shop constants (edit these) ────────────────────────────────────────────────
SHOP_NAME        = "Shiv Shakti Computers"
OWNER_NAME       = "Nishant Dwivedi"
TAGLINE          = "All types of software and hardware solutions"
CONTACT_NUMBER   = "+91 98765 43210"
WHATSAPP_NUMBER  = "919876543210"
ADDRESS          = "Local computer shop, India"
CATEGORIES       = ["CCTV", "Laptop", "Printer", "Computer Accessories"]

# ── Upload constraints ─────────────────────────────────────────────────────────
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
MAX_FILE_SIZE_MB   = 2
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# ── Admin credentials (ALWAYS from environment) ────────────────────────────────
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "change-this-password")

# ── Starter products (shown on first run) ─────────────────────────────────────
STARTER_PRODUCTS = [
    {
        "id": "p1",
        "name": "CP Plus 2MP Dome Camera",
        "price": "1200",
        "category": "CCTV",
        "description": "Indoor/outdoor dome camera with night vision and wide angle lens.",
        "image": "https://images.unsplash.com/photo-1557597774-9d273605dfa9?auto=format&fit=crop&w=900&q=80",
    },
    {
        "id": "p2",
        "name": "Hikvision 4 Channel DVR",
        "price": "3500",
        "category": "CCTV",
        "description": "4-channel DVR with H.265+ compression, remote monitoring support.",
        "image": "https://images.unsplash.com/photo-1587831990711-23ca6441447b?auto=format&fit=crop&w=900&q=80",
    },
    {
        "id": "p3",
        "name": "Dell Inspiron Laptop",
        "price": "45000",
        "category": "Laptop",
        "description": "Intel Core i5, 8GB RAM, 512GB SSD. Ideal for home and office use.",
        "image": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=900&q=80",
    },
    {
        "id": "p4",
        "name": "HP ProBook Core i5",
        "price": "52000",
        "category": "Laptop",
        "description": "Business laptop with long battery life, backlit keyboard, and Full HD display.",
        "image": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=900&q=80",
    },
    {
        "id": "p5",
        "name": "Epson EcoTank Printer",
        "price": "14500",
        "category": "Printer",
        "description": "High-yield ink tank printer. Print thousands of pages without cartridge change.",
        "image": "https://images.unsplash.com/photo-1612815154858-60aa4c59eaa6?auto=format&fit=crop&w=900&q=80",
    },
    {
        "id": "p6",
        "name": "Logitech Wireless Mouse",
        "price": "650",
        "category": "Computer Accessories",
        "description": "Comfortable ergonomic wireless mouse with 18-month battery life.",
        "image": "https://images.unsplash.com/photo-1527814050087-3793815479db?auto=format&fit=crop&w=900&q=80",
    },
]


# ╔══════════════════════════════════════════════════════════════════╗
# ║                    FILE HELPERS                                  ║
# ╚══════════════════════════════════════════════════════════════════╝

def ensure_files():
    """Create required directories and seed starter data on first run."""
    DATA_DIR.mkdir(exist_ok=True)
    UPLOAD_DIR.mkdir(exist_ok=True)
    if not PRODUCTS_FILE.exists():
        _write_json(PRODUCTS_FILE, STARTER_PRODUCTS)
    if not CONFIG_FILE.exists():
        _write_json(CONFIG_FILE, {"apps_script_url": ""})


def _read_json(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path, data):
    path.parent.mkdir(exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_config():
    ensure_files()
    config = _read_json(CONFIG_FILE)
    env_url = os.environ.get("APPS_SCRIPT_URL", "").strip()
    if env_url:
        config["apps_script_url"] = env_url
    return config


def save_config(config):
    _write_json(CONFIG_FILE, config)


def load_local_products():
    ensure_files()
    return _read_json(PRODUCTS_FILE)


def save_local_products(products):
    _write_json(PRODUCTS_FILE, products)


# ╔══════════════════════════════════════════════════════════════════╗
# ║                 GOOGLE SHEETS (APPS SCRIPT)                      ║
# ╚══════════════════════════════════════════════════════════════════╝

def call_apps_script(action, payload=None):
    """
    POST a request to the Google Apps Script Web App.
    Returns the JSON response or None if no URL is configured.
    Raises RuntimeError on API-level failure.
    """
    url = load_config().get("apps_script_url", "").strip()
    if not url:
        return None
    resp = requests.post(
        url,
        json={"action": action, "payload": payload or {}},
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()
    if not data.get("success"):
        raise RuntimeError(data.get("message", "Google Sheets request failed"))
    return data


def get_products():
    """Fetch products from Sheets; fall back to local JSON on failure."""
    try:
        data = call_apps_script("list")
        if data and isinstance(data.get("products"), list):
            save_local_products(data["products"])
            return data["products"]
    except Exception as err:
        flash(f"Google Sheets unavailable — showing cached products. ({err})", "warning")
    return load_local_products()


def persist_product(product):
    """Save new product locally then sync to Sheets."""
    products = load_local_products()
    products.append(product)
    save_local_products(products)
    try:
        call_apps_script("create", product)
    except Exception as err:
        flash(f"Saved locally, but Google Sheets sync failed. ({err})", "warning")


def modify_product(product_id, updated):
    """Update a product locally then sync to Sheets."""
    products = load_local_products()
    products = [updated if p["id"] == product_id else p for p in products]
    save_local_products(products)
    try:
        call_apps_script("update", updated)
    except Exception as err:
        flash(f"Updated locally, but Google Sheets sync failed. ({err})", "warning")


def remove_product(product_id):
    """Delete a product locally then sync to Sheets."""
    products = [p for p in load_local_products() if p["id"] != product_id]
    save_local_products(products)
    try:
        call_apps_script("delete", {"id": product_id})
    except Exception as err:
        flash(f"Deleted locally, but Google Sheets sync failed. ({err})", "warning")


# ╔══════════════════════════════════════════════════════════════════╗
# ║                   IMAGE UPLOAD HELPERS                           ║
# ╚══════════════════════════════════════════════════════════════════╝

def _allowed_ext(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file_storage):
    """
    Validate and save an uploaded image.
    - Only jpg/png/jpeg allowed
    - Max 2 MB
    - Renamed to UUID to prevent path traversal
    Returns a URL path string or '' if no file was provided.
    Raises ValueError on invalid file.
    """
    if not file_storage or file_storage.filename == "":
        return ""

    # Validate extension
    if not _allowed_ext(file_storage.filename):
        raise ValueError("Only JPG, JPEG, and PNG images are allowed.")

    # Read into memory to check size (avoid reading huge files)
    file_storage.seek(0, 2)          # seek to end
    size = file_storage.tell()
    file_storage.seek(0)             # reset

    if size > MAX_FILE_SIZE_BYTES:
        raise ValueError(f"Image must be smaller than {MAX_FILE_SIZE_MB} MB.")

    ext = secure_filename(file_storage.filename).rsplit(".", 1)[1].lower()
    saved_name = f"{uuid.uuid4().hex}.{ext}"
    file_storage.save(UPLOAD_DIR / saved_name)
    return url_for("static", filename=f"uploads/{saved_name}")


# ╔══════════════════════════════════════════════════════════════════╗
# ║                    AUTH DECORATOR                                ║
# ╚══════════════════════════════════════════════════════════════════╝

def login_required(f):
    """Redirect to /login if admin session is not active."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please log in to access the admin panel.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ╔══════════════════════════════════════════════════════════════════╗
# ║                    CONTEXT HELPER                                ║
# ╚══════════════════════════════════════════════════════════════════╝

def site_ctx():
    """Common template context shared across all pages."""
    return {
        "shop_name": SHOP_NAME,
        "owner_name": OWNER_NAME,
        "tagline": TAGLINE,
        "contact_number": CONTACT_NUMBER,
        "whatsapp_number": WHATSAPP_NUMBER,
        "address": ADDRESS,
        "categories": CATEGORIES,
    }


# ╔══════════════════════════════════════════════════════════════════╗
# ║                        ROUTES                                    ║
# ╚══════════════════════════════════════════════════════════════════╝

# ── Public: Home ───────────────────────────────────────────────────────────────
@app.route("/")
def home():
    selected = request.args.get("category", "All Products")
    products = get_products()
    if selected != "All Products":
        products = [p for p in products if p.get("category") == selected]
    return render_template(
        "index.html",
        products=products,
        selected_category=selected,
        **site_ctx(),
    )


# ── Auth: Login ────────────────────────────────────────────────────────────────
@app.route("/login", methods=["GET", "POST"])
def login():
    # Already logged in → go to admin
    if session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            session.permanent = False  # session ends when browser closes
            flash("Welcome back! You are now logged in.", "success")
            return redirect(url_for("admin"))
        else:
            flash("Invalid username or password. Please try again.", "error")

    return render_template("login.html", **site_ctx())


# ── Auth: Logout ───────────────────────────────────────────────────────────────
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


# ── Admin: Dashboard ───────────────────────────────────────────────────────────
@app.route("/admin")
@login_required
def admin():
    edit_id      = request.args.get("edit")
    products     = get_products()
    edit_product = next((p for p in products if p["id"] == edit_id), None)
    config       = load_config()
    return render_template(
        "admin.html",
        products=products,
        edit_product=edit_product,
        config=config,
        **site_ctx(),
    )


# ── Admin: Save (Add / Edit) ───────────────────────────────────────────────────
@app.route("/admin/save", methods=["POST"])
@login_required
def admin_save():
    product_id = request.form.get("id") or uuid.uuid4().hex
    is_edit    = bool(request.form.get("id"))

    # ── Validate name & price ──────────────────────────────────────
    name  = request.form.get("name", "").strip()
    price = request.form.get("price", "").strip()
    desc  = request.form.get("description", "").strip()

    errors = []
    if not name:
        errors.append("Product name is required.")
    if not price:
        errors.append("Price is required.")
    elif not price.replace(".", "").isdigit():
        errors.append("Price must be a valid number.")

    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("admin", edit=product_id if is_edit else None))

    # ── Handle image ──────────────────────────────────────────────
    image = request.form.get("existing_image", "")
    try:
        uploaded = save_image(request.files.get("image"))
        if uploaded:
            image = uploaded
    except ValueError as err:
        flash(str(err), "error")
        return redirect(url_for("admin"))

    product = {
        "id":          product_id,
        "name":        name,
        "price":       price,
        "category":    request.form.get("category", CATEGORIES[0]),
        "description": desc,
        "image":       image,
    }

    if is_edit:
        modify_product(product_id, product)
        flash(f"✅ '{name}' updated successfully.", "success")
    else:
        persist_product(product)
        flash(f"✅ '{name}' added successfully.", "success")

    return redirect(url_for("admin"))


# ── Admin: Delete ──────────────────────────────────────────────────────────────
@app.route("/admin/delete/<product_id>", methods=["POST"])
@login_required
def admin_delete(product_id):
    remove_product(product_id)
    flash("🗑️ Product deleted successfully.", "success")
    return redirect(url_for("admin"))


# ── Admin: Google Sheets URL ───────────────────────────────────────────────────
@app.route("/admin/integration", methods=["POST"])
@login_required
def admin_integration():
    url = request.form.get("apps_script_url", "").strip()
    save_config({"apps_script_url": url})
    flash("🔗 Google Apps Script URL saved.", "success")
    return redirect(url_for("admin"))


# ╔══════════════════════════════════════════════════════════════════╗
# ║                       APP STARTUP                                ║
# ╚══════════════════════════════════════════════════════════════════╝

if __name__ == "__main__":
    ensure_files()
    # debug=False in production; use FLASK_DEBUG=0 in .env
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=debug_mode,
    )
