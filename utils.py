# utils.py
from datetime import datetime, timedelta, timezone

def utcnow():
    return datetime.now(timezone.utc)

def add_hours(dt, hours: int):
    return dt + timedelta(hours=hours)
