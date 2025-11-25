from fastapi import APIRouter, Depends, status, Form, UploadFile, File
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models.user_model import User
from app.db.schemas.user_schema import UserUpdate
from fastapi.responses import JSONResponse
from datetime import datetime
from app.utils.save_profile_image import save_profile_image
from fastapi.encoders import jsonable_encoder
import traceback


router = APIRouter(prefix="/user", tags=["User"])

# @router.put("/{user_id}")
# def update_user(user_id: int, user: UserUpdate, db: Session = Depends(get_db)):
#     try:
#         existing_user = db.query(User).filter(User.id == user_id).first()
#         if not existing_user:
#             return JSONResponse(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 content={                
#                     "message": "User not found",
#                     "data": None
#                 }
#             )
        

#         for field, value in user.dict(exclude_unset=True).items():
#             if field == "dob" and value:  # ✅ Special handling
#                 try:
#                     # Support both formats: "YYYY-MM-DD" and "YYYY/MM/DD"
#                     if "/" in value:
#                         value = datetime.strptime(value, "%Y/%m/%d").date()
#                     else:
#                         value = datetime.strptime(value, "%Y-%m-%d").date()
#                 except ValueError:
#                     return JSONResponse(
#                         status_code=status.HTTP_400_BAD_REQUEST,
#                         content={
#                             "message": f"Invalid DOB format: {value}. Use YYYY-MM-DD or YYYY/MM/DD",
#                             "data": None
#                         }
#                     )
#             setattr(existing_user, field, value)

#         db.commit()
#         db.refresh(existing_user)

#         return JSONResponse(
#             status_code=status.HTTP_200_OK,
#             content={
#                 "status_code": 200,
#                 "message": "User updated successfully",
#                 "data": {
#                     "id": existing_user.id,
#                     "first_name": existing_user.first_name,
#                     "last_name": existing_user.last_name,
#                     "email": existing_user.email,
#                     "phone": existing_user.phone,
#                     "address": existing_user.address,
#                     "city": existing_user.city,
#                     "state": existing_user.state,
#                     "country": existing_user.country,
#                     "zip_code": existing_user.zip_code,
#                     "dob": existing_user.dob.strftime("%Y-%m-%d") if existing_user.dob else None,  # ✅ fix here

#                 }
#             }
#         )
#     except Exception as e:
#         import traceback
#         print("❌ Exception in update_user:", str(e))
#         print(traceback.format_exc())
#         return JSONResponse(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             content={
#                 "status_code": 500,
#                 "message": "Internal Server Error",
#                 "error": str(e)
#             }
#         )

@router.put("/{user_id}")
async def update_user(
    user_id: int,
    first_name: str = Form(None),
    last_name: str = Form(None),
    email: str = Form(None),
    phone: str = Form(None),
    password_hash: str = Form(None),
    about: str = Form(None),
    address: str = Form(None),
    city: str = Form(None),
    state: str = Form(None),
    location: str = Form(None),
    user_status: str = Form(None),
    dob: str = Form(None),
    image: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return JSONResponse(status_code=404, content={"detail": "User not found"})

        # Update normal fields
        for field, value in locals().items():
            if field in User.__table__.columns.keys() and value is not None and field != "dob":
                setattr(user, field, value)

        # Handle DOB separately
        if dob:
            try:
                if "/" in dob:
                    dob = datetime.strptime(dob, "%Y/%m/%d").date()
                else:
                    dob = datetime.strptime(dob, "%Y-%m-%d").date()
                user.dob = dob
            except ValueError:
                return JSONResponse(status_code=400, content={"detail": "Invalid DOB format"})

        # Save uploaded image (if any)
        if image:
            user.image_url = save_profile_image(image)


        db.commit()
        db.refresh(user)
        return {"message": "User updated successfully", "user": user}

    except Exception as e:
        print("❌ Exception in update_user:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
        )
