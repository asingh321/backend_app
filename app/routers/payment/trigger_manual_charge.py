from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from app.jobs.auto_charge_due import auto_charge_due_users


router = APIRouter(prefix="/payment", tags=["Payment"])

@router.post("/manual-charge")
def trigger_manual_charge():
    auto_charge_due_users()
    return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "Manual charge process started"}
    )
