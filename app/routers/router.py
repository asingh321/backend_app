from fastapi import APIRouter

from app.routers.services import *
from app.routers.membership import *
from app.routers.location import *
from app.routers.location_time import *
from app.routers.location_room import *
from app.routers.slots import *
from app.routers.membership_pricing import *
from app.routers.employee import *
from app.routers.device import *
from app.routers.notification import *
from app.routers.payment import *
from app.routers.user import *
from app.routers.employee_schedule import * 
from app.routers.booking import *
from app.routers.frontdesk import *
from app.routers.holiday import *


api_router = APIRouter(prefix="/wellness_api")


# ============================================================================
#  Authentication & User Management
# ============================================================================
# Core authentication endpoints (Register, Login, Token, Password Reset)
api_router.include_router(register_user.router)
api_router.include_router(login.router)
api_router.include_router(refresh_token.router)
api_router.include_router(verify_otp.router)
api_router.include_router(forgot_password.router)
api_router.include_router(reset_password.router)

# User profile management and statistics
api_router.include_router(user_stats.router)
api_router.include_router(get_user_list.router)
api_router.include_router(get_user_by_id.router)
api_router.include_router(update_user.router)
api_router.include_router(delete_user.router)


# ============================================================================
#  Service & Membership Management
# ============================================================================
# Service catalog management
api_router.include_router(create_service.router)      # Create new Services
api_router.include_router(get_all_service.router)     # List all services (mobile optimized)
api_router.include_router(get_service_web.router)     # List services (web optimized)
api_router.include_router(get_service_by_id.router)   # Get service details
api_router.include_router(update_service.router)      # Update service details
api_router.include_router(delete_service.router)      # Delete service

# Membership plans
api_router.include_router(create_membership.router)
api_router.include_router(get_all_memberships.router)
api_router.include_router(get_membership_by_id.router)
api_router.include_router(update_membership.router)
api_router.include_router(delete_membership.router)

# Membership pricing configuration
api_router.include_router(create_membership_pricing.router)
api_router.include_router(get_all_membership_pricing.router)
api_router.include_router(get_membership_pricing_by_id.router)
api_router.include_router(update_membership_pricing.router)
api_router.include_router(delete_membership_pricing.router)


# ============================================================================
#  Location & Facility Management
# ============================================================================
# Physical locations
api_router.include_router(create_location.router)
api_router.include_router(get_locations.router)
api_router.include_router(get_location_by_id.router)
api_router.include_router(update_location.router)
api_router.include_router(delete_locations.router)

# Rooms within locations
api_router.include_router(create_room.router)
api_router.include_router(get_rooms.router)
api_router.include_router(get_room_by_id.router)
api_router.include_router(update_room.router)
api_router.include_router(delete_room.router)
api_router.include_router(assign_room_to_service.router)
api_router.include_router(unassign_room_to_service.router)

# Operating hours (Location Time)
api_router.include_router(create_location_time.router)
api_router.include_router(get_all_location_times.router)
api_router.include_router(get_location_time_by_id.router)
api_router.include_router(update_location_time.router)
api_router.include_router(delete_location_time.router)


# ============================================================================
#  Employee Management
# ============================================================================
# Employee profiles
api_router.include_router(create_employee.router)
api_router.include_router(get_employee_by_id.router)
api_router.include_router(employee_list.router)
api_router.include_router(update_employee.router)
api_router.include_router(delete_employee.router)

# Employee work schedules
api_router.include_router(create_employee_schedule.router)
api_router.include_router(get_employee_schedule_by_id.router)
api_router.include_router(update_employee_schedule.router)
api_router.include_router(delete_employee_schedule.router)  


# ============================================================================
#  Booking & Slot Management
# ============================================================================
# Slot generation and management
api_router.include_router(slot_generator.router)
api_router.include_router(get_slots.router)
api_router.include_router(slots_cleanup.router) 
api_router.include_router(slot_debug.router)
api_router.include_router(debug_slot_report.router)

# Booking operations
api_router.include_router(create_booking.router)
api_router.include_router(get_bookings.router)
api_router.include_router(get_booking_by_id.router)
api_router.include_router(update_booking.router)
api_router.include_router(get_bookings_by_employee.router)
api_router.include_router(cancel_booking.router)
api_router.include_router(booking_stats.router)


# ============================================================================
#  Front Desk Operations
# ============================================================================
# Endpoints for the Front Desk dashboard
# api_router.include_router(get_frontdesk_bookings.router)  # Main booking list with search
api_router.include_router(booking_count_n_list.router)    # Today's summary & counts
api_router.include_router(mark_attendance.router)         # Mark customer attendance
api_router.include_router(date_summary.router)            # Detailed bookings for a specific date
api_router.include_router(monthly_summary.router)         # Monthly booking statistics (calendar view)


# ============================================================================
#  System & Utilities
# ============================================================================
# Notifications & Device Tokens
api_router.include_router(save_device_token.router)
api_router.include_router(promo_notifications.router)

# Payments
api_router.include_router(add_card.router)
api_router.include_router(confirm_card.router)
api_router.include_router(webhooks.router)
api_router.include_router(trigger_manual_charge.router)

# Holiday Management
api_router.include_router(create_holiday.router)
api_router.include_router(get_holiday_by_id.router)
api_router.include_router(get_all_holidays.router)
api_router.include_router(update_holiday.router)
api_router.include_router(delete_holiday.router)