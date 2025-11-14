"""
Script to initialize database with popular companies for scraping
Run this to populate your company database
"""

from scrapers.scraper_manager import ScraperManager

def init_companies():
    """Add popular tech companies and their career pages"""
    
    scraper_manager = ScraperManager()
    
    # List of companies with their career pages
    # Format: (name, url, scraper_type)
    companies = [
        # Tech Giants
        ("Google", "https://careers.google.com/jobs/results/", "general"),
        ("Microsoft", "https://careers.microsoft.com/us/en/search-results", "general"),
        ("Amazon", "https://www.amazon.jobs/en/search", "general"),
        ("Meta", "https://www.metacareers.com/jobs/", "general"),
        ("Apple", "https://jobs.apple.com/en-us/search", "general"),
        
        # Startups using Greenhouse
        ("Stripe", "https://stripe.com/jobs/search", "general"),
        ("Airbnb", "https://careers.airbnb.com/", "general"),
        ("Coinbase", "https://www.coinbase.com/careers/positions", "general"),
        ("Robinhood", "https://robinhood.com/us/en/careers/openings/", "general"),
        
        # Other tech companies
        ("Netflix", "https://jobs.netflix.com/search", "general"),
        ("Uber", "https://www.uber.com/us/en/careers/list/", "general"),
        ("Lyft", "https://www.lyft.com/careers/", "general"),
        ("Twitter", "https://careers.twitter.com/en/roles.html", "general"),
        ("Salesforce", "https://salesforce.wd1.myworkdayjobs.com/External_Career_Site", "general"),
        ("Adobe", "https://careers.adobe.com/us/en/search-results", "general"),
        ("IBM", "https://www.ibm.com/employment/", "general"),
        ("Oracle", "https://www.oracle.com/careers/", "general"),
        ("Intel", "https://jobs.intel.com/en/search-jobs", "general"),
        ("Nvidia", "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite", "general"),
        ("AMD", "https://jobs.amd.com/go/Students-&-Graduates/2567100/", "general"),
        
        # Fintech
        ("PayPal", "https://jobsearch.paypal-corp.com/en-US/search", "general"),
        ("Square", "https://careers.squareup.com/us/en/jobs", "general"),
        ("Plaid", "https://plaid.com/careers/#openings", "general"),
        
        # E-commerce
        ("Shopify", "https://www.shopify.com/careers/search", "general"),
        ("Etsy", "https://careers.etsy.com/", "general"),
        
        # SaaS Companies
        ("Atlassian", "https://www.atlassian.com/company/careers/all-jobs", "general"),
        ("Slack", "https://slack.com/careers/", "general"),
        ("Zoom", "https://careers.zoom.us/jobs", "general"),
        ("HubSpot", "https://www.hubspot.com/careers/jobs", "general"),
        ("Dropbox", "https://jobs.dropbox.com/all-jobs", "general"),
        
        # Gaming
        ("Roblox", "https://careers.roblox.com/jobs/", "general"),
        ("Epic Games", "https://www.epicgames.com/site/en-US/careers", "general"),
        
        # Cybersecurity
        ("Crowdstrike", "https://www.crowdstrike.com/careers/", "general"),
        ("Palo Alto Networks", "https://jobs.paloaltonetworks.com/en/jobs/", "general"),
        
        # Cloud/Infrastructure
        ("Cloudflare", "https://www.cloudflare.com/careers/jobs/", "general"),
        ("Datadog", "https://www.datadoghq.com/careers/", "general"),
        ("MongoDB", "https://www.mongodb.com/careers", "general"),
        
        # Social Media
        ("Reddit", "https://www.redditinc.com/careers", "general"),
        ("Snap", "https://careers.snap.com/", "general"),
        ("Pinterest", "https://www.pinterestcareers.com/jobs/", "general"),
        
        # Automotive
        ("Tesla", "https://www.tesla.com/careers/search/", "general"),
        ("Rivian", "https://rivian.com/careers", "general"),
        
        # Other interesting companies
        ("SpaceX", "https://www.spacex.com/careers/", "general"),
        ("GitHub", "https://github.com/about/careers", "general"),
        ("Figma", "https://www.figma.com/careers/", "general"),
        ("Notion", "https://www.notion.so/careers", "general"),
    ]
    
    print("Adding companies to database...")
    print("=" * 50)
    
    added_count = 0
    for name, url, scraper_type in companies:
        company = scraper_manager.add_company(name, url, scraper_type)
        if company:
            print(f"✓ Added: {name}")
            added_count += 1
        else:
            print(f"✗ Skipped: {name} (may already exist)")
    
    print("=" * 50)
    print(f"Successfully added {added_count} companies!")
    print("\nYou can now run scraping with:")
    print("  python -c 'from scheduler import scheduler; scheduler.run_now()'")


if __name__ == "__main__":
    init_companies()

