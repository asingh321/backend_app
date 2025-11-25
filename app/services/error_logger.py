# app/services/error_logger.py
from sqlalchemy.orm import Session
from app.db.models.error_log_model import ErrorLog

def log_error(db: Session, error_type: str, message: str, log_message: str, path: str, method: str):
    """Save error log in DB"""
    error_entry = ErrorLog(
        error_type=error_type,
        message=message,
        log_message=log_message,
        path=path,
        method=method,
    )
    db.add(error_entry)
    db.commit()
    db.refresh(error_entry)
    return error_entry
