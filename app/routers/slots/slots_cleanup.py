from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.db.database import get_db
from app.db.models.slot_model import Slot
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/slots", tags=["Slots"])

@router.delete("/slot-cleanup", status_code=status.HTTP_200_OK)
def delete_old_unbooked_slots(days: int = 30, db: Session = Depends(get_db)):
    """
    Deletes all slots older than N days (default 30)
    where is_booked = False.
    """
    try:
        cutoff_date = datetime.now().date() - timedelta(days=days)

        # Count slots before deleting
        old_slots = db.query(Slot).filter(
            Slot.date < cutoff_date,
            Slot.is_booked == False
        )
        count = old_slots.count()

        # Delete them
        old_slots.delete(synchronize_session=False)
        db.commit()

        return JSONResponse(
            status_code=200,
            content={
                "message": f"Deleted {count} unbooked slots older than {days} days.",
            },
        )

    except Exception as e:
        db.rollback()
        return JSONResponse(
            status_code=500,
            content={"message": "Internal Server Error", "error": str(e)},
        )
