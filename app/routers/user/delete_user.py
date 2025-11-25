from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from app.db.database import get_db
from app.db.models.user_model import User
import traceback

router = APIRouter(prefix="/user", tags=["User"])

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    try:
        existing_user = db.query(User).filter(User.id == user_id).first()

        if not existing_user:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "User not found"}
            )

        db.delete(existing_user)
        db.commit()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "User deleted successfully"}
        )

    except Exception as e:
        print("❌ Exception in delete_user:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal Server Error",
                "error": str(e)
            }
        )
