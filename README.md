# ICE LAND – Food Billing & Receipt Printing

A small, local point-of-sale app: Flask + SQLite + plain HTML/CSS/JS. Runs on Windows in the browser.

## Install and run (Windows)

1. Install **Python 3.10 or newer** from python.org (tick *Add Python to PATH*).
2. Double-click **`run.bat`**. The first run creates a private environment and installs Flask and Waitress; later runs start instantly.
3. The browser opens at <http://127.0.0.1:5000>.

Manual alternative:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## First login

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Billing counter | `counter` | `counter123` |

Both accounts are forced to choose a new password at first login. Admin can add more counter users, reset passwords and disable accounts under **Users**.

## IMPORTANT: verify the menu first

The two ICE LAND menu images were **not available** when this was built, so the starting menu contains only the 16 categories and the sample items given in the project brief (burgers, fries, ABC/Apple juice, Chicken Tikka pizza, Mango shake/ice cream). **Every seeded item is flagged "Verify".**

To load the full menu, either:

* **Admin → Menu → Import CSV** with a file in this format (then review items marked *Verify*), or
* add items one by one under **Admin → Menu → + Add item**.

CSV columns: `category, product, size, price, needs_verification, note`
(blank size = single price "Regular"; blank price = unclear, item is flagged and **cannot be billed** until Admin sets a price). See `seed_data/menu_seed.csv`.
You can also import from the command line: `python seed.py my_menu.csv`.

## Daily use

**Counter:** sign in → tap a category (or search) → tap an item (choose a size if asked) → adjust quantities with + / − → **Generate Bill** → **Print Receipt** → **New Customer**.
Generating a bill saves it immediately; if printing fails the bill is safe and can be reprinted from **My bills**.

**Admin:** Dashboard (today/week/month sales, daily/weekly/monthly summary), Menu, Categories, Bills (search by number, filter by date, view, reprint), Users, Settings.

## Printing

Printing uses the browser's print dialog, so any printer installed in Windows works.

1. Admin → **Settings** → choose paper width: **58 mm**, **80 mm** or **A4**, and edit receipt text.
2. In the print dialog choose your thermal printer, set **Margins: None** and turn **Headers and footers off**.
3. Tip for a one-click experience: start Chrome/Edge with `--kiosk-printing` and set the thermal printer as the Windows default; the receipt then prints without the dialog. Enable "Open print dialog automatically" in Settings to print right after Generate Bill.

Only the receipt is printed (it is rendered in its own hidden page, never the billing screen). Direct ESC/POS printing can be added later by reading the same bill data.

## Rules enforced by the server

* Prices are always read from the database; the browser sends only item ids and quantities.
* Bills are saved in a single transaction; a repeat click or retry with the same token returns the same bill (no duplicates).
* Bill items store name, size and unit price snapshots, so old receipts never change when prices change.
* Inactive items/categories, unpriced items, zero/negative/over-limit quantities and empty bills are rejected.
* Items already used on a bill are deactivated instead of deleted.
* Role checks on every admin route, CSRF tokens on every POST, hashed passwords.
* Discount is off by default (enable in Settings). No tax or service charge is added.

## Tests

```
pip install pytest   # optional
python -m unittest discover -s tests -v
```

Covers login, role restrictions, menu edits, price history, totals, duplicates, receipts for 58/80/A4, history/reprint and daily sales.

## Backups

All data lives in `database.db` next to the app (plus `.secret_key`). Copy `database.db` regularly to back up.

## Layout

```
app.py  config.py  db.py  security.py  seed.py  menu_import.py  run.bat  requirements.txt
models/  user.py product.py bill.py settings.py
routes/  auth.py admin.py billing.py
templates/  static/{css,js}  seed_data/menu_seed.csv  tests/
```
