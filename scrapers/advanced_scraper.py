"""
Advanced Job Scraper using Playwright
Handles JavaScript-heavy sites and anti-bot protection
"""

import asyncio
import logging
from typing import List, Optional
from playwright.async_api import async_playwright, Browser, Page
from bs4 import BeautifulSoup
import time
import random

from scrapers.base_scraper import JobData

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PlaywrightScraper:
    """
    Advanced scraper using Playwright for JavaScript-heavy sites
    Much better than Selenium for modern websites
    """
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.browser: Optional[Browser] = None
        
    async def __aenter__(self):
        self.playwright = await async_playwright().start()
        # Use Firefox - less likely to be detected
        self.browser = await self.playwright.firefox.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
            ]
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            await self.browser.close()
        await self.playwright.stop()
    
    async def create_page(self) -> Page:
        """Create a new page with stealth settings"""
        context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        page = await context.new_page()
        
        # Add stealth JavaScript
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        return page
    
    async def scrape_linkedin_jobs(self, keywords: str = "software engineer", location: str = "United States") -> List[JobData]:
        """
        Scrape LinkedIn Jobs
        Keywords: job title or skills
        Location: location name
        """
        logger.info(f"Scraping LinkedIn for: {keywords} in {location}")
        
        page = await self.create_page()
        jobs = []
        
        try:
            # Format search URL
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={keywords.replace(' ', '%20')}&location={location.replace(' ', '%20')}&f_E=2,3"  # Entry level & Associate
            
            await page.goto(search_url, wait_until='domcontentloaded', timeout=30000)
            
            # Random delay to appear human
            await asyncio.sleep(random.uniform(2, 4))
            
            # Scroll to load more jobs
            for _ in range(3):
                await page.evaluate('window.scrollBy(0, 1000)')
                await asyncio.sleep(1)
            
            # Wait for job cards
            try:
                await page.wait_for_selector('.job-search-card', timeout=10000)
            except:
                logger.warning("No job cards found on LinkedIn")
                return []
            
            # Get page content
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Parse job cards
            job_cards = soup.find_all('div', class_='job-search-card') or soup.find_all('li', class_='jobs-search-results__list-item')
            
            for card in job_cards[:20]:  # Limit to 20 jobs
                try:
                    # Extract job info
                    title_elem = card.find('h3', class_='base-search-card__title') or card.find('a', class_='job-card-list__title')
                    company_elem = card.find('h4', class_='base-search-card__subtitle') or card.find('a', class_='job-card-container__company-name')
                    location_elem = card.find('span', class_='job-search-card__location')
                    link_elem = card.find('a', class_='base-card__full-link') or card.find('a')
                    
                    if title_elem and link_elem:
                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True) if company_elem else "Unknown"
                        location = location_elem.get_text(strip=True) if location_elem else "Not specified"
                        url = link_elem.get('href', '')
                        
                        # Clean URL
                        if url and '?' in url:
                            url = url.split('?')[0]
                        
                        jobs.append(JobData(
                            title=title,
                            url=url,
                            description=f"Position at {company}. Check LinkedIn for full details.",
                            location=location,
                            job_type="Full-time",
                            raw_data={'company': company, 'source': 'LinkedIn'}
                        ))
                        
                        logger.info(f"Found: {title} at {company}")
                        
                except Exception as e:
                    logger.warning(f"Error parsing job card: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error scraping LinkedIn: {str(e)}")
        
        finally:
            await page.close()
        
        logger.info(f"Scraped {len(jobs)} jobs from LinkedIn")
        return jobs
    
    async def scrape_indeed_jobs(self, keywords: str = "software engineer", location: str = "United States") -> List[JobData]:
        """
        Scrape Indeed Jobs
        """
        logger.info(f"Scraping Indeed for: {keywords} in {location}")
        
        page = await self.create_page()
        jobs = []
        
        try:
            # Format search URL
            search_url = f"https://www.indeed.com/jobs?q={keywords.replace(' ', '+')}&l={location.replace(' ', '+')}&explvl=entry_level"
            
            await page.goto(search_url, wait_until='domcontentloaded', timeout=30000)
            await asyncio.sleep(random.uniform(2, 4))
            
            # Wait for job cards
            try:
                await page.wait_for_selector('.job_seen_beacon', timeout=10000)
            except:
                logger.warning("No job cards found on Indeed")
                return []
            
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Parse job cards
            job_cards = soup.find_all('div', class_='job_seen_beacon')
            
            for card in job_cards[:20]:
                try:
                    title_elem = card.find('h2', class_='jobTitle')
                    company_elem = card.find('span', class_='companyName')
                    location_elem = card.find('div', class_='companyLocation')
                    link_elem = card.find('a', class_='jcs-JobTitle')
                    
                    if title_elem and link_elem:
                        title = title_elem.get_text(strip=True)
                        company = company_elem.get_text(strip=True) if company_elem else "Unknown"
                        location = location_elem.get_text(strip=True) if location_elem else "Not specified"
                        job_id = link_elem.get('data-jk', '')
                        url = f"https://www.indeed.com/viewjob?jk={job_id}" if job_id else ""
                        
                        jobs.append(JobData(
                            title=title,
                            url=url,
                            description=f"Position at {company}. Check Indeed for full details.",
                            location=location,
                            job_type="Full-time",
                            raw_data={'company': company, 'source': 'Indeed'}
                        ))
                        
                        logger.info(f"Found: {title} at {company}")
                        
                except Exception as e:
                    logger.warning(f"Error parsing job card: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error scraping Indeed: {str(e)}")
        
        finally:
            await page.close()
        
        logger.info(f"Scraped {len(jobs)} jobs from Indeed")
        return jobs
    
    async def scrape_google_careers(self) -> List[JobData]:
        """
        Scrape Google Careers - Entry Level
        """
        logger.info("Scraping Google Careers...")
        
        page = await self.create_page()
        jobs = []
        
        try:
            url = "https://www.google.com/about/careers/applications/jobs/results/?employment_type=FULL_TIME&jex=ENTRY_LEVEL"
            
            await page.goto(url, wait_until='networkidle', timeout=30000)
            await asyncio.sleep(random.uniform(3, 5))
            
            # Scroll to load jobs
            for _ in range(3):
                await page.evaluate('window.scrollBy(0, 1000)')
                await asyncio.sleep(1)
            
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Google uses custom elements
            job_cards = soup.find_all('li', class_='lLd3cf')
            
            for card in job_cards[:20]:
                try:
                    title_elem = card.find('h3')
                    location_elem = card.find('span', class_='r0wTof')
                    link_elem = card.find('a')
                    
                    if title_elem and link_elem:
                        title = title_elem.get_text(strip=True)
                        location = location_elem.get_text(strip=True) if location_elem else "Various"
                        href = link_elem.get('href', '')
                        url = f"https://www.google.com{href}" if href.startswith('/') else href
                        
                        jobs.append(JobData(
                            title=title,
                            url=url,
                            description="Entry-level position at Google",
                            location=location,
                            job_type="Full-time",
                            raw_data={'company': 'Google', 'source': 'Google Careers'}
                        ))
                        
                        logger.info(f"Found: {title}")
                        
                except Exception as e:
                    logger.warning(f"Error parsing Google job: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error scraping Google: {str(e)}")
        
        finally:
            await page.close()
        
        logger.info(f"Scraped {len(jobs)} jobs from Google")
        return jobs


