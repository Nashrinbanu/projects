# test_connection.py
from db import engine

try:
    with engine.connect() as conn:
        result = conn.execute("SELECT DATABASE();")
        print("✅ Connected to:", result.fetchone())
except Exception as e:
    print("❌ Connection failed:", e)
