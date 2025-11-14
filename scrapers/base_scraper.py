from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JobData:
    """Structured job data"""
    def __init__(
        self,
        title: str,
        url: str,
        description: str,
        location: Optional[str] = None,
        job_type: Optional[str] = None,
        salary_range: Optional[str] = None,
        requirements: Optional[str] = None,
        raw_data: Optional[Dict] = None
    ):
        self.title = title
        self.url = url
        self.description = description
        self.location = location
        self.job_type = job_type
        self.salary_range = salary_range
        self.requirements = requirements
        self.raw_data = raw_data or {}
        self.scraped_at = datetime.utcnow()


class BaseScraper(ABC):
    """Base class for all job scrapers"""
    
    def __init__(self, user_agent: str = None):
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": self.user_agent})
    
    @abstractmethod
    def scrape(self, url: str) -> List[JobData]:
        """
        Scrape jobs from a given URL
        Must be implemented by subclasses
        """
        pass
    
    def fetch_html(self, url: str, timeout: int = 30) -> Optional[str]:
        """Fetch HTML content from URL"""
        try:
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            return None
    
    def parse_html(self, html: str) -> BeautifulSoup:
        """Parse HTML content"""
        return BeautifulSoup(html, 'lxml')
    
    def get_selenium_driver(self, headless: bool = True) -> webdriver.Chrome:
        """Get Selenium WebDriver for JavaScript-heavy sites"""
        options = Options()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument(f'user-agent={self.user_agent}')
        
        return webdriver.Chrome(options=options)
    
    def extract_job_listings(self, soup: BeautifulSoup, selectors: Dict[str, str]) -> List[Dict]:
        """
        Generic method to extract job listings using CSS selectors
        
        Args:
            soup: BeautifulSoup object
            selectors: Dictionary of CSS selectors for different fields
        """
        jobs = []
        job_elements = soup.select(selectors.get('job_container', 'div.job'))
        
        for job_elem in job_elements:
            try:
                job_data = {}
                
                # Extract each field using provided selectors
                for field, selector in selectors.items():
                    if field == 'job_container':
                        continue
                    
                    element = job_elem.select_one(selector)
                    if element:
                        if field == 'url' and element.get('href'):
                            job_data[field] = element['href']
                        else:
                            job_data[field] = element.get_text(strip=True)
                
                if job_data.get('title') and job_data.get('url'):
                    jobs.append(job_data)
            except Exception as e:
                logger.warning(f"Error parsing job element: {str(e)}")
                continue
        
        return jobs
    
    def is_student_friendly(self, job_title: str, description: str) -> bool:
        """
        Check if job is suitable for students/fresh graduates
        """
        student_keywords = [
            'entry level', 'entry-level', 'junior', 'graduate', 'new grad',
            'fresh graduate', 'recent graduate', 'internship', 'trainee',
            '0-1 year', '0-2 years', 'no experience'
        ]
        
        text = (job_title + ' ' + description).lower()
        
        # Check for student-friendly keywords
        has_student_keywords = any(keyword in text for keyword in student_keywords)
        
        # Check for senior requirements (exclude these)
        senior_keywords = [
            'senior', '5+ years', '3+ years', 'lead', 'principal', 
            'architect', 'director', 'manager'
        ]
        has_senior_keywords = any(keyword in text for keyword in senior_keywords)
        
        return has_student_keywords or not has_senior_keywords


