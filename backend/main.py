from fastapi import FastAPI, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from datetime import datetime
import sqlite3
import os
import secrets

from .database import get_db


# ==========================================
# FASTAPI CONFIGURATION
# ==========================================

app = FastAPI(
    title="SmartRetail AI",
    description="Retail Demand Forecasting and Stockout Risk Analysis",
    version="1.0.0"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# SHARED SINGLE USER
# ==========================================

def get_current_user_id(db):

    user = db.execute(
        """
        SELECT id
        FROM users
        ORDER BY id
        LIMIT 1
        """
    ).fetchone()

    # Create shared user only if no user exists.
    # This does not introduce a login system.

    if user is None:

        cursor = db.execute(
            """
            INSERT INTO users(
                name,
                email,
                password_hash,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                "SmartRetail User",
                "smartretail-no-login@local.invalid",
                secrets.token_hex(32),
                datetime.now().isoformat(timespec="seconds")
            )
        )

        db.commit()

        return cursor.lastrowid

    return user["id"]


# ==========================================
# HOME ROUTE
# ==========================================

@app.get("/")
def home():

    return {
        "message": "SmartRetail AI FastAPI Backend Running"
    }


# ==========================================
# BACKEND HEALTH CHECK
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# ==========================================
# DATABASE HEALTH CHECK
# ==========================================

@app.get("/health/database")
def database_health(
    db: sqlite3.Connection = Depends(get_db)
):

    try:

        tables = db.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
            """
        ).fetchall()

        return {
            "status": "connected",
            "database": "inventory.db",
            "tables": [table["name"] for table in tables]
        }

    except Exception as error:

        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": str(error)
            }
        )


# ==========================================
# STORES API
# ==========================================

# GET ALL STORES

@app.get("/api/stores")
def get_stores(
    db: sqlite3.Connection = Depends(get_db)
):

    user_id = get_current_user_id(db)

    rows = db.execute(
        """
        SELECT id, name, location, created_at
        FROM stores
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    ).fetchall()

    return {
        "stores": [dict(row) for row in rows]
    }


# CREATE STORE

@app.post("/api/stores")
def create_store(
    data: dict = Body(default={}),
    db: sqlite3.Connection = Depends(get_db)
):

    user_id = get_current_user_id(db)

    name = str(data.get("name", "")).strip()

    location = str(
        data.get("location", "")
    ).strip()

    if (
        not name
        or len(name) > 100
        or len(location) > 150
    ):

        return JSONResponse(
            status_code=400,
            content={
                "error": "Enter a store name (maximum 100 characters) and a location up to 150 characters."
            }
        )

    try:

        cursor = db.execute(
            """
            INSERT INTO stores(
                user_id,
                name,
                location,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                name,
                location,
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            )
        )

        db.commit()

        return JSONResponse(
            status_code=201,
            content={
                "message": "Store created successfully.",
                "store_id": cursor.lastrowid
            }
        )

    except sqlite3.IntegrityError:

        return JSONResponse(
            status_code=409,
            content={
                "error": "You already have a store with this name."
            }
        )


# DELETE STORE

@app.delete("/api/stores/{store_id}")
def delete_store(
    store_id: int,
    db: sqlite3.Connection = Depends(get_db)
):

    user_id = get_current_user_id(db)

    row = db.execute(
        """
        SELECT id
        FROM stores
        WHERE id = ? AND user_id = ?
        """,
        (store_id, user_id)
    ).fetchone()

    if not row:

        return JSONResponse(
            status_code=404,
            content={
                "error": "Store not found in your account."
            }
        )

    try:

        db.execute(
            """
            DELETE FROM stores
            WHERE id = ? AND user_id = ?
            """,
            (store_id, user_id)
        )

        db.commit()

        return {
            "message": "Store deleted successfully."
        }

    except sqlite3.IntegrityError:

        db.rollback()

        return JSONResponse(
            status_code=409,
            content={
                "error": "Cannot delete this store because related records exist."
            }
        )


# ==========================================
# STORE PRODUCTS API
# ==========================================

# GET ALL PRODUCTS

@app.get("/api/store-products")
def get_store_products(
    db: sqlite3.Connection = Depends(get_db)
):

    user_id = get_current_user_id(db)

    rows = db.execute(
        """
        SELECT
            p.id,
            p.store_id,
            s.name AS store_name,
            p.name,
            p.category,
            p.sku,
            p.current_stock,
            p.lead_time,
            p.created_at

        FROM store_products p

        JOIN stores s
        ON s.id = p.store_id

        WHERE p.user_id = ?

        ORDER BY s.name, p.name
        """,
        (user_id,)
    ).fetchall()

    return {
        "products": [dict(row) for row in rows]
    }


