"""
Google Forms Integration Script
Automatically sync student registrations from Google Forms to the Job Scraper system
"""

import requests
import json
from typing import Dict, List
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:8000"


def parse_google_form_response(response: Dict) -> Dict:
    """
    Parse Google Form response into student data format
    
    Example Google Form Structure:
    - Question 1: Full Name
    - Question 2: Email
    - Question 3: University
    - Question 4: Major
    - Question 5: Graduation Year
    - Question 6: GPA
    - Question 7: Skills (comma-separated)
    - Question 8: Preferred Locations (comma-separated)
    - Question 9: Preferred Job Types (checkboxes)
    - Question 10: Minimum Salary
    - Question 11: Resume Summary
    - Question 12: Email Notifications (Yes/No)
    """
    
    # Parse based on your Google Form structure
    # Adjust the keys based on your actual form questions
    student_data = {
        "name": response.get("Full Name", ""),
        "email": response.get("Email", ""),
        "phone": response.get("Phone Number", None),
        "university": response.get("University", ""),
        "major": response.get("Major", ""),
        "graduation_year": int(response.get("Graduation Year", 2025)),
        "gpa": float(response.get("GPA", 0)) if response.get("GPA") else None,
        "skills": [s.strip() for s in response.get("Skills", "").split(",")],
        "preferred_locations": [l.strip() for l in response.get("Preferred Locations", "").split(",")],
        "preferred_job_types": [t.strip() for t in response.get("Job Types", "").split(",")],
        "minimum_salary": int(response.get("Minimum Salary", 0)) if response.get("Minimum Salary") else None,
        "resume_text": response.get("Resume Summary", None),
        "experience": response.get("Experience", None),
        "notification_email": response.get("Email Notifications", "Yes") == "Yes",
        "notification_whatsapp": response.get("WhatsApp Notifications", "No") == "Yes"
    }
    
    return student_data


def register_student_from_form(form_response: Dict) -> bool:
    """Register a student from Google Form response"""
    try:
        student_data = parse_google_form_response(form_response)
        
        response = requests.post(
            f"{API_BASE_URL}/students/",
            json=student_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 201:
            print(f"✅ Successfully registered: {student_data['email']}")
            return True
        else:
            print(f"❌ Failed to register {student_data['email']}: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def sync_from_google_sheets(sheet_id: str, credentials_file: str):
    """
    Sync students from Google Sheets (Google Forms responses)
    
    Requirements:
    pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
    """
    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        
        # Setup Google Sheets API
        SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
        creds = service_account.Credentials.from_service_account_file(
            credentials_file, scopes=SCOPES
        )
        
        service = build('sheets', 'v4', credentials=creds)
        
        # Read form responses
        sheet = service.spreadsheets()
        result = sheet.values().get(
            spreadsheetId=sheet_id,
            range='Form Responses 1'  # Default sheet name for Google Forms
        ).execute()
        
        values = result.get('values', [])
        
        if not values:
            print('No data found.')
            return
        
        # First row is headers
        headers = values[0]
        
        # Process each response
        success_count = 0
        for row in values[1:]:  # Skip header row
            # Create dict from headers and row values
            response = dict(zip(headers, row))
            
            if register_student_from_form(response):
                success_count += 1
        
        print(f"\n✅ Successfully registered {success_count}/{len(values)-1} students")
        
    except ImportError:
        print("❌ Google API libraries not installed.")
        print("Run: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    except Exception as e:
        print(f"❌ Error syncing from Google Sheets: {str(e)}")


def webhook_handler(request_data: Dict):
    """
    Webhook handler for real-time Google Forms submissions
    Use this with tools like Zapier or Make.com
    """
    return register_student_from_form(request_data)


# Example usage
if __name__ == "__main__":
    # Example: Manual registration from form data
    example_response = {
        "Full Name": "Jane Smith",
        "Email": "jane.smith@university.edu",
        "Phone Number": "+1234567890",
        "University": "Stanford University",
        "Major": "Computer Science",
        "Graduation Year": "2025",
        "GPA": "3.9",
        "Skills": "Python, JavaScript, React, Machine Learning",
        "Preferred Locations": "San Francisco, Remote",
        "Job Types": "Full-time, Internship",
        "Minimum Salary": "90000",
        "Resume Summary": "CS student with passion for AI and web development",
        "Experience": "2 internships at tech startups",
        "Email Notifications": "Yes",
        "WhatsApp Notifications": "No"
    }
    
    print("Testing student registration from form data...")
    register_student_from_form(example_response)
    
    # Example: Sync from Google Sheets
    # Uncomment and configure if you want to use Google Sheets sync
    # sync_from_google_sheets(
    #     sheet_id='YOUR_GOOGLE_SHEET_ID',
    #     credentials_file='path/to/credentials.json'
    # )

