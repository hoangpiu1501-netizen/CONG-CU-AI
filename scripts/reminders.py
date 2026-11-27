"""Run hourly with cron / Task Scheduler. Re-running a day is idempotent."""
import os
from app.db import Database
from app.workflow import run_reminders
if __name__=='__main__':
    print(run_reminders(Database(os.getenv('APP_DB','runtime/vanthu.sqlite3'))))