# CREATE PRODUCT

@app.post("/api/store-products")
def create_store_product(
    data: dict = Body(default={}),
    db: sqlite3.Connection = Depends(get_db)
):

    user_id = get_current_user_id(db)

    try:

        store_id = int(data.get("store_id"))

        stock = int(
            data.get("current_stock", 0)
        )

        lead = int(
            data.get("lead_time", 1)
        )

    except (TypeError, ValueError):

        return JSONResponse(
            status_code=400,
            content={
                "error": "Choose a store and enter valid whole-number stock and lead time."
            }
        )

    name = str(
        data.get("name", "")
    ).strip()

    category = str(
        data.get("category", "")
    ).strip()

    sku = str(
        data.get("sku", "")
    ).strip()

    owned = db.execute(
        """
        SELECT id
        FROM stores
        WHERE id = ? AND user_id = ?
        """,
        (store_id, user_id)
    ).fetchone()

    if not owned:

        return JSONResponse(
            status_code=403,
            content={
                "error": "That store does not belong to your account."
            }
        )

    if (
        not name
        or len(name) > 100
        or len(category) > 80
        or len(sku) > 50
        or stock < 0
        or not 1 <= lead <= 30
    ):

        return JSONResponse(
            status_code=400,
            content={
                "error": "Enter a product name, non-negative stock, and lead time from 1 to 30 days."
            }
        )

    try:

        cursor = db.execute(
            """
            INSERT INTO store_products(
                user_id,
                store_id,
                name,
                category,
                sku,
                current_stock,
                lead_time,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                store_id,
                name,
                category,
                sku,
                stock,
                lead,
                datetime.now().isoformat(
                    timespec="seconds"
                )
            )
        )

        db.commit()

        return JSONResponse(
            status_code=201,
            content={
                "message": "Product added to this store.",
                "product_id": cursor.lastrowid
            }
        )

    except sqlite3.IntegrityError:

        return JSONResponse(
            status_code=409,
            content={
                "error": "A product with this name already exists in this store."
            }
        )


# ==========================================
# SALES API
# ==========================================

# GET RECENT SALES

@app.get("/api/sales")
def get_sales(
    db: sqlite3.Connection = Depends(get_db)
):

    user_id = get_current_user_id(db)

    rows = db.execute(
        """
        SELECT
            x.id,
            x.sale_date,
            x.quantity,
            x.unit_price,
            s.name AS store_name,
            p.name AS product_name

        FROM sales x

        JOIN stores s
        ON s.id = x.store_id

        JOIN store_products p
        ON p.id = x.product_id

        WHERE x.user_id = ?

        ORDER BY x.sale_date DESC, x.id DESC

        LIMIT 100
        """,
        (user_id,)
    ).fetchall()

    return {
        "sales": [dict(row) for row in rows]
    }


# RECORD SALE

@app.post("/api/sales")
def create_sale(
    data: dict = Body(default={}),
    db: sqlite3.Connection = Depends(get_db)
):

    user_id = get_current_user_id(db)

    try:

        store_id = int(
            data.get("store_id")
        )

        product_id = int(
            data.get("product_id")
        )

        quantity = int(
            data.get("quantity")
        )

        price = float(
            data.get("unit_price", 0)
        )

        sale_date = str(
            data.get("sale_date", "")
        )

        datetime.strptime(
            sale_date,
            "%Y-%m-%d"
        )

    except (TypeError, ValueError):

        return JSONResponse(
            status_code=400,
            content={
                "error": "Enter a valid store, product, date, quantity and price."
            }
        )

    product = db.execute(
        """
        SELECT id

        FROM store_products

        WHERE id = ?
        AND store_id = ?
        AND user_id = ?
        """,
        (
            product_id,
            store_id,
            user_id
        )
    ).fetchone()

    if not product:

        return JSONResponse(
            status_code=403,
            content={
                "error": "Select a product belonging to the selected store and your account."
            }
        )

    if quantity <= 0 or price < 0:

        return JSONResponse(
            status_code=400,
            content={
                "error": "Quantity must be greater than zero and price cannot be negative."
            }
        )

    db.execute(
        """
        INSERT INTO sales(
            user_id,
            store_id,
            product_id,
            sale_date,
            quantity,
            unit_price,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            store_id,
            product_id,
            sale_date,
            quantity,
            price,
            datetime.now().isoformat(
                timespec="seconds"
            )
        )
    )

    db.commit()

    return JSONResponse(
        status_code=201,
        content={
            "message": "Sale recorded successfully."
        }
    )