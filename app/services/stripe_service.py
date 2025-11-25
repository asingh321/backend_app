import stripe
from app.config.config import STRIPE_SECRET_KEY
# Set Stripe API Key (use env variable for security)
stripe.api_key = STRIPE_SECRET_KEY

def create_stripe_customer(email: str, name: str, phone: str = None) -> str:
    """
    Create a customer on Stripe and return the customer ID.
    """
    customer = stripe.Customer.create(
        email=email,
        name=name,
        phone=phone,
    )
    return customer["id"]


def create_setup_intent(customer_id: str):
    return stripe.SetupIntent.create(
        customer=customer_id,
        payment_method_types=["card"],
        usage="off_session"
    )
