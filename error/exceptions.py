# app/exceptions.py
from fastapi import status

class AppException(Exception):
    """Base application exception with DB logging support"""

    def __init__(self, message: str, status_code: int = status.HTTP_400_BAD_REQUEST, log_message: str = None):
        self.message = message                # user-facing message
        self.status_code = status_code
        self.log_message = log_message or message  # stored in DB


class NotFoundException(AppException):
    """Resource not found exception"""

    def __init__(self, detail: str = "Resource not found", log_message: str = None):
        super().__init__(
            message=detail,
            status_code=status.HTTP_404_NOT_FOUND,
            log_message=log_message or detail,
        )

