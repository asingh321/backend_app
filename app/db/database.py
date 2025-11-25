
from sqlalchemy import create_engine, Column, DateTime, Boolean, func
from sqlalchemy.ext.declarative import declarative_base, declared_attr
from sqlalchemy.orm import sessionmaker

# 1. Custom base
class CustomBase:
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower() + "s"

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

# 2. Declare Base
Base = declarative_base(cls=CustomBase)

# 3. Import all models after Base is defined
from app.db.models import *

# 4. Database URL
DATABASE_URL = "sqlite:///./test.db"  # Example

# 5. Create engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# 6. Session maker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 7. Create tables (after all models are imported)
Base.metadata.create_all(bind=engine)

# 8. Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
