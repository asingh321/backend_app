# app/models/error_log.py
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.db.database import Base

class ErrorLog(Base):
    __tablename__ = "error_logs"

    id = Column(Integer, primary_key=True, index=True)
    error_type = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)         # user-friendly message
    log_message = Column(Text, nullable=True)      # detailed internal message
    path = Column(String(200), nullable=True)      # request path
    method = Column(String(20), nullable=True)     # GET/POST etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
