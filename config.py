import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
USERS_FILE = DATA_DIR / "users.json"
DISHES_FILE = DATA_DIR / "dishes.json"
ORDERS_FILE = DATA_DIR / "orders.json"
CATEGORIES_FILE = DATA_DIR / "categories.json"

SERVICE_FEE_RATE = 0.10
TAKEAWAY_PACKAGE_FEE = 3.00

def ensure_data_dir():
    DATA_DIR.mkdir(exist_ok=True)
