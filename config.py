"""Application configuration for ICE LAND Billing."""
import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("ICELAND_DB", os.path.join(BASE_DIR, "database.db"))


def _load_secret_key():
    """Use ICELAND_SECRET if set, otherwise create and reuse a local key file."""
    env = os.environ.get("ICELAND_SECRET")
    if env:
        return env
    path = os.path.join(BASE_DIR, ".secret_key")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            value = fh.read().strip()
            if value:
                return value
    value = secrets.token_hex(32)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(value)
    return value


SECRET_KEY = _load_secret_key()

# Default accounts created on first run. Both MUST change password at first login.
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"
DEFAULT_COUNTER_USERNAME = "counter"
DEFAULT_COUNTER_PASSWORD = "counter123"

MIN_PASSWORD_LENGTH = 6
MAX_QTY = 999
MAX_BILL_LINES = 100

SEED_CSV = os.path.join(BASE_DIR, "seed_data", "menu_seed.csv")
