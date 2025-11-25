
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from app.db.models.transaction_model import Transaction
from app.db.models.service_model import Service
from datetime import datetime
import traceback

def create_transaction(
    db: Session,
    booking_id: int,
    user_id: int,
    amount: float,
    service_id: int,
    currency: str = "$"
):
    try:
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Fetch service name
        service = db.query(Service).filter(Service.id == service_id).first()
        service_name = service.name if service else "Unknown Service"

        new_transaction = Transaction(
            booking_id=booking_id,
            user_id=user_id,
            amount=amount,
            description=f"Payment of {currency}{amount:.2f} for {service_name} on {created_at}"
        )
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)

        return JSONResponse(
            status_code=201,
            content={
                "status_code": 201,
                "message": "Transaction created successfully",
                "transaction": {
                    "id": new_transaction.id,
                    "booking_id": new_transaction.booking_id,
                    "user_id": new_transaction.user_id,
                    "amount": new_transaction.amount,
                    "description": new_transaction.description,
                }
            }
        )

    except Exception as e:
        db.rollback()
        print("❌ Exception in create_transaction:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={
                "status_code": 500,
                "message": "Failed to create transaction",
                "error": str(e)
            }
        )
