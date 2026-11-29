"""Session 1 - Product data: record type, fixed 20-product fixture, dataset generator."""
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    product_id: int
    title: str
    description: str
    category: str
    price: int      # in rupees
    stock: int
    version: int


def _p(pid, title, desc, cat, price, stock, version=1):
    return Product(pid, title, desc, cat, price, stock, version)


# Fixed 20-product fixture. It is deliberately designed with boundary traps:
#   id 5  : Laptop, price exactly 60000, in stock   -> MATCH (<= is inclusive)
#   id 10 : Laptop, price 60001                     -> no match (just over)
#   id 7, 18 : Laptop, stock 0                      -> no match (stock must be > 0)
#   id 3, 17 : Laptop, too expensive                -> no match
#   others   : cheap and in stock, but not Laptop   -> no match
FIXTURE_20 = [
    _p(1,  "AeroBook 14",      "Light 14-inch laptop",         "Laptop",     45000, 10),
    _p(2,  "Nova X Phone",     "Mid-range smartphone",         "Smartphone", 30000, 5),
    _p(3,  "ProBook Ultra",    "High-end laptop",              "Laptop",     75000, 8),
    _p(4,  "StudyMate 15",     "Student laptop",               "Laptop",     55000, 3),
    _p(5,  "WorkPad 60",       "Boundary price laptop",        "Laptop",     60000, 2),
    _p(6,  "BassBuds",         "Wireless headphones",          "Headphones",  2500, 20),
    _p(7,  "OfficeLite 15",    "Laptop, currently sold out",   "Laptop",     52000, 0),
    _p(8,  "TabGo 10",         "10-inch tablet",               "Tablet",     28000, 6),
    _p(9,  "CampusBook",       "Budget laptop",                "Laptop",     38000, 12),
    _p(10, "EdgeBook 60.001",  "Just above the price limit",   "Laptop",     60001, 4),
    _p(11, "SlimBook 13",      "Compact laptop",               "Laptop",     42000, 1),
    _p(12, "CreatorBook",      "Laptop for editing",           "Laptop",     58000, 7),
    _p(13, "ViewMax 27",       "27-inch monitor",              "Monitor",    15000, 9),
    _p(14, "EcoBook",          "Entry laptop",                 "Laptop",     35000, 15),
    _p(15, "ValueBook",        "Laptop just under 50k",        "Laptop",     49999, 5),
    _p(16, "ClickPro",         "Mechanical keyboard",          "Keyboard",    1800, 40),
    _p(17, "TitanBook",        "Gaming laptop",                "Laptop",     90000, 2),
    _p(18, "RetroBook",        "Laptop, out of stock",         "Laptop",     47000, 0),
    _p(19, "TravelBook",       "Travel laptop",                "Laptop",     59000, 6),
    _p(20, "BasicBook",        "Cheapest laptop",              "Laptop",     25000, 11),
]

# Expected answer for the fixture (given in the project brief).
EXPECTED_IDS_20 = [1, 4, 5, 9, 11, 12, 14, 15, 19, 20]


def generate_products(n, seed=42):
    """Reproducible synthetic catalogue of n products (ids 1..n). Same seed => same data."""
    rng = random.Random(seed)
    categories = ["Laptop", "Smartphone", "Tablet", "Headphones", "Monitor", "Keyboard"]
    weights = [40, 20, 10, 10, 10, 10]
    items = []
    for pid in range(1, n + 1):
        cat = rng.choices(categories, weights)[0]
        price = rng.randint(1000, 120000)
        stock = 0 if rng.random() < 0.15 else rng.randint(1, 30)
        items.append(Product(pid, f"{cat} {pid}", f"Synthetic {cat.lower()} #{pid}",
                             cat, price, stock, rng.randint(1, 3)))
    return items


def get_dataset(n):
    """n == 20 returns the fixed fixture; otherwise a seeded synthetic dataset."""
    return list(FIXTURE_20) if n == 20 else generate_products(n)
