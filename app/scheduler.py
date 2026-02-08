from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

def start_scheduler():

    # IMPORT INSIDE FUNCTION (fix circular import)
    from app.fetcher import fetch_news, cleanup_old_news

    scheduler.add_job(fetch_news, "interval", minutes=10)
    scheduler.add_job(cleanup_old_news, "interval", hours=24)

    scheduler.start()

    print("✅ Scheduler running")
