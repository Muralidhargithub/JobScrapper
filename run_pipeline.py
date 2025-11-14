#!/usr/bin/env python3
"""
Manual script to run the complete pipeline:
1. Scrape jobs from all companies
2. Match jobs to students
3. Send notifications

Usage:
    python run_pipeline.py                    # Run full pipeline
    python run_pipeline.py --scrape-only      # Only scrape
    python run_pipeline.py --match-only       # Only match
    python run_pipeline.py --notify-only      # Only notify
"""

import argparse
import sys
from database import init_db
from scrapers.scraper_manager import ScraperManager
from ai_matcher import AIJobMatcher
from notifications import NotificationService


def main():
    parser = argparse.ArgumentParser(description='Run job scraper pipeline')
    parser.add_argument('--scrape-only', action='store_true', help='Only run scraping')
    parser.add_argument('--match-only', action='store_true', help='Only run matching')
    parser.add_argument('--notify-only', action='store_true', help='Only send notifications')
    parser.add_argument('--limit', type=int, help='Limit number of companies to scrape')
    
    args = parser.parse_args()
    
    # Initialize database
    init_db()
    
    # Initialize services
    scraper_manager = ScraperManager()
    ai_matcher = AIJobMatcher()
    notification_service = NotificationService()
    
    print("=" * 60)
    print("🎯 HIDDEN JOB BOARD SCRAPER PIPELINE")
    print("=" * 60)
    print()
    
    try:
        # Run scraping
        if not args.match_only and not args.notify_only:
            print("📡 STEP 1: Scraping jobs from company career pages...")
            print("-" * 60)
            summary = scraper_manager.scrape_all_companies(limit=args.limit)
            print(f"\n✅ Scraping Complete!")
            print(f"   Companies scraped: {summary['companies_scraped']}")
            print(f"   New jobs found: {summary['total_new_jobs']}")
            print(f"   Errors: {summary['errors']}")
            print()
        
        if args.scrape_only:
            return
        
        # Run matching
        if not args.notify_only:
            print("🤖 STEP 2: AI-powered job matching...")
            print("-" * 60)
            summary = ai_matcher.match_all_students()
            print(f"\n✅ Matching Complete!")
            print(f"   Students processed: {summary['students_processed']}")
            print(f"   Total matches: {summary['total_matches']}")
            print()
        
        if args.match_only:
            return
        
        # Send notifications
        if not args.scrape_only:
            print("📧 STEP 3: Sending notifications...")
            print("-" * 60)
            summary = notification_service.send_daily_notifications()
            print(f"\n✅ Notifications Complete!")
            print(f"   Students notified: {summary['students_notified']}")
            print(f"   Emails sent: {summary['emails_sent']}")
            print(f"   WhatsApps sent: {summary['whatsapps_sent']}")
            print()
        
        print("=" * 60)
        print("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

