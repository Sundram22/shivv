# Shiv Shakti Computers — Setup Guide

## Project Structure

```
shiv-shakti-computers/
├── app.py                  ← Main Flask application
├── requirements.txt        ← Python dependencies
├── .env.example            ← Copy this to .env
├── google_apps_script.gs   ← Paste into Google Apps Script
├── data/
│   ├── products.json       ← Local product storage (auto-created)
│   └── config.json         ← Google Sheets URL config (auto-created)
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── uploads/            ← Uploaded product images (auto-created)
└── templates/
    ├── base.html           ← Shared public layout
    ├── index.html          ← Homepage (product display)
    ├── login.html          ← Admin login
    └── admin.html          ← Admin panel
```

---

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 2. Set Up Environment Variables

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` and fill in:

| Variable         | Description                              | Example                            |
|------------------|------------------------------------------|------------------------------------|
| `SESSION_SECRET` | Long random secret for Flask sessions    | (generate one — see below)         |
| `ADMIN_USERNAME` | Admin panel username                     | `admin`                            |
| `ADMIN_PASSWORD` | Admin panel password                     | `MyStr0ngP@ssword`                 |
| `APPS_SCRIPT_URL`| Google Apps Script Web App URL (optional)| `https://script.google.com/...`    |
| `FLASK_DEBUG`    | Set `1` for dev, `0` for production      | `0`                                |

**Generate a secure SESSION_SECRET:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

---

## 3. Run the App

```bash
python app.py
```

Visit: http://localhost:5000

---

## 4. Admin Login

- URL: http://localhost:5000/login
- Username: value of `ADMIN_USERNAME` in `.env`
- Password: value of `ADMIN_PASSWORD` in `.env`

After login you can:
- Add / edit / delete products
- Upload product images
- Set Google Sheets URL

---

## 5. Set Up Google Sheets (Optional)

1. Go to https://script.google.com
2. Create a new project
3. Paste the contents of `google_apps_script.gs`
4. Click **Deploy → New Deployment**
5. Choose type: **Web App**
6. Execute as: **Me**
7. Who has access: **Anyone**
8. Click **Deploy** and copy the URL
9. Paste the URL in Admin Panel → Google Sheets Sync

---

## 6. Customize Shop Info

Edit these constants in `app.py`:

```python
SHOP_NAME       = "Shiv Shakti Computers"
OWNER_NAME      = "Nishant Dwivedi"
TAGLINE         = "All types of software and hardware solutions"
CONTACT_NUMBER  = "+91 98765 43210"
WHATSAPP_NUMBER = "919876543210"   # ← Country code + number, no spaces
ADDRESS         = "Local computer shop, India"
CATEGORIES      = ["CCTV", "Laptop", "Printer", "Computer Accessories"]
```

---

## 7. Security Checklist for Production

- [x] Set strong `SESSION_SECRET` in `.env`
- [x] Set strong `ADMIN_PASSWORD` in `.env`
- [x] Set `FLASK_DEBUG=0`
- [x] Never commit `.env` to git (add to `.gitignore`)
- [x] Use HTTPS (via Nginx or a hosting platform)
- [x] Run with `gunicorn` instead of Flask dev server:
  ```bash
  pip install gunicorn
  gunicorn app:app --bind 0.0.0.0:5000
  ```

---

## 8. .gitignore (recommended)

```
.env
data/
static/uploads/
__pycache__/
*.pyc
*.pyo
venv/
```

---

## Features Summary

| Feature                   | Status |
|---------------------------|--------|
| Admin login (session auth)| ✅     |
| Protected admin routes    | ✅     |
| Add / Edit / Delete product| ✅    |
| Image upload (JPG/PNG, 2MB)| ✅    |
| Google Sheets sync        | ✅     |
| Local fallback (JSON)     | ✅     |
| WhatsApp buy button       | ✅     |
| Product category filter   | ✅     |
| Delete confirmation popup | ✅     |
| Flash messages            | ✅     |
| Mobile responsive         | ✅     |
| Form validation           | ✅     |
| Debug off in production   | ✅     |
