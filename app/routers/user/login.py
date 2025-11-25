# from fastapi import APIRouter, Depends, status
# from sqlalchemy.orm import Session
# from fastapi.responses import JSONResponse
# from app.db.database import get_db
# from app.db.models.user_model import User
# from app.db.models.location_model import Location
# from app.db.models.membership_model import Membership
# from app.db.schemas.user_schema import LoginRequest, TokenResponse, UserResponse
# from app.db.schemas.location_schemas import LocationOut
# from app.db.schemas.membership_schemas import MembershipOut
# from app.core.auth import verify_password, create_access_token, create_refresh_token
# from app.utils.user_messages import *
# import traceback

# router = APIRouter(
#     prefix="/user",
#     tags=["User"]
# )

# @router.post("/login", response_model=TokenResponse)
# def login_user(request: LoginRequest, db: Session = Depends(get_db)):
#     try:
#         # 1️⃣ Get the user
#         user = db.query(User).filter(User.email == request.email).first()

#         if not user:
#             return JSONResponse(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 content={"status_code": 404, "message": USER_NOT_FOUND.format(request.email)}
#             )

#         if not verify_password(request.password, user.password_hash):
#             return JSONResponse(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 content={"status_code": 400, "message": INVALID_PASSWORD}
#             )

#         if not user.is_verified:
#             return JSONResponse(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 content={"status_code": 403, "message": USER_NOT_VERIFIED}
#             )

#         # 2️⃣ Get related data
#         location = db.query(Location).filter(Location.id == user.location_id).first()
#         membership = db.query(Membership).filter(Membership.id == user.memberships_id).first()

#         # 3️⃣ Create tokens
#         access_token = create_access_token(data={"sub": str(user.id)})
#         refresh_token = create_refresh_token(data={"sub": str(user.id)})

#         # 4️⃣ Build response
#         user_dict = user.__dict__.copy()
#         if user_dict.get("dob") and hasattr(user_dict["dob"], "strftime"):
#             user_dict["dob"] = user_dict["dob"].strftime("%Y-%m-%d")

#         user_response = UserResponse(
#             **user_dict,
#             location=LocationOut.from_orm(location) if location else None,
#             membership=MembershipOut.from_orm(membership) if membership else None,
#         )

#         return {
#             "status_code": 200,
#             "message": USER_LOGIN_SUCCESS,
#             "access_token": access_token,
#             "refresh_token": refresh_token,
#             "token_type": "bearer",
#             "user": user_response.dict()
#         }

#     except Exception as e:
#         print("❌ Exception during login:", str(e))
#         print(traceback.format_exc())
#         return JSONResponse(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             content={
#                 "status_code": 500,
#                 "message": "Internal Server Error",
#                 "error": str(e)
#             }
#         )

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from app.db.database import get_db
from app.db.models.user_model import User
from app.db.models.location_model import Location
from app.db.models.membership_model import Membership
from app.db.schemas.user_schema import LoginRequest, TokenResponse, UserResponse
from app.db.schemas.location_schemas import LocationOut
from app.db.schemas.membership_schemas import MembershipOut
from app.core.auth import verify_password, create_access_token, create_refresh_token
from app.utils.user_messages import *
import traceback

router = APIRouter(prefix="/user", tags=["User"])


@router.post("/login", response_model=TokenResponse, summary="Login with email and password")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Login user using email and password.  
    Returns access_token, refresh_token, and user info including location and membership.
    """
    try:
        # 1️⃣ Fetch user
        user = db.query(User).filter(User.email == request.email).first()
        if not user:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": USER_NOT_FOUND.format(request.email)}
            )

        # 2️⃣ Verify password
        if not verify_password(request.password, user.password_hash):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"status_code": 400, "message": INVALID_PASSWORD}
            )

        # 3️⃣ Check verification
        if not user.is_verified:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"status_code": 403, "message": USER_NOT_VERIFIED}
            )

        # 4️⃣ Fetch related data
        location = db.query(Location).filter(Location.id == user.location_id).first()
        membership = db.query(Membership).filter(Membership.id == user.memberships_id).first()

        # 5️⃣ Create tokens
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        # 6️⃣ Prepare user response
        user_dict = user.__dict__.copy()
        if user_dict.get("dob") and hasattr(user_dict["dob"], "strftime"):
            user_dict["dob"] = user_dict["dob"].strftime("%Y-%m-%d")

        user_response = UserResponse(
            **user_dict,
            location=LocationOut.from_orm(location) if location else None,
            membership=MembershipOut.from_orm(membership) if membership else None
        )

        # 7️⃣ Return JSON
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": USER_LOGIN_SUCCESS,
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "user": user_response.dict()
            }
        )

    except Exception as e:
        print("❌ Exception during login:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
