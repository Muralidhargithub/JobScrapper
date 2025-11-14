from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
import logging
from datetime import datetime

from scrapers.scraper_manager import ScraperManager
from ai_matcher import AIJobMatcher
from notifications import NotificationService
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JobScraperScheduler:
    """Scheduler for automated job scraping, matching, and notifications"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.scraper_manager = ScraperManager()
        self.ai_matcher = AIJobMatcher()
        self.notification_service = NotificationService()
    
    def scrape_jobs_task(self):
        """Task: Scrape jobs from all companies"""
        logger.info("Starting scheduled job scraping...")
        try:
            summary = self.scraper_manager.scrape_all_companies()
            logger.info(f"Scraping completed: {summary}")
            return summary
        except Exception as e:
            logger.error(f"Error in scraping task: {str(e)}")
            return None
    
    def match_jobs_task(self):
        """Task: Match jobs to students using AI"""
        logger.info("Starting AI job matching...")
        try:
            summary = self.ai_matcher.match_all_students()
            logger.info(f"Matching completed: {summary}")
            return summary
        except Exception as e:
            logger.error(f"Error in matching task: {str(e)}")
            return None
    
    def send_notifications_task(self):
        """Task: Send notifications to students"""
        logger.info("Starting daily notifications...")
        try:
            summary = self.notification_service.send_daily_notifications()
            logger.info(f"Notifications completed: {summary}")
            return summary
        except Exception as e:
            logger.error(f"Error in notifications task: {str(e)}")
            return None
    
    def daily_pipeline(self):
        """
        Complete daily pipeline:
        1. Scrape jobs
        2. Match to students
        3. Send notifications
        """
        logger.info("=" * 50)
        logger.info("Starting daily job scraper pipeline")
        logger.info(f"Timestamp: {datetime.utcnow().isoformat()}")
        logger.info("=" * 50)
        
        # Step 1: Scrape
        scraping_summary = self.scrape_jobs_task()
        
        # Step 2: Match
        matching_summary = self.match_jobs_task()
        
        # Step 3: Notify
        notification_summary = self.send_notifications_task()
        
        logger.info("=" * 50)
        logger.info("Daily pipeline completed")
        logger.info(f"Scraping: {scraping_summary}")
        logger.info(f"Matching: {matching_summary}")
        logger.info(f"Notifications: {notification_summary}")
        logger.info("=" * 50)
    
    def start(self):
        """Start the scheduler with configured jobs"""
        
        # Schedule daily pipeline
        # Run every day at 8:00 AM
        self.scheduler.add_job(
            self.daily_pipeline,
            trigger=CronTrigger(hour=8, minute=0),
            id='daily_pipeline',
            name='Daily Job Scraping Pipeline',
            replace_existing=True
        )
        
        # Alternative: Run every N hours (for testing/development)
        # self.scheduler.add_job(
        #     self.daily_pipeline,
        #     trigger=IntervalTrigger(hours=settings.scraping_interval_hours),
        #     id='interval_pipeline',
        #     name='Interval Job Pipeline',
        #     replace_existing=True
        # )
        
        self.scheduler.start()
        logger.info("Scheduler started successfully")
        logger.info(f"Next run scheduled for: {self.scheduler.get_jobs()[0].next_run_time}")
    
    def stop(self):
        """Stop the scheduler"""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")
    
    def run_now(self):
        """Manually trigger the pipeline immediately"""
        logger.info("Manually triggering pipeline...")
        self.daily_pipeline()


# Global scheduler instance
scheduler = JobScraperScheduler()

