from typing import List, Dict
import logging
from datetime import datetime
from sqlalchemy.orm import Session

try:
    from twilio.rest import Client as TwilioClient
except ImportError:
    TwilioClient = None

try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail, Email, To, Content
except ImportError:
    SendGridAPIClient = None
    Mail = None

from database import Student, JobMatch, SessionLocal
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending job notifications via Email and WhatsApp"""
    
    def __init__(self):
        # Initialize Twilio for WhatsApp
        if settings.twilio_account_sid and settings.twilio_auth_token and TwilioClient:
            self.twilio_client = TwilioClient(
                settings.twilio_account_sid,
                settings.twilio_auth_token
            )
        else:
            self.twilio_client = None
            logger.warning("Twilio not configured - WhatsApp notifications disabled")
        
        # Initialize SendGrid for Email
        if settings.sendgrid_api_key and SendGridAPIClient:
            self.sendgrid_client = SendGridAPIClient(settings.sendgrid_api_key)
        else:
            self.sendgrid_client = None
            logger.warning("SendGrid not configured - Email notifications disabled")
    
    def format_job_matches_text(self, matches: List[JobMatch]) -> str:
        """Format job matches as plain text"""
        if not matches:
            return "No new job matches found today."
        
        text = f"🎯 Found {len(matches)} Great Job Matches for You!\n\n"
        
        for i, match in enumerate(matches, 1):
            job = match.job
            company = job.company
            
            text += f"{i}. {job.title} at {company.name}\n"
            text += f"   📍 {job.location or 'Location not specified'}\n"
            text += f"   💼 {job.job_type or 'Full-time'}\n"
            text += f"   ⭐ Match Score: {int(match.overall_score * 100)}%\n"
            text += f"   🔗 Apply: {job.url}\n"
            
            if match.match_reasoning:
                # Truncate reasoning for text messages
                reasoning = match.match_reasoning[:150]
                text += f"   💡 {reasoning}...\n"
            
            text += "\n"
        
        return text
    
    def format_job_matches_html(self, matches: List[JobMatch], student: Student) -> str:
        """Format job matches as HTML email"""
        if not matches:
            return """
            <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2>Your Daily Job Matches</h2>
                <p>No new job matches found today. We'll keep searching for you!</p>
            </body>
            </html>
            """
        
        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px; margin-bottom: 20px;">
                <h1 style="color: white; margin: 0;">🎯 Your Daily Job Matches</h1>
                <p style="color: white; margin: 10px 0 0 0;">Hi {student.name}, we found {len(matches)} great opportunities for you!</p>
            </div>
        """
        
        for i, match in enumerate(matches, 1):
            job = match.job
            company = job.company
            
            score_color = "#4CAF50" if match.overall_score >= 0.8 else "#FF9800"
            
            html += f"""
            <div style="border: 1px solid #e0e0e0; border-radius: 8px; padding: 20px; margin-bottom: 20px;">
                <h2 style="margin: 0 0 10px 0; color: #333;">
                    {job.title}
                </h2>
                <h3 style="margin: 0 0 15px 0; color: #666; font-weight: normal;">
                    {company.name}
                </h3>
                
                <div style="margin-bottom: 15px;">
                    <span style="display: inline-block; background: #f5f5f5; padding: 5px 10px; border-radius: 5px; margin-right: 10px;">
                        📍 {job.location or 'Remote/Flexible'}
                    </span>
                    <span style="display: inline-block; background: #f5f5f5; padding: 5px 10px; border-radius: 5px; margin-right: 10px;">
                        💼 {job.job_type or 'Full-time'}
                    </span>
                    {f'<span style="display: inline-block; background: #f5f5f5; padding: 5px 10px; border-radius: 5px;">💰 {job.salary_range}</span>' if job.salary_range else ''}
                </div>
                
                <div style="background: {score_color}; color: white; display: inline-block; padding: 8px 15px; border-radius: 20px; margin-bottom: 15px;">
                    ⭐ {int(match.overall_score * 100)}% Match
                </div>
                
                {f'<p style="color: #555; line-height: 1.6;"><strong>Why this matches you:</strong><br>{match.match_reasoning}</p>' if match.match_reasoning else ''}
                
                <a href="{job.url}" style="display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; margin-top: 10px;">
                    Apply Now →
                </a>
            </div>
            """
        
        html += """
            <div style="text-align: center; color: #999; font-size: 12px; margin-top: 30px; padding-top: 20px; border-top: 1px solid #e0e0e0;">
                <p>You're receiving this because you signed up for daily job alerts.</p>
                <p>Want to update your preferences? Contact us or update your profile.</p>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def send_email(self, student: Student, matches: List[JobMatch]) -> bool:
        """Send email notification to student"""
        if not self.sendgrid_client:
            logger.warning(f"Cannot send email to {student.email} - SendGrid not configured")
            return False
        
        try:
            subject = f"🎯 {len(matches)} New Job Matches for You!"
            html_content = self.format_job_matches_html(matches, student)
            
            message = Mail(
                from_email=Email(settings.from_email),
                to_emails=To(student.email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.sendgrid_client.send(message)
            
            if response.status_code in [200, 201, 202]:
                logger.info(f"Email sent successfully to {student.email}")
                return True
            else:
                logger.error(f"Failed to send email to {student.email}: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending email to {student.email}: {str(e)}")
            return False
    
    def send_whatsapp(self, student: Student, matches: List[JobMatch]) -> bool:
        """Send WhatsApp notification to student"""
        if not self.twilio_client or not student.phone:
            logger.warning(f"Cannot send WhatsApp to {student.email} - Twilio not configured or no phone")
            return False
        
        try:
            text_content = self.format_job_matches_text(matches)
            
            # Truncate if too long (WhatsApp has limits)
            if len(text_content) > 1500:
                text_content = text_content[:1450] + "\n\n... (see email for full details)"
            
            message = self.twilio_client.messages.create(
                from_=settings.twilio_whatsapp_from,
                body=text_content,
                to=f"whatsapp:{student.phone}"
            )
            
            logger.info(f"WhatsApp sent to {student.phone}: {message.sid}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending WhatsApp to {student.phone}: {str(e)}")
            return False
    
    def notify_student(self, student: Student, matches: List[JobMatch]) -> Dict[str, bool]:
        """Send notifications to a student via their preferred channels"""
        results = {
            'email': False,
            'whatsapp': False
        }
        
        if not matches:
            logger.info(f"No matches to notify for {student.email}")
            return results
        
        # Send email if enabled
        if student.notification_email:
            results['email'] = self.send_email(student, matches)
        
        # Send WhatsApp if enabled
        if student.notification_whatsapp and student.phone:
            results['whatsapp'] = self.send_whatsapp(student, matches)
        
        return results
    
    def send_daily_notifications(self) -> Dict:
        """Send notifications to all students with new matches"""
        db = SessionLocal()
        
        try:
            # Get all active students
            students = db.query(Student).filter(Student.is_active == True).all()
            
            notifications_sent = 0
            emails_sent = 0
            whatsapps_sent = 0
            
            for student in students:
                # Get unnotified matches for this student
                matches = db.query(JobMatch).filter(
                    JobMatch.student_id == student.id,
                    JobMatch.notified == False
                ).order_by(JobMatch.overall_score.desc()).limit(settings.max_jobs_per_user).all()
                
                if matches:
                    results = self.notify_student(student, matches)
                    
                    # Mark matches as notified if any notification succeeded
                    if results['email'] or results['whatsapp']:
                        for match in matches:
                            match.notified = True
                            match.notified_at = datetime.utcnow()
                        
                        db.commit()
                        notifications_sent += 1
                        
                        if results['email']:
                            emails_sent += 1
                        if results['whatsapp']:
                            whatsapps_sent += 1
            
            summary = {
                'students_notified': notifications_sent,
                'emails_sent': emails_sent,
                'whatsapps_sent': whatsapps_sent,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            logger.info(f"Notifications complete: {summary}")
            return summary
            
        finally:
            db.close()

