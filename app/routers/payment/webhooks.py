from fastapi import Request, APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from app.config.config import STRIPE_WEBHOOK_SECRET
from app.db.database import get_db
from app.db.models.user_model import User
from app.db.models.stripe_customer_model import StripeCustomer
import stripe

router = APIRouter(prefix="/payment", tags=["Payment"])


@router.post("/webhook")
async def webhook(request: Request, db: Session = Depends(get_db)):
    try:
        payload = await request.body()
        sig_header = request.headers.get("stripe-signature")

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, STRIPE_WEBHOOK_SECRET
            )
        except Exception as e:
            return JSONResponse(
                status_code=400,
                content={"status_code": 400, "message": f"Webhook signature verification failed: {str(e)}"}
            )

        # ✅ Handle SetupIntent success
        if event["type"] == "setup_intent.succeeded":
            setup_intent = event["data"]["object"]
            customer_id = setup_intent["customer"]
            payment_method_id = setup_intent["payment_method"]

            # Find Stripe customer
            stripe_customer = db.query(StripeCustomer).filter_by(
                stripe_customer_id=customer_id
            ).first()

            if stripe_customer:
                # Save payment method
                stripe_customer.default_payment_method = payment_method_id
                db.commit()

                # Update User info
                user = db.query(User).filter_by(id=stripe_customer.user_id).first()
                if user:
                    user.bank_verified = True
                    db.commit()

        return JSONResponse(
            status_code=200,
            content={"status_code": 200, "message": "Webhook processed successfully"}
        )

    except Exception as e:
        import traceback
        print("❌ Exception in Stripe webhook:", str(e))
        print(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"status_code": 500, "message": "Internal server error", "error": str(e)}
        )
