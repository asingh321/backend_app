from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.user_model import User
from app.db.models.location_model import Location
from app.db.models.membership_model import Membership
from app.db.schemas.user_schema import UserResponse
from app.db.schemas.location_schemas import LocationOut
from app.db.schemas.membership_schemas import MembershipOut
from fastapi.responses import JSONResponse
import traceback

router = APIRouter(prefix="/user", tags=["User"])

# @router.get("/{user_id}")
# def get_user(user_id: int, db: Session = Depends(get_db)):
#     try:
#         user = db.query(User).filter(User.id == user_id).first()

#         if not user:
#             return JSONResponse(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 content={
#                     "status_code": 404,
#                     "message": "User not found",
#                     "user": None
#                 }
#             )

#         location = db.query(Location).filter(Location.id == user.location_id).first()
#         membership = db.query(Membership).filter(Membership.id == user.memberships_id).first()

#         user_response = UserResponse(
#             **user.__dict__,
#             user_dict = user.__dict__.copy()

#             # Convert dob to string if exists
#             if user_dict.get("dob") and hasattr(user_dict["dob"], "strftime"):
#                 user_dict["dob"] = user_dict["dob"].strftime("%Y-%m-%d")

#             user_response = UserResponse(
#                 **user_dict,
#                 location=LocationOut.from_orm(location) if location else None,
#                 membership=MembershipOut.from_orm(membership) if membership else None,
#             )
#         )

#         return JSONResponse(
#             status_code=status.HTTP_200_OK,
#             content={
#                 "status_code": 200,
#                 "message": "✅ User retrieved successfully",
#                 "user": user_response.dict()
#             }
#         )

#     except Exception as e:
#         print("❌ Exception in get_user:", str(e))
#         print(traceback.format_exc())
#         return JSONResponse(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             content={
#                 "status_code": 500,
#                 "message": "Internal Server Error",
#                 "error": str(e)
#             }
#         )


@router.get("/{user_id}")
def get_user_by_id(user_id: int, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={
                    "status_code": 404,
                    "message": "User not found",
                    "user": None
                }
            )

        location = db.query(Location).filter(Location.id == user.location_id).first()
        membership = db.query(Membership).filter(Membership.id == user.memberships_id).first()

        # ✅ Copy dict safely
        user_dict = user.__dict__.copy()

        # ✅ Convert dob to string if exists
        if user_dict.get("dob") and hasattr(user_dict["dob"], "strftime"):
            user_dict["dob"] = user_dict["dob"].strftime("%Y-%m-%d")

        # ✅ Build response schema
        user_response = UserResponse(
            **user_dict,
            location=LocationOut.from_orm(location) if location else None,
            membership=MembershipOut.from_orm(membership) if membership else None,
        )

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "✅ User retrieved successfully",
                "user": user_response.dict()
            }
        )

    except Exception as e:
        print("❌ Exception in get_user:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
