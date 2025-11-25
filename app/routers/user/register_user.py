import random, traceback
from fastapi import APIRouter, Depends, status, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta
from sqlalchemy.exc import IntegrityError
from fastapi.encoders import jsonable_encoder
from app.db.models.membership_model import Membership
from app.db.models.user_membership_model import UserMembership
from calendar import monthrange
from fastapi.responses import JSONResponse


# Assuming these imports are correct based on your project structure
from app.db.database import get_db
from app.db.models.user_model import User
from app.db.schemas.user_schema import UserCreate
from app.core.auth import get_password_hash
from app.services.email_services import send_email
from app.utils.user_messages import *  

router = APIRouter(prefix="/user", tags=["User"])

# Helper to send OTP email
def send_otp_email_helper(to_email: str, otp: str):
    subject = "Your OTP Verification Code"
    context = {"otp": otp}
    try:
        send_email(subject, to_email, "otp_email.html", context)
    except Exception as e:
        print(f"Failed to send OTP email to {to_email}: {e}")

@router.post("/register")
async def register_app_user(
    user_data: UserCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    try:
        # Check if user already exists
        if db.query(User).filter(User.email == user_data.email).first():
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": EMAIL_ALREADY_REGISTERED}
            )

        if db.query(User).filter(User.phone == user_data.phone).first():
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": PHONE_ALREADY_REGISTERED}
            )

        # Hash password
        hashed_password = get_password_hash(user_data.password)

        # Generate OTP
        otp = str(random.randint(100000, 999999))
        otp_expiry = datetime.utcnow() + timedelta(minutes=10)

        # Parse DOB if provided
        dob_value = None
        if user_data.dob:
            if isinstance(user_data.dob, str):
                dob_value = datetime.strptime(user_data.dob, "%Y-%m-%d").date()
            elif isinstance(user_data.dob, date):
                dob_value = user_data.dob

        # Create user instance
        new_user = User(
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            dob=dob_value,
            gender=user_data.gender,
            address=user_data.address,
            city=user_data.city,
            state=user_data.state,
            country=user_data.country,
            zip_code=user_data.zip_code,
            email=user_data.email,
            phone=user_data.phone,
            password_hash=hashed_password,
            otp_code=otp,
            otp_expiry=otp_expiry,
            is_verified=False,
            is_deleted=False,
            memberships_id=user_data.memberships_id,
            location_id=user_data.locations_id
        )
        db.add(new_user)

        # Assign membership
        membership = db.query(Membership).filter(Membership.id == user_data.memberships_id).first()
        if not membership:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": "Invalid membership"}
            )

        if membership.membership_type != "guest":
            today = datetime.now()
            start_date = today.replace(hour=0, minute=0, second=0, microsecond=0) if today.day == 1 else today
            last_day = monthrange(today.year, today.month)[1]
            end_date = today.replace(day=last_day, hour=23, minute=59, second=59)

            user_membership = UserMembership(
                user=new_user,
                membership_id=membership.id,
                start_date=start_date,
                end_date=end_date,
                price_at_join=membership.membership_price,
                billing_cycle="monthly",
                is_active=True
            )
            db.add(user_membership)

        # Commit all changes
        db.commit()
        db.refresh(new_user)

        # Send OTP in background (optional)
        # background_tasks.add_task(send_otp_email_helper, new_user.email, otp)

        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={
                "message": USER_CREATED_SUCCESSFULLY,
                "user": jsonable_encoder(new_user)
            }
        )

    except IntegrityError as e:
        db.rollback()
        if "users.email" in str(e.orig):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": "Email already exists."}
            )
        elif "users.phone" in str(e.orig):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": "Phone number already exists."}
            )
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": "Database integrity error."}
        )

    except Exception as e:
        db.rollback()
        print("❌ Exception in register_user:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": "Internal Server Error", "error": str(e)}
        )
