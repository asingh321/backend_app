import re
from fastapi.responses import JSONResponse


def validate_email_format(email: str):
    """Basic regex-based email format validator."""
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not re.match(pattern, email):
        return JSONResponse(status_code=400, content={"message": "Invalid email format."})
    return email


def validate_password_strength(password: str):
    """Password must be 8+ characters, with letters, numbers, and symbols."""
    if len(password) < 8:
        return JSONResponse(status_code=400, content={"message": "Password must be at least 8 characters."})
    if not re.search(r"[A-Z]", password):
        return JSONResponse(status_code=400, content={"message": "Password must contain an uppercase letter."})
    if not re.search(r"[a-z]", password):
        return JSONResponse(status_code=400, content={"message": "Password must contain a lowercase letter."})
    if not re.search(r"\d", password):
        return JSONResponse(status_code=400, content={"message": "Password must contain a digit."})
    if not re.search(r"[^\w\s]", password):
        return JSONResponse(status_code=400, content={"message": "Password must contain a special character."})
    return password


def validate_username(username: str):
    """Optional: Alphanumeric usernames with underscores, 3-30 characters."""
    if not re.match(r"^\w{3,30}$", username):
        return JSONResponse(status_code=400, content={"message": "Invalid username."})
    return username
