import stripe
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session, joinedload
from app.db.database import SessionLocal
from app.db.models.user_membership_model import UserMembership
from app.db.models.membership_model import Membership
from app.db.models.user_model import User
from app.db.models.stripe_customer_model import StripeCustomer
from datetime import datetime
from calendar import monthrange
from app.config.config import STRIPE_SECRET_KEY
from app.db.models.transaction_model import Transaction

stripe.api_key = STRIPE_SECRET_KEY


# def calculate_prorated_fee(price, start_date, today):
#     days_in_month = monthrange(today.year, today.month)[1]
#     remaining_days = (today.replace(day=days_in_month) - today).days + 1
#     daily_rate = price / days_in_month
#     prorated = round(daily_rate * remaining_days, 2)
#     return prorated


# def process_memberships():
#     db: Session = SessionLocal()
#     today = datetime.utcnow()

#     memberships = (
#         db.query(UserMembership)
#         .join(User, User.id == UserMembership.user_id)
#         .filter(User.bank_verified == True)
#         .options(joinedload(UserMembership.membership))
#         .all()
#     )

#     for m in memberships:
#         if today > m.end_date:
#             # --- Calculate cycle
#             last_day = monthrange(today.year, today.month)[1]
#             new_start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
#             new_end = today.replace(day=last_day, hour=23, minute=59, second=59)

#             # --- Get price
#             full_price = m.price_at_join
#             charge_amount = full_price

#             # --- If it's first renewal and not full month → prorate
#             if m.start_date.day > 1 and m.end_date < today:
#                 charge_amount = calculate_prorated_fee(full_price, m.start_date, today)

#             # --- Get Stripe customer + payment method
#             stripe_customer = (
#                 db.query(StripeCustomer)
#                 .filter_by(user_id=m.user_id)
#                 .first()
#             )

#             if stripe_customer and stripe_customer.default_payment_method:
#                 # Create payment intent
#                 intent = stripe.PaymentIntent.create(
#                     amount=int(charge_amount * 100),  # in cents/paise
#                     currency="usd",
#                     customer=stripe_customer.stripe_customer_id,
#                     payment_method=stripe_customer.default_payment_method,
#                     off_session=True,
#                     confirm=True,
#                 )
#                 print(f"Charged {charge_amount} for user {m.user_id}: {intent.id}")

#             # --- Move cycle forward
#             m.start_date = new_start
#             m.end_date = new_end

#     db.commit()
#     db.close()




def process_memberships():
    db: Session = SessionLocal()
    today = datetime.utcnow()

    memberships = (
        db.query(UserMembership)
        .join(User, User.id == UserMembership.user_id)
        .filter(User.bank_verified == True)
        .options(joinedload(UserMembership.membership))
        .all()
    )

    for m in memberships:
        membership = m.membership
        if not membership:
            continue

        if today > m.end_date:
            # --- Move membership to new cycle ---
            last_day = monthrange(today.year, today.month)[1]
            new_start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            new_end = today.replace(day=last_day, hour=23, minute=59, second=59)
            m.start_date = new_start
            m.end_date = new_end

            # --- Calculate prorated fee if joined mid-month ---
            days_in_month = last_day
            days_remaining = (new_end - today).days + 1
            full_price = membership.membership_price
            prorated_price = round((days_remaining / days_in_month) * full_price, 2)

            # First month → prorated
            if m.first_billing_done is False:  
                charge_amount = prorated_price
                m.first_billing_done = True
            else:
                charge_amount = full_price

            # --- Create charge in Stripe ---
            try:
                stripe.PaymentIntent.create(
                    amount=int(charge_amount * 100),  # cents
                    currency="usd",
                    customer=m.user.stripe_customer_id,
                    payment_method=m.user.stripe_payment_method_id,
                    off_session=True,
                    confirm=True,
                )

                payment_status = True
            except Exception as e:
                print(f"Stripe error for user {m.user_id}: {e}")
                payment_status = False

            # --- Save in Transaction table ---
            transaction = Transaction(
                booking_id=None,  # because this is subscription, not booking
                user_id=m.user_id,
                description=f"Monthly charge for {membership.membership_type} ${charge_amount} date {today.date()}",
                amount=charge_amount,
                currency="usd",
                payment_attempted=payment_status,
            )
            db.add(transaction)

    db.commit()
    db.close()
