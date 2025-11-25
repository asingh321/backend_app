import stripe
from app.db.database import SessionLocal
from app.db.models.transaction_model import Transaction
from app.config.config import STRIPE_SECRET_KEY
from app.services.stripe_service import create_stripe_customer
from app.db.models.stripe_customer_model import StripeCustomer 

stripe.api_key = STRIPE_SECRET_KEY

def auto_charge_due_users():
    db = SessionLocal()
    try:
        print("Running auto_charge_due_users...")

        due_transactions = db.query(Transaction).filter(Transaction.payment_attempted == False).all()
        print("Found", len(due_transactions), "due transactions")

        for txn in due_transactions:
            user = txn.user     
            print(user.id)  

            stripe_user = db.query(StripeCustomer).filter(StripeCustomer.user_id == user.id).first()

            if not stripe_user:
                print(f"User {user.email} does not have a Stripe customer yet.")
                continue
            else:
                print(f"Stripe Customer ID: {stripe_user.stripe_customer_id}")   
                
                try:
                    # Charge via Stripe
                    intent = stripe.PaymentIntent.create(
                        amount=int(txn.amount * 100),
                        currency=stripe_user.currency or "usd",
                        customer=stripe_user.stripe_customer_id,
                        payment_method=stripe_user.payment_method,
                        off_session=True,
                        confirm=True
                    )

                    txn.status = "paid"
                    txn.payment_attempted = True
                    txn.stripe_payment_intent_id = intent.id
                    db.commit()
                    print(f"✅ Successfully charged {user.email}")

                except stripe.error.CardError as e:
                    txn.status = "failed"
                    txn.payment_attempted = True
                    db.commit()
                    print(f"❌ Card error for {user.email}: {e.user_message}")

                except stripe.error.InvalidRequestError as e:
                    txn.status = "failed"
                    txn.payment_attempted = True
                    db.commit()
                    print(f"❌ Invalid Stripe request for {user.email}: {e.user_message}")

                except Exception as e:
                    txn.status = "failed"
                    txn.payment_attempted = True
                    db.commit()
                    print(f"❌ Unknown error for {user.email}: {e}")


    finally:
        db.close()
