from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./job_scraper.db"
    
    # API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    
    # Twilio
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_whatsapp_from: Optional[str] = None
    
    # SendGrid
    sendgrid_api_key: Optional[str] = None
    from_email: str = "jobs@example.com"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # Application Settings
    scraping_interval_hours: int = 24
    max_jobs_per_user: int = 10
    min_match_score: float = 0.5  # Lowered for rule-based matching
    
    # Scraping Settings
    max_concurrent_scrapers: int = 10
    request_timeout: int = 30
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

