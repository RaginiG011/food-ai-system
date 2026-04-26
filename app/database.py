import sqlite3
import os
import shutil
from datetime import datetime

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meals.db")

# folder to store meal images permanently
IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meal_images")
os.makedirs(IMAGES_DIR, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB)
    c    = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS meals (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT,
            food       TEXT,
            calories   REAL,
            protein    REAL,
            carbs      REAL,
            fat        REAL,
            fiber      REAL,
            meal_type  TEXT,
            food_type  TEXT,
            image_path TEXT,
            timestamp  TEXT
        )
    """)
    conn.commit()
    conn.close()
    print(f"[DB] Ready at {DB}")

def sf(val):
    try:
        return float(val) if val is not None else 0.0
    except (TypeError, ValueError):
        return 0.0

def insert_meal(username, result, meal_type, food_type, image_path=None):
    conn      = sqlite3.connect(DB)
    c         = conn.cursor()
    nutrition = result.get("nutrition", {})

    calories = sf(nutrition.get("calories", 0))
    protein  = sf(nutrition.get("protein",  0))
    carbs    = sf(nutrition.get("carbs")    or nutrition.get("carbohydrates", 0))
    fat      = sf(nutrition.get("fat")      or nutrition.get("fats",          0))
    fiber    = sf(nutrition.get("fiber",    0))

    # ── copy uploaded image into meal_images folder with unique name
    saved_image = None
    if image_path and os.path.exists(image_path):
        ext        = os.path.splitext(image_path)[1]
        ts         = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename   = f"{username}_{result.get('food','food')}_{ts}{ext}"
        dest       = os.path.join(IMAGES_DIR, filename)
        shutil.copy2(image_path, dest)
        saved_image = filename
        print(f"[DB] Image saved: {filename}")

    c.execute("""
        INSERT INTO meals
            (username, food, calories, protein, carbs, fat, fiber,
             meal_type, food_type, image_path, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now', 'localtime'))
    """, (
        username,
        str(result.get("food", "unknown")),
        calories, protein, carbs, fat, fiber,
        meal_type, food_type, saved_image
    ))
    conn.commit()
    conn.close()

def get_today_meals(username):
    conn  = sqlite3.connect(DB)
    c     = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    c.execute("""
        SELECT id, username, food, calories, meal_type, food_type,
               timestamp, protein, carbs, fat, fiber, image_path
        FROM meals
        WHERE username = ?
          AND timestamp LIKE ?
        ORDER BY timestamp ASC
    """, (username, today + "%"))
    rows = c.fetchall()
    conn.close()
    return rows