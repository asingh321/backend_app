# routers/auth.py
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from datetime import datetime
from fastapi.responses import JSONResponse

from app.db.database import get_db
from app.db.models.user_model import User
from app.db.schemas.user_schema import OTPVerifyRequest
from app.utils.user_messages import *

router = APIRouter(
    prefix="/user",
    tags=["User"]
)

@router.post("/verify-otp")
async def verify_otp(data: OTPVerifyRequest, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.email == data.email).first()

        if not user:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": USER_NOT_FOUND.format(data.email),
                    "data": None
                }
            )

        if not user.otp_code:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "status_code": 400,
                    "message": OTP_EXPIRED,
                    "data": None
                }
            )

        if user.otp_code != data.otp:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "status_code": 400,
                    "message": INVALID_OTP,
                    "data": None
                }
            )

        if user.otp_expiry is None or datetime.utcnow() > user.otp_expiry:
            user.otp_code = None
            user.otp_expiry = None
            db.commit()
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "status_code": 400,
                    "message": OTP_EXPIRED,
                    "data": None
                }
            )

        # ✅ OTP is valid
        user.is_verified = True
        user.otp_code = None
        user.otp_expiry = None
        db.commit()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": USER_VERIFICATION_SUCCESS,
                "data": {"user_id": user.id, "email": user.email}
            }
        )

    except Exception as e:
        import traceback
        print("❌ Exception in verify_otp:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
