# FoodHub — Online Food Ordering Prototype

A Django web application prototype for online food ordering with menu browsing, cart, authentication, payments, order tracking, admin dashboard, and bilingual support (English & Arabic).

## Features

- **Menu** — Browse categories with product images, descriptions, and prices
- **Cart & Orders** — Add items, update quantities, checkout, and place orders
- **Authentication** — Register, login, and logout
- **Payments** — Online payment (simulated) or Cash on Delivery
- **Order Tracking** — Visual status timeline (Pending → Delivered)
- **Admin Dashboard** — Manage products and update order statuses (staff only)
- **Multi-language** — Switch between English (EN) and Arabic (عربي) with RTL layout

## Quick Start

```bash
cd food
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

**Important:** Always run commands from the `food` folder so Django uses the correct database (`food/db.sqlite3`). The menu loads sample dishes automatically on first visit if the database is empty.

Open **http://127.0.0.1:8000/** in your browser.

## Demo Accounts

| Role     | Username  | Password     |
|----------|-----------|--------------|
| Admin    | `admin`   | `admin123`   |
| Customer | `customer`| `customer123`|

- **Admin** can access `/dashboard/` to manage products and orders.
- **Customer** can browse the menu, add to cart, and place orders.

## Project Structure

```
food/
├── food/                      # Django project settings
├── food_ordering/
│   ├── models.py              # Shared database models
│   ├── cart.py                # Session cart helpers
│   ├── utils.py               # Shared helpers
│   ├── urls.py                # Root URL router
│   ├── user/                  # Customer-facing app
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── forms.py
│   └── admin/                 # Staff dashboard app
│       ├── views.py
│       ├── urls.py
│       └── forms.py
├── templates/food_ordering/
│   ├── user/                  # Menu, cart, orders, auth
│   ├── admin/                 # Dashboard, products, categories
│   └── includes/              # Shared partials
├── static/css/
├── locale/
└── manage.py
```

## Language Support

Click **EN** or **عربي** in the navbar to switch languages. Arabic activates RTL layout automatically.

To update translations after changing strings:

```bash
python manage.py makemessages -l ar
# Edit locale/ar/LC_MESSAGES/django.po
python manage.py compilemessages
```

## Tech Stack

- Python 3.12+
- Django 6.0
- SQLite (default)
- Session-based shopping cart
