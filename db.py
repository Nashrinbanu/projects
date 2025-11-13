# db.py
from sqlalchemy import create_engine, MetaData, Table
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

# --- DB CREDENTIALS ---
DB_USER = "shenll"
DB_PASSWORD = "Admin@123"
DB_HOST = "65.1.209.1"
DB_PORT = "3306"
DB_NAME = "development"

# --- SQLAlchemy CONNECTION URL ---
DATABASE_URL = f"mysql+mysqlconnector://shenll:Admin%40123@65.1.209.1:3306/development"

# --- SQLAlchemy ENGINE ---
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# --- SESSION FACTORY ---
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# --- METADATA for reflection ---
metadata = MetaData()
metadata.reflect(bind=engine)

# --- DEPENDENCY for FastAPI ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- DYNAMIC TABLE ACCESS ---
def get_table(table_name):
    """Fetch a specific table dynamically from the database."""
    if table_name not in metadata.tables:
        metadata.reflect(bind=engine, only=[table_name])
    return Table(table_name, metadata, autoload_with=engine)
