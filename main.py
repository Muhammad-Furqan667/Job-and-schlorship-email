# main.py
import argparse
import logging
import sys
import time
import schedule
from src.digest import build_digest
from src.emailer import send_digest
from config import SCHEDULE_TIME, SCHEDULE_DAYS


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("digest.log", encoding="utf-8"),
        ],
    )


def run_pipeline():
    logger = logging.getLogger("main")
    logger.info("Running digest pipeline...")
    html = build_digest()
    if html:
        success = send_digest(html)
        if success:
            logger.info("Pipeline complete — email delivered.")
        else:
            logger.error("Pipeline complete — email delivery failed.")
    else:
        logger.error("Digest build failed — nothing sent.")


def main():
    setup_logging()
    logger = logging.getLogger("main")

    parser = argparse.ArgumentParser(description="Daily Career & Scholarship Email Digest")
    parser.add_argument("--now", action="store_true", help="Send digest immediately")
    parser.add_argument("--schedule", action="store_true", help=f"Schedule digest at {SCHEDULE_TIME} on configured days")
    args = parser.parse_args()

    if args.now:
        run_pipeline()

    elif args.schedule:
        days_str = ", ".join(SCHEDULE_DAYS)
        logger.info(f"Scheduler started — digest will send on [{days_str}] at {SCHEDULE_TIME}")
        
        for day in SCHEDULE_DAYS:
            day_clean = day.strip().lower()
            if day_clean == "monday":
                schedule.every().monday.at(SCHEDULE_TIME).do(run_pipeline)
            elif day_clean == "tuesday":
                schedule.every().tuesday.at(SCHEDULE_TIME).do(run_pipeline)
            elif day_clean == "wednesday":
                schedule.every().wednesday.at(SCHEDULE_TIME).do(run_pipeline)
            elif day_clean == "thursday":
                schedule.every().thursday.at(SCHEDULE_TIME).do(run_pipeline)
            elif day_clean == "friday":
                schedule.every().friday.at(SCHEDULE_TIME).do(run_pipeline)
            elif day_clean == "saturday":
                schedule.every().saturday.at(SCHEDULE_TIME).do(run_pipeline)
            elif day_clean == "sunday":
                schedule.every().sunday.at(SCHEDULE_TIME).do(run_pipeline)
            else:
                logger.warning(f"Unknown schedule day configured: '{day}'")

        while True:
            schedule.run_pending()
            time.sleep(60)


    else:
        parser.print_help()


if __name__ == "__main__":
    main()
