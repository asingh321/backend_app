from logging.config import fileConfig
import os, sys 
from sqlalchemy import engine_from_config, pool
from alembic import context


# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
# Alembic Config
config = context.config

# Logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Import Base + all models
from db.database import Base
from db.models import (
    user_model,
    membership_model,
    membership_pricing_model,
    slot_model,
    guest_model,
    coupon_model,
    booking_model,
    holiday_model,
    payment_model,
    service_model,
    error_log_model,
    location_model,
    transaction_model,
    device_token_model,
    location_room_model,
    location_time_model,
)
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
