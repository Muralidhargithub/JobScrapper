from typing import List, Optional
import logging
from datetime import datetime
from sqlalchemy.orm import Session

from scrapers.base_scraper import BaseScraper, GeneralScraper, GreenhouseScraper, LeverScraper, JobData
from database import Company, Job, SessionLocal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScraperManager:
    """Manages job scraping from multiple companies"""
    
    def __init__(self):
        self.scrapers = {
            'general': GeneralScraper(),
            'greenhouse': GreenhouseScraper(),
            'lever': LeverScraper(),
        }
    
    def get_scraper(self, scraper_type: str) -> BaseScraper:
        """Get appropriate scraper based on type"""
        return self.scrapers.get(scraper_type, self.scrapers['general'])
    
    def scrape_company(self, company: Company, db: Session) -> int:
        """
        Scrape jobs from a single company
        Returns number of new jobs found
        """
        logger.info(f"Scraping {company.name} - {company.career_page_url}")
        
        scraper = self.get_scraper(company.scraper_type)
        
        try:
            job_data_list = scraper.scrape(company.career_page_url)
            new_jobs_count = 0
            
            for job_data in job_data_list:
                # Check if job already exists
                existing_job = db.query(Job).filter(Job.url == job_data.url).first()
                
                if not existing_job:
                    # Create new job
                    job = Job(
                        company_id=company.id,
                        title=job_data.title,
                        description=job_data.description,
                        url=job_data.url,
                        location=job_data.location,
                        job_type=job_data.job_type,
                        salary_range=job_data.salary_range,
                        requirements=job_data.requirements,
                        raw_data=job_data.raw_data,
                        scraped_at=job_data.scraped_at,
                        is_active=True
                    )
                    
                    # Check if student-friendly
                    if scraper.is_student_friendly(job_data.title, job_data.description):
                        job.accepts_fresh_graduates = True
                    
                    db.add(job)
                    new_jobs_count += 1
                else:
                    # Update existing job
                    existing_job.is_active = True
                    existing_job.scraped_at = datetime.utcnow()
            
            # Update company last scraped time
            company.last_scraped = datetime.utcnow()
            
            db.commit()
            logger.info(f"Found {new_jobs_count} new jobs from {company.name}")
            
            return new_jobs_count
            
        except Exception as e:
            logger.error(f"Error scraping {company.name}: {str(e)}")
            db.rollback()
            return 0
    
    def scrape_all_companies(self, limit: Optional[int] = None) -> dict:
        """
        Scrape all active companies
        Returns summary statistics
        """
        db = SessionLocal()
        
        try:
            query = db.query(Company).filter(Company.is_active == True)
            
            if limit:
                query = query.limit(limit)
            
            companies = query.all()
            
            total_new_jobs = 0
            companies_scraped = 0
            errors = 0
            
            for company in companies:
                try:
                    new_jobs = self.scrape_company(company, db)
                    total_new_jobs += new_jobs
                    companies_scraped += 1
                except Exception as e:
                    logger.error(f"Failed to scrape {company.name}: {str(e)}")
                    errors += 1
            
            summary = {
                'companies_scraped': companies_scraped,
                'total_new_jobs': total_new_jobs,
                'errors': errors,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            logger.info(f"Scraping complete: {summary}")
            return summary
            
        finally:
            db.close()
    
    def add_company(
        self, 
        name: str, 
        career_page_url: str, 
        scraper_type: str = 'general'
    ) -> Optional[Company]:
        """Add a new company to scrape"""
        db = SessionLocal()
        
        try:
            # Check if company already exists
            existing = db.query(Company).filter(
                Company.career_page_url == career_page_url
            ).first()
            
            if existing:
                logger.warning(f"Company with URL {career_page_url} already exists")
                return existing
            
            company = Company(
                name=name,
                career_page_url=career_page_url,
                scraper_type=scraper_type,
                is_active=True
            )
            
            db.add(company)
            db.commit()
            db.refresh(company)
            
            logger.info(f"Added company: {name}")
            return company
            
        except Exception as e:
            logger.error(f"Error adding company: {str(e)}")
            db.rollback()
            return None
        finally:
            db.close()

