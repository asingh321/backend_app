from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

# import jobs
from app.jobs.subscription import process_memberships
from app.jobs.reports import send_monthly_reports
from app.jobs.cleanup import cleanup_old_logs
from app.routers.slots.slot_generator import generate_all_slots
from app.jobs.reminder_job import check_upcoming_bookings
from app.jobs.auto_charge_due import auto_charge_due_users
from app.routers.slots.slots_cleanup import delete_old_unbooked_slots as slot_cleanup

def start_scheduler():
    tz = pytz.timezone("Asia/Kolkata")
    scheduler = BackgroundScheduler(timezone=tz)

    # 1. Service Slots - After 7th day of week
    scheduler.add_job(generate_all_slots,
                      CronTrigger(day=7, hour=0, minute=0, timezone=tz),
                      id="slots_generator",
                      replace_existing=True)
    

    # 2. subscription  - # Run every 5 minutes
    scheduler.add_job(process_memberships,
                      CronTrigger(day="last", minute=5, timezone=tz),
                      id="subscription_job",
                      replace_existing=True)
    
    # 3. Auto charge User Due - # Run every 10 minutes
    scheduler.add_job(auto_charge_due_users,
                      CronTrigger(day="last", minute=10, timezone=tz),
                      id="slots_generator",
                      replace_existing=True)
    
    # 4. Old Slot Clean-up(after 30 days old which is_booked = Flase) 
    # Run after 1st day of month at 00:10
    scheduler.add_job(slot_cleanup,
                      CronTrigger(day=1, hour=0, minute=10, timezone=tz),
                      id="slot_cleanup",
                      replace_existing=True)


    
#----------------------- Not Working Yet -------------------------------
    
     # reports - 1st day of every month 0:05
    scheduler.add_job(check_upcoming_bookings,
                     CronTrigger(day=1, hour=0, minute=5, timezone=tz),
                      id="Check Upcoming Bookings",
                      replace_existing=True)

    # reports - 1st day of every month 09:00
    scheduler.add_job(send_monthly_reports,
                      CronTrigger(day=1, hour=9, minute=0, timezone=tz),
                      id="report_job",
                      replace_existing=True)

    # cleanup - every Sunday at 2:30 AM
    scheduler.add_job(cleanup_old_logs,
                      CronTrigger(day_of_week="sun", hour=2, minute=30, timezone=tz),
                      id="cleanup_job",
                      replace_existing=True)

    scheduler.start()
    print("✅ Scheduler started with jobs:", scheduler.get_jobs())
    return scheduler
