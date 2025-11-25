from app.db.models.user_model import User
from app.db.database import SessionLocal
from app.routers.user.auth import get_password_hash
from datetime import datetime, timezone
from sqlalchemy.orm import Session

db = SessionLocal()

def create_default_employee():
    db: Session = SessionLocal()
    try:
        # Check if any employee exists

        employee_exists = db.query(User).filter().first()
        if employee_exists.email == User.email:
            print("Employee already exists. Skipping seeding.")
            return

        # Create default employee/admin
        default_employee = User(
            first_name="Admin",
            last_name="User",
            email="admin@wellness.com",
            phone="9999999999",
            user_status="employee",
            password_hash=get_password_hash("Admin@123"),  # default password
            is_verified=True,
            is_active=True,
            is_deleted=False,
            trial_start_date=datetime.now(timezone.utc),
            trial_end_date=None,
            about="Default admin user",
            bank_verified=True
        )
        db.add(default_employee)
        db.commit()
        print("Default employee/admin created successfully!")

    finally:
        db.close()

if __name__ == "__main__":
    create_default_employee()