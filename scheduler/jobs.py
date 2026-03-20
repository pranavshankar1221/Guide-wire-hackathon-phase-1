from apscheduler.schedulers.background import BackgroundScheduler
from services.insurance_engine import check_triggers

def start_scheduler():
    scheduler = BackgroundScheduler()
    # Runs the check every 5 seconds for rapid hackathon demo feedback
    scheduler.add_job(func=check_triggers, trigger="interval", seconds=5)
    scheduler.start()
