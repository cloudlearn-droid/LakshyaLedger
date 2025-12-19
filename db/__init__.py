from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from utils.path_helper import resource_path

# -------------------------------------------------
# Database path (PyInstaller safe)
# -------------------------------------------------

from utils.db_bootstrap import ensure_db_exists

DB_PATH = ensure_db_exists()

DATABASE_URL = f"sqlite:///{DB_PATH}"

# -------------------------------------------------
# SQLAlchemy setup
# -------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()

# -------------------------------------------------
# Public helper
# -------------------------------------------------


def get_session():
    return SessionLocal()
