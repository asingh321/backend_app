from fastapi import APIRouter, Depends, status, File, UploadFile, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import traceback
from fastapi.encoders import jsonable_encoder

from app.db.database import get_db
from app.db.models.user_model import User
from app.db.schemas.employee_schemas import EmployeeUpdate
from datetime import datetime, date

from app.utils.save_profile_image import save_profile_image


router = APIRouter(prefix="/employees", tags=["Employees"])

# @router.put("/{emp_id}")
# def update_employee(emp_id: int, emp: EmployeeUpdate, image: UploadFile = File(None), db: Session = Depends(get_db) ):
#     try:
#         print(f"🔄 Updating employee with ID: {emp_id}" )
#         print(f"📦 Received data: {emp.dict()}")
#         existing = db.query(User).filter(User.id == emp_id, User.user_status == "employee").first()
#         if not existing:
#             return JSONResponse(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 content={"status_code": 404, "message": "Employee not found"}
#             )

#         # 📅 Parse DOB if provided
#         dob_value = None
#         if emp.dob:
#             if isinstance(emp.dob, str):
#                 dob_value = datetime.strptime(emp.dob, "%Y-%m-%d").date()
#             elif isinstance(emp.dob, date):
#                 dob_value = emp.dob

#         for field, value in emp.dict(exclude_unset=True).items():
#             setattr(existing, field, value)
#         if dob_value:
#             existing.dob = dob_value  # ✅ ensure correct type
#         # Handle image
#         if image:
#             existing.image_url = save_profile_image(image)

#         db.commit()
#         db.refresh(existing)

#         return JSONResponse(
#             status_code=status.HTTP_200_OK,
#             content={"status_code": 200, "message": "Employee updated successfully",  "employee": jsonable_encoder(existing)}
#         )

#     except Exception as e:
#         print("❌ Exception in update_employee:", str(e))
#         print(traceback.format_exc())
#         return JSONResponse(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             content={"status_code": 500, "message": "Internal Server Error", "error": str(e)}
#         )



@router.put("/{emp_id}")
def update_employee(
    emp_id: int,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    address: str = Form(...),
    city: str = Form(...),
    state: str = Form(...),
    dob: str = Form(...),
    about: str = Form(...),
    user_status: str = Form(...),
    image: UploadFile = File(...),  # ⚠ declare image here
    db: Session = Depends(get_db)
):
    try:
        existing = db.query(User).filter(User.id == emp_id, User.user_status == "employee").first()
        if not existing:
            return JSONResponse(status_code=404, content={"status_code": 404, "message": "Employee not found"})

        # Parse DOB
        if dob:
            existing.dob = datetime.strptime(dob, "%Y/%m/%d").date()

        # Update other fields
        existing.first_name = first_name
        existing.last_name = last_name
        existing.email = email
        existing.phone = phone
        existing.address = address
        existing.city = city
        existing.state = state
        existing.about = about
        existing.user_status = user_status

        # Save uploaded image (if any)
        if image:
            existing.image_url = save_profile_image(image)

        db.commit()
        db.refresh(existing)

        return JSONResponse(
            status_code=200,
            content={"status_code": 200, "message": "Employee updated successfully", "employee": jsonable_encoder(existing)}
        )

    except Exception as e:
        print("❌ Exception:", str(e))
        return JSONResponse(status_code=500, content={"status_code": 500, "message": "Internal Server Error", "error": str(e)})
