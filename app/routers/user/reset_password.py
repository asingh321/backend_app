# routers/auth.py
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.auth import get_password_hash
from app.db.database import get_db
from app.db.models.user_model import User
from app.db.schemas.user_schema import ResetPasswordRequest
from app.utils.user_messages import *
from fastapi.responses import JSONResponse

router = APIRouter(
    prefix="/user",
    tags=["User"]
)

@router.post("/reset-password")
async def reset_password(
    data: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(User.email == data.email).first()

        if not user:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": USER_NOT_FOUND.format(data.email)}
            )

        if not user.otp_code:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"status_code": 400, "message": OTP_EXPIRED}
            )

        if user.otp_code != data.otp:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"status_code": 400, "message": INVALID_OTP}
            )

        if user.otp_expiry is None or datetime.utcnow() > user.otp_expiry:
            user.otp_code = None
            user.otp_expiry = None
            db.commit()
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"status_code": 400, "message": OTP_EXPIRED}
            )

        # ✅ Hash and update password
        hashed_password = get_password_hash(data.password)
        user.password_hash = hashed_password   # ensure this matches your User model field
        user.is_verified = True
        user.otp_code = None
        user.otp_expiry = None
        db.commit()
        db.refresh(user)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": PASSWORD_UPDATE}
        )

    except Exception as e:
        import traceback
        print("❌ Exception in reset_password:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
