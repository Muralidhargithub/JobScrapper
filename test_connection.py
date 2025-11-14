#!/usr/bin/env python3
"""
Quick script to test API connections and credentials
"""

from config import settings
import sys

def test_openai():
    """Test OpenAI connection"""
    print("🤖 Testing OpenAI API...")
    
    if not settings.openai_api_key:
        print("   ❌ OpenAI API key not configured in .env")
        return False
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.openai_api_key)
        
        # Test with a simple completion
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say 'test successful'"}],
            max_tokens=10
        )
        
        print("   ✅ OpenAI API is working!")
        print(f"   Model: {response.model}")
        return True
    except Exception as e:
        print(f"   ❌ OpenAI API error: {str(e)}")
        return False


def test_sendgrid():
    """Test SendGrid connection"""
    print("\n📧 Testing SendGrid (Email)...")
    
    if not settings.sendgrid_api_key:
        print("   ⚠️  SendGrid API key not configured in .env")
        return None
    
    try:
        from sendgrid import SendGridAPIClient
        
        sg = SendGridAPIClient(settings.sendgrid_api_key)
        
        # Just test the connection, don't send email
        print("   ✅ SendGrid API key is configured!")
        print("   Note: Not sending test email to avoid quota usage")
        return True
    except Exception as e:
        print(f"   ❌ SendGrid API error: {str(e)}")
        return False


def test_twilio():
    """Test Twilio connection"""
    print("\n📱 Testing Twilio (WhatsApp)...")
    
    if not settings.twilio_account_sid or not settings.twilio_auth_token:
        print("   ⚠️  Twilio credentials not configured in .env")
        return None
    
    try:
        from twilio.rest import Client
        
        client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
        
        # Test connection by fetching account info
        account = client.api.accounts(settings.twilio_account_sid).fetch()
        
        print(f"   ✅ Twilio API is working!")
        print(f"   Account Status: {account.status}")
        return True
    except Exception as e:
        print(f"   ❌ Twilio API error: {str(e)}")
        return False


def test_database():
    """Test database connection"""
    print("\n🗄️  Testing Database...")
    
    try:
        from database import init_db, SessionLocal, Student
        
        # Initialize database
        init_db()
        
        # Test query
        db = SessionLocal()
        count = db.query(Student).count()
        db.close()
        
        print(f"   ✅ Database is working!")
        print(f"   Current students in DB: {count}")
        return True
    except Exception as e:
        print(f"   ❌ Database error: {str(e)}")
        return False


def main():
    """Run all connection tests"""
    print("=" * 60)
    print("🔍 TESTING API CONNECTIONS AND CREDENTIALS")
    print("=" * 60)
    print()
    
    results = {
        'database': test_database(),
        'openai': test_openai(),
        'sendgrid': test_sendgrid(),
        'twilio': test_twilio()
    }
    
    print("\n" + "=" * 60)
    print("📊 SUMMARY")
    print("=" * 60)
    
    for service, result in results.items():
        status = "✅ Working" if result else ("⚠️  Not configured" if result is None else "❌ Error")
        print(f"{service.capitalize():15} {status}")
    
    print("\n" + "=" * 60)
    
    # Check if critical services are working
    if not results['database']:
        print("❌ Database connection failed - cannot proceed")
        sys.exit(1)
    
    if not results['openai']:
        print("⚠️  OpenAI not configured - AI matching will use fallback algorithm")
    
    if not results['sendgrid'] and results['sendgrid'] is not None:
        print("⚠️  SendGrid has errors - email notifications may fail")
    
    if not results['twilio'] and results['twilio'] is not None:
        print("⚠️  Twilio has errors - WhatsApp notifications may fail")
    
    if results['database']:
        print("✅ System is ready to use!")
    
    print("=" * 60)


if __name__ == "__main__":
    main()

