"""CSV menu import (used by the first-run seed and the Admin import page).

CSV columns: category, product, size, price, needs_verification, note
  - size blank  -> "Regular" (single fixed price)
  - price blank -> price unclear; item is flagged for Admin verification and cannot be billed
  - needs_verification: 1/yes/true to flag the item
"""
import csv
import io

from db import get_db

TRUTHY = {"1", "yes", "y", "true", "t", "x"}


def import_rows(rows, update_existing=True):
    """Insert/update menu rows. Returns a dict of counts. Raises ValueError on bad data."""
    db = get_db()
    stats = {"categories": 0, "products": 0, "variants": 0, "updated": 0, "flagged": 0}
    db.execute("BEGIN IMMEDIATE")
    try:
        for line_no, row in enumerate(rows, start=2):
            category = (row.get("category") or "").strip()
            product = (row.get("product") or "").strip()
            if not category and not product:
                continue
            if not category or not product:
                raise ValueError(f"Line {line_no}: both category and product are required.")
            size = (row.get("size") or "").strip() or "Regular"
            price_text = (row.get("price") or "").strip().replace(",", "")
            if price_text == "":
                price = None
            elif price_text.isdigit() and int(price_text) > 0:
                price = int(price_text)
            else:
                raise ValueError(f"Line {line_no}: price '{price_text}' must be a whole number above 0 (or blank).")
            verify = (row.get("needs_verification") or "").strip().lower() in TRUTHY or price is None
            note = (row.get("note") or "").strip()

            cat = db.execute("SELECT id FROM categories WHERE category_name = ?", (category,)).fetchone()
            if cat is None:
                order = db.execute("SELECT COALESCE(MAX(sort_order), 0) + 1 FROM categories").fetchone()[0]
                cur = db.execute(
                    "INSERT INTO categories (category_name, sort_order) VALUES (?, ?)", (category, order)
                )
                cat_id = cur.lastrowid
                stats["categories"] += 1
            else:
                cat_id = cat["id"]

            prod = db.execute(
                "SELECT id FROM products WHERE category_id = ? AND product_name = ?", (cat_id, product)
            ).fetchone()
            if prod is None:
                cur = db.execute(
                    "INSERT INTO products (category_id, product_name, needs_verification, verification_note) "
                    "VALUES (?, ?, ?, ?)",
                    (cat_id, product, 1 if verify else 0, note if verify else ""),
                )
                prod_id = cur.lastrowid
                stats["products"] += 1
            else:
                prod_id = prod["id"]
                if verify:
                    db.execute(
                        "UPDATE products SET needs_verification = 1, verification_note = ? WHERE id = ?",
                        (note, prod_id),
                    )
            if verify:
                stats["flagged"] += 1

            var = db.execute(
                "SELECT id FROM product_variants WHERE product_id = ? AND size_name = ?", (prod_id, size)
            ).fetchone()
            if var is None:
                order = db.execute(
                    "SELECT COALESCE(MAX(sort_order), -1) + 1 FROM product_variants WHERE product_id = ?",
                    (prod_id,),
                ).fetchone()[0]
                db.execute(
                    "INSERT INTO product_variants (product_id, size_name, price, sort_order) VALUES (?, ?, ?, ?)",
                    (prod_id, size, price, order),
                )
                stats["variants"] += 1
            elif update_existing:
                db.execute("UPDATE product_variants SET price = ? WHERE id = ?", (price, var["id"]))
                stats["updated"] += 1
        db.execute("COMMIT")
    except Exception:
        db.execute("ROLLBACK")
        raise
    return stats


def import_csv_text(text, update_existing=True):
    reader = csv.DictReader(io.StringIO(text))
    required = {"category", "product", "size", "price"}
    headers = {(h or "").strip().lower() for h in (reader.fieldnames or [])}
    if not required.issubset(headers):
        raise ValueError("CSV must have the columns: category, product, size, price (optional: needs_verification, note).")
    rows = []
    for raw in reader:
        rows.append({(k or "").strip().lower(): v for k, v in raw.items()})
    if not rows:
        raise ValueError("The CSV file has no rows.")
    return import_rows(rows, update_existing)
