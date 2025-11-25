from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
import stripe
from pydantic import BaseModel

from app.db.database import get_db
from app.db.models.stripe_customer_model import StripeCustomer
from app.db.models.user_model import User

router = APIRouter(prefix="/payment", tags=["Payment"])


# Request schema
class ConfirmCardRequest(BaseModel):
    user_id: int
    payment_method_id: str


@router.post("/confirm-card")
async def confirm_card(
    payload: ConfirmCardRequest,
    db: Session = Depends(get_db),
):
    try:
        user_id = payload.user_id
        payment_method_id = payload.payment_method_id

        # Fetch stripe customer from DB
        stripe_customer = db.query(StripeCustomer).filter_by(user_id=user_id).first()
        if not stripe_customer:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "Stripe customer not found"}
            )

        # Attach the payment method to the Stripe customer
        stripe.PaymentMethod.attach(
            payment_method_id,
            customer=stripe_customer.stripe_customer_id,
        )

        # Set it as default
        stripe.Customer.modify(
            stripe_customer.stripe_customer_id,
            invoice_settings={"default_payment_method": payment_method_id},
        )

        # Save in DB
        stripe_customer.default_payment_method = payment_method_id
        db.commit()

        # Mark user as verified
        user = db.query(User).filter_by(id=user_id).first()
        if user:
            user.bank_verified = True
            db.commit()

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status_code": 200, "message": "✅ Card linked successfully"}
        )

    except stripe.error.StripeError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"status_code": 400, "message": f"Stripe error: {str(e)}"}
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"status_code": 500, "message": f"Internal error: {str(e)}"}
        )
