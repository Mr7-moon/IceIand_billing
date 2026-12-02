"""First-run menu seed.

Creates the 16 ICE LAND categories and imports seed_data/menu_seed.csv.
Everything in the seed CSV is flagged "needs verification" for the Admin.

Command line:  python seed.py [path/to/menu.csv]   (imports/updates a menu CSV)
"""
import os
import sys

CATEGORIES = [
    "Burgers", "Sandwiches", "Fries", "Shawarma", "Pasta", "Pizza", "Pizza Deals",
    "Fresh Juices", "Quality Shakes", "Quality Coladas", "Samodi Juice", "Milk Shakes",
    "Ice Blended Juice", "Dry Fruit Shake", "Dahi Balay & Fruit Chat", "Ice Cream",
]


def seed_if_empty(db, csv_path):
    """Seed categories and sample items only when the menu is completely empty."""
    import menu_import

    if db.execute("SELECT COUNT(*) FROM categories").fetchone()[0] > 0:
        return
    for order, name in enumerate(CATEGORIES, start=1):
        db.execute("INSERT INTO categories (category_name, sort_order) VALUES (?, ?)", (name, order))
    if csv_path and os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8-sig") as fh:
            menu_import.import_csv_text(fh.read(), update_existing=False)


if __name__ == "__main__":
    from app import create_app
    import menu_import

    path = sys.argv[1] if len(sys.argv) > 1 else None
    if not path:
        print("Usage: python seed.py path/to/menu.csv")
        sys.exit(1)
    app = create_app()
    with app.app_context():
        with open(path, "r", encoding="utf-8-sig") as fh:
            print(menu_import.import_csv_text(fh.read(), update_existing=True))
