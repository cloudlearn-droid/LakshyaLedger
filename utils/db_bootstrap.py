import os
import shutil
from utils.path_helper import resource_path

APP_NAME = "LakshyaLedger"


def get_persistent_db_path():
    appdata = os.environ.get("APPDATA")
    app_dir = os.path.join(appdata, APP_NAME)
    os.makedirs(app_dir, exist_ok=True)
    return os.path.join(app_dir, "expense.db")


def ensure_db_exists():
    persistent_db = get_persistent_db_path()

    if not os.path.exists(persistent_db):
        bundled_db = resource_path("data/expense.db")
        shutil.copy2(bundled_db, persistent_db)

    return persistent_db