async def scrape_multiple_sources(keywords: str = "software engineer entry level", location: str = "United States"):
    """
    Scrape from multiple sources and combine results
    """
    all_jobs = []
    
    async with PlaywrightScraper(headless=True) as scraper:
        # LinkedIn
        linkedin_jobs = await scraper.scrape_linkedin_jobs(keywords, location)
        all_jobs.extend(linkedin_jobs)
        
        # Indeed
        await asyncio.sleep(2)  # Be polite
        indeed_jobs = await scraper.scrape_indeed_jobs(keywords, location)
        all_jobs.extend(indeed_jobs)
        
        # Google (if specific scraper)
        await asyncio.sleep(2)
        google_jobs = await scraper.scrape_google_careers()
        all_jobs.extend(google_jobs)
    
    return all_jobs


# Synchronous wrapper for use with existing code
def scrape_jobs_sync(keywords: str = "software engineer", location: str = "United States") -> List[JobData]:
    """
    Synchronous wrapper for async scraping
    Use this in your existing scraper_manager
    """
    loop = asyncio.get_event_loop()
    if loop.is_running():
        # Create new loop if one is already running
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    jobs = loop.run_until_complete(scrape_multiple_sources(keywords, location))
    return jobs


if __name__ == "__main__":
    # Test the scraper
    print("Testing advanced scraper...")
    print("=" * 60)
    
    jobs = scrape_jobs_sync("software engineer entry level", "United States")
    
    print(f"\n✅ Found {len(jobs)} jobs total!")
    print("=" * 60)
    
    for i, job in enumerate(jobs[:10], 1):
        print(f"\n{i}. {job.title}")
        print(f"   Location: {job.location}")
        print(f"   URL: {job.url[:80]}...")