class GeneralScraper(BaseScraper):
    """General purpose scraper for career pages"""
    
    def scrape(self, url: str) -> List[JobData]:
        """Scrape jobs using general pattern matching"""
        html = self.fetch_html(url)
        if not html:
            return []
        
        soup = self.parse_html(html)
        jobs = []
        
        # Try common job posting patterns
        selectors_list = [
            {
                'job_container': 'div.job-posting, div.job-item, div.position, li.job',
                'title': 'h3, h2, .job-title, .position-title',
                'url': 'a',
                'location': '.location, .job-location',
                'description': '.description, .job-description'
            },
            {
                'job_container': 'tr.job, tr.position',
                'title': 'td.title, td:first-child',
                'url': 'a',
                'location': 'td.location, td:nth-child(2)',
            }
        ]
        
        for selectors in selectors_list:
            raw_jobs = self.extract_job_listings(soup, selectors)
            
            for raw_job in raw_jobs:
                try:
                    # Ensure absolute URL
                    job_url = raw_job.get('url', '')
                    if job_url.startswith('/'):
                        from urllib.parse import urljoin
                        job_url = urljoin(url, job_url)
                    
                    jobs.append(JobData(
                        title=raw_job.get('title', ''),
                        url=job_url,
                        description=raw_job.get('description', ''),
                        location=raw_job.get('location'),
                        raw_data=raw_job
                    ))
                except Exception as e:
                    logger.warning(f"Error creating JobData: {str(e)}")
                    continue
        
        logger.info(f"Scraped {len(jobs)} jobs from {url}")
        return jobs


class GreenhouseScraper(BaseScraper):
    """Scraper for Greenhouse.io powered career pages"""
    
    def scrape(self, url: str) -> List[JobData]:
        """Scrape Greenhouse career page"""
        html = self.fetch_html(url)
        if not html:
            return []
        
        soup = self.parse_html(html)
        jobs = []
        
        # Greenhouse-specific selectors
        job_elements = soup.select('div.opening')
        
        for job_elem in job_elements:
            try:
                title_elem = job_elem.select_one('a')
                location_elem = job_elem.select_one('.location')
                
                if title_elem:
                    job_url = title_elem.get('href', '')
                    if job_url.startswith('/'):
                        from urllib.parse import urljoin
                        job_url = urljoin(url, job_url)
                    
                    jobs.append(JobData(
                        title=title_elem.get_text(strip=True),
                        url=job_url,
                        description='',  # Need to fetch individual job page
                        location=location_elem.get_text(strip=True) if location_elem else None
                    ))
            except Exception as e:
                logger.warning(f"Error parsing Greenhouse job: {str(e)}")
                continue
        
        logger.info(f"Scraped {len(jobs)} jobs from Greenhouse page")
        return jobs


class LeverScraper(BaseScraper):
    """Scraper for Lever.co powered career pages"""
    
    def scrape(self, url: str) -> List[JobData]:
        """Scrape Lever career page"""
        # Lever often uses API endpoints
        api_url = url.rstrip('/') + '/postings'
        
        try:
            response = self.session.get(api_url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return self._parse_lever_api(data)
        except:
            pass
        
        # Fallback to HTML scraping
        html = self.fetch_html(url)
        if not html:
            return []
        
        soup = self.parse_html(html)
        jobs = []
        
        job_elements = soup.select('div.posting')
        
        for job_elem in job_elements:
            try:
                title_elem = job_elem.select_one('h5, a.posting-title')
                location_elem = job_elem.select_one('.location, .posting-categories span')
                
                if title_elem:
                    job_url = title_elem.get('href', '') if title_elem.name == 'a' else ''
                    if not job_url:
                        link = job_elem.select_one('a')
                        job_url = link.get('href', '') if link else ''
                    
                    if job_url and job_url.startswith('/'):
                        from urllib.parse import urljoin
                        job_url = urljoin(url, job_url)
                    
                    jobs.append(JobData(
                        title=title_elem.get_text(strip=True),
                        url=job_url,
                        description='',
                        location=location_elem.get_text(strip=True) if location_elem else None
                    ))
            except Exception as e:
                logger.warning(f"Error parsing Lever job: {str(e)}")
                continue
        
        logger.info(f"Scraped {len(jobs)} jobs from Lever page")
        return jobs
    
    def _parse_lever_api(self, data: List[Dict]) -> List[JobData]:
        """Parse Lever API response"""
        jobs = []
        for item in data:
            try:
                jobs.append(JobData(
                    title=item.get('text', ''),
                    url=item.get('hostedUrl', ''),
                    description=item.get('description', ''),
                    location=', '.join(item.get('categories', {}).get('location', [])),
                    job_type=', '.join(item.get('categories', {}).get('commitment', [])),
                    raw_data=item
                ))
            except Exception as e:
                logger.warning(f"Error parsing Lever API item: {str(e)}")
                continue
        return jobs

