# # models.py
# from datetime import datetime
# from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Enum
# from sqlalchemy.orm import relationship
# from sqlalchemy.sql import func
# # from db import Base
# import enum
# import pytz

# def utc_now():
#     return datetime.now(pytz.utc)

# class TaskStatus(str, enum.Enum):
#     pending = "pending"
#     in_progress = "in_progress"
#     completed = "completed"
#     scheduled = "scheduled"
#     cancelled = "cancelled"

# class User(Base):
#     __tablename__ = "users"
#     id = Column(Integer, primary_key=True, index=True)
#     name = Column(String(500), nullable=False)
#     email = Column(String(100), nullable=False)
#     phone = Column(String(15), nullable=True)
#     role = Column(String(30), default="user")  # 'user' or 'tl' or 'admin'

# class Task(Base):
#     __tablename__ = "task"

#     id = Column(Integer, primary_key=True, index=True)
#     title = Column(String(255), nullable=False)
#     description = Column(Text)
#     created_by_id = Column(Integer, ForeignKey("users.id"))
#     assigned_to_id = Column(Integer, ForeignKey("users.id"))
#     status = Column(String(50), default="pending")
#     created_at = Column(DateTime(timezone=True), default=utc_now)
#     due_at = Column(DateTime, nullable=True)
#     estimated_hours = Column(Integer, nullable=True)

#     created_by = relationship("User", foreign_keys=[created_by_id], backref="created_tasks")
#     assigned_to = relationship("User", foreign_keys=[assigned_to_id], backref="assigned_tasks")

# class NotificationLog(Base):
#     __tablename__ = "notification_logs"
#     id = Column(Integer, primary_key=True, index=True)
#     to = Column(String(300), nullable=False)
#     channel = Column(String(300), nullable=False)  # email, sms
#     subject = Column(String(500), nullable=True)
#     body = Column(Text, nullable=True)
#     timestamp = Column(DateTime(timezone=True), server_default=func.now())

