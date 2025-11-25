import os, uuid
from fastapi import UploadFile

def save_profile_image(image: UploadFile, upload_dir: str = "static/profile") -> str:
    """
    Save uploaded profile image and return the relative URL.
    """
    if not image:
        return None

    os.makedirs(upload_dir, exist_ok=True)

    ext = os.path.splitext(image.filename)[1]
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(upload_dir, filename)

    with open(filepath, "wb") as buffer:
        buffer.write(image.file.read())

    return f"/{upload_dir}/{filename}"
