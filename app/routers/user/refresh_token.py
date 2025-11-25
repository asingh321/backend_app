from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.auth import decode_refresh_token, create_access_token

router = APIRouter(prefix="/user", tags=["User"])

class RefreshTokenRequest(BaseModel):
    refresh_token: str

@router.post("/refresh")
def refresh_token(req: RefreshTokenRequest):
    payload = decode_refresh_token(req.refresh_token)
    if not payload:
        raise HTTPException(status_code=401, detail="Refresh token expired or invalid")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid refresh token payload")

    # Create new access token
    new_access_token = create_access_token({"sub": user_id})
    return {"access_token": new_access_token, "token_type": "bearer"}
