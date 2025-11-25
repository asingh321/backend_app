from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import stripe
import logging

from app.config.config import STRIPE_SECRET_KEY
from app.db.database import get_db
from app.db.models.user_model import User
from app.db.models.stripe_customer_model import StripeCustomer
from app.services.stripe_service import create_stripe_customer, create_setup_intent

# Set Stripe API Key (use env variable for security)
stripe.api_key = STRIPE_SECRET_KEY

router = APIRouter(
    prefix="/payment",
    tags=["Payment"]
)

# Configure logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


@router.post("/add-card")
def add_card(user_id: int, db: Session = Depends(get_db)):
    """
    Create a Stripe SetupIntent for the user to add a card.
    Returns JSONResponse with client_secret for frontend.
    """
    try:
        # ✅ Fetch user
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"status_code": 404, "message": "User not found"}
            )
        
        if not user.is_verified:
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"status_code": 403, "message": "User must verify OTP first"}
            )

        # ✅ Check if Stripe customer exists
        stripe_customer = db.query(StripeCustomer).filter_by(user_id=user.id).first()
        if not stripe_customer:
            # Create Stripe customer if not already created
            stripe_customer_id = create_stripe_customer(
                email=user.email,
                name=f"{user.first_name} {user.last_name}",
                phone=user.phone
            )
            stripe_customer = StripeCustomer(
                user_id=user.id,
                stripe_customer_id=stripe_customer_id
            )
            db.add(stripe_customer)
            db.commit()
            db.refresh(stripe_customer)

        # ✅ Create SetupIntent
        setup_intent = create_setup_intent(stripe_customer.stripe_customer_id)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status_code": 200,
                "message": "SetupIntent created. Use client_secret on frontend.",
                "client_secret": setup_intent.get("client_secret")
            }
        )

    except Exception as e:
        # log error with full traceback
        logger.exception("Error while creating SetupIntent")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "status_code": 500,
                "message": "Internal server error",
                "error": str(e)
            }
        )
