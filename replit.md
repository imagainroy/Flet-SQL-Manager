# Workspace

## Overview

Python inventory & sales management app built with Flet (UI) and SQLAlchemy (SQLite). The pnpm/TypeScript monorepo scaffolding is left in place but inactive.

## Stack

- **UI**: Flet 0.24 (Python, Flutter-rendered)
- **Database**: SQLite via SQLAlchemy 2.0 ORM
- **Runtime**: Python 3.11

## Project Structure

```
inventory-app/
├── main.py                   # App entry, sidebar shell, dashboard stats
├── database/
│   ├── db.py                 # SQLAlchemy engine, session, Base
│   └── models.py             # Product, Sale, SaleItem ORM models
├── services/
│   ├── product_service.py    # CRUD + linear search + low stock
│   └── sale_service.py       # Create/list/delete sale + binary search
├── ui/
│   ├── theme.py              # Colors and reusable styled controls
│   ├── products_view.py      # Products screen
│   └── sales_view.py         # Sales screen
└── data/
    └── inventory.db          # Auto-created SQLite database
```

## How to Run

The "Start application" workflow runs `python inventory-app/main.py` on port 5000 in web-server mode.

## Features

- Products: list, search (linear), add (with optional image upload stored as BLOB), edit, delete, low-stock chip
- Sales: list, create with multiple items + customer name/contact/address, binary search by sale ID, delete (restores stock)
- Auto inventory deduction on sale creation, restoration on sale deletion
- Input validation, modular UI/services/database layers
