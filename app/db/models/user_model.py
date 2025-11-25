from sqlalchemy import Column, ForeignKey, Integer, String, Boolean, DateTime, Date, func
from app.db.database import Base
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property



class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    dob = Column(Date, nullable=True)
    gender = Column(String, nullable=True)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, unique=True, index=True, nullable=False)
    address = Column(String(250), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    zip_code = Column(String(20), nullable=True)
    image_url = Column(String, nullable=True)

    memberships_id = Column(Integer, ForeignKey("memberships.id"), nullable=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=True)

    user_status = Column(String, default='user') # user / employee / frontdesk / superadmin
    
    password_hash = Column(String, nullable=False)
    is_verified = Column(Boolean, default=False)
    otp_code = Column(String(6), nullable=True)
    otp_expiry = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
    is_trial = Column(Boolean, default=False)
    trial_start_date = Column(DateTime, nullable=True)
    trial_end_date = Column(DateTime, nullable=True)
    about = Column(String, nullable=True)
    bank_verified = Column(Boolean, default=False)

    # Relationships
    bookings = relationship("Booking", back_populates="user", foreign_keys="Booking.user_id")         # customer bookings
    employee_bookings = relationship("Booking", back_populates="employee", foreign_keys="Booking.employee_id")  # staff bookings
    services = relationship("EmployeeService", back_populates="employee", cascade="all, delete-orphan")
    schedules = relationship("EmployeeSchedule", back_populates="employee", cascade="all, delete-orphan")
    user_memberships = relationship("UserMembership", back_populates="user")
    memberships = relationship("Membership", back_populates="users")
    location = relationship("Location", back_populates="users")
    transactions = relationship("Transaction", back_populates="user")
    ledger_entries = relationship("Payment", back_populates="user")
    device_tokens = relationship("DeviceToken", back_populates="user", cascade="all, delete-orphan")
    stripe_customer = relationship("StripeCustomer", back_populates="user")

    @hybrid_property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @full_name.expression
    def full_name(cls):
        return func.concat(cls.first_name, " ", cls.last_name)


    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, full_name={self.full_name})>"

