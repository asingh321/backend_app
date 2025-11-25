# routers/auth.py (or routers/forgot_password.py)
import random # For randint
from datetime import datetime, timedelta
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

# Import from your project structure
from app.db.database import get_db
from app.db.models.user_model import User
from app.db.schemas.user_schema import MessageResponse, ForgotPasswordRequest # Assuming you have ForgotPasswordRequest
from app.services.email_services import send_email
from app.utils.user_messages import *

router = APIRouter(
    prefix="/user",
    tags=["User"]
)

# You might have ForgotPasswordRequest in schemas/user.py like this:
# class ForgotPasswordRequest(BaseModel):
#     email: EmailStr

@router.post("/forget-password", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def forgot_password(
    request: ForgotPasswordRequest, # Use a Pydantic model for input validation
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    
):
    try:
        user = db.query(User).filter(User.email == request.email).first()

        if not user:
            # For security reasons, it's often better to return a generic message
            # to avoid revealing if an email exists in the system.
            print(f"User with email {request.email} not found for forgot password request.")
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"message": USER_NOT_FOUND.format(request.email)}
            )            # Alternatively, you could raise 404 if exposing user existence is acceptable
            # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


        # Generate a new 6-digit OTP
        otp_code = str(random.randint(100000, 999999))
        otp_expiry = datetime.utcnow() + timedelta(minutes=10) # OTP valid for 10 minutes

        # Store OTP and its expiry in the user record
        user.otp_code = otp_code
        user.otp_expiry = otp_expiry
        user.is_verified = False  # Ensure user is not verified until OTP is used
        db.commit()
        db.refresh(user) # Refresh to ensure the DB state is synced

        # Send the OTP via email
        # background_tasks.add_task(send_otp_email, user.email, otp_code)

        return JSONResponse(status_code = status.HTTP_200_OK, content={"message": PASSWORD_RESET_OTP_SENT})
    except Exception as e:
        print(f"Error processing forgot password request: {e}")
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"message": ERROR.format(request.email)})  
    

def send_otp_email(to_email: str, otp: str):
    subject = "Your OTP Verification Code"
    context = {"otp": otp}
    send_email(subject, to_email, "otp_email.html", context)