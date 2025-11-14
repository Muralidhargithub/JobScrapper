from typing import List, Dict, Tuple
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from openai import OpenAI
import json

from database import Student, Job, JobMatch, SessionLocal
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIJobMatcher:
    """AI-powered job matching engine using LLMs"""
    
    def __init__(self):
        if settings.openai_api_key:
            self.client = OpenAI(api_key=settings.openai_api_key)
            self.model = "gpt-4-turbo-preview"
        else:
            logger.warning("No OpenAI API key configured")
            self.client = None
    
    def create_student_profile_text(self, student: Student) -> str:
        """Create a text representation of student profile"""
        profile = f"""
Student Profile:
- Name: {student.name}
- University: {student.university or 'N/A'}
- Major: {student.major or 'N/A'}
- Graduation Year: {student.graduation_year or 'N/A'}
- GPA: {student.gpa or 'N/A'}
- Skills: {', '.join(student.skills) if student.skills else 'N/A'}
- Preferred Locations: {', '.join(student.preferred_locations) if student.preferred_locations else 'Any'}
- Preferred Job Types: {', '.join(student.preferred_job_types) if student.preferred_job_types else 'Any'}
- Experience: {student.experience or 'N/A'}

Resume Summary:
{student.resume_text or 'N/A'}
"""
        return profile.strip()
    
    def create_job_description_text(self, job: Job) -> str:
        """Create a text representation of job posting"""
        job_text = f"""
Job Posting:
- Title: {job.title}
- Company: {job.company.name}
- Location: {job.location or 'N/A'}
- Job Type: {job.job_type or 'N/A'}
- Salary Range: {job.salary_range or 'N/A'}

Description:
{job.description}

Requirements:
{job.requirements or 'N/A'}
"""
        return job_text.strip()
    
    def calculate_match_score(
        self, 
        student: Student, 
        job: Job
    ) -> Tuple[float, Dict[str, float], str]:
        """
        Calculate match score between student and job using AI
        
        Returns:
            - overall_score (0-1)
            - component_scores dict
            - reasoning text
        """
        if not self.client:
            # Fallback to simple rule-based matching
            return self._rule_based_matching(student, job)
        
        student_profile = self.create_student_profile_text(student)
        job_description = self.create_job_description_text(job)
        
        prompt = f"""You are an expert career counselor helping final-year students find suitable job opportunities.

Analyze the match between this student and job posting. Consider:
1. Skills alignment (technical and soft skills)
2. Location preferences
3. Education requirements and GPA (if mentioned)
4. Experience level (entry-level, internship, etc.)
5. Career goals and job responsibilities

{student_profile}

---

{job_description}

---

Provide your analysis in the following JSON format:
{{
    "overall_score": 0.85,  // 0-1, where 1 is perfect match
    "skills_match_score": 0.8,
    "location_match_score": 1.0,
    "experience_match_score": 0.9,
    "reasoning": "Detailed explanation of why this is a good/poor match, highlighting key strengths and potential concerns"
}}

Be honest and realistic in your assessment. A score above 0.7 means strong match.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a career counselor specializing in helping students find their first jobs."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            result = json.loads(response.choices[0].message.content)
            
            overall_score = result.get('overall_score', 0.5)
            component_scores = {
                'skills_match_score': result.get('skills_match_score', 0.5),
                'location_match_score': result.get('location_match_score', 0.5),
                'experience_match_score': result.get('experience_match_score', 0.5),
            }
            reasoning = result.get('reasoning', 'AI analysis completed')
            
            return overall_score, component_scores, reasoning
            
        except Exception as e:
            logger.error(f"Error in AI matching: {str(e)}")
            return self._rule_based_matching(student, job)
    
    def _rule_based_matching(
        self, 
        student: Student, 
        job: Job
    ) -> Tuple[float, Dict[str, float], str]:
        """Fallback rule-based matching when AI is unavailable"""
        
        scores = []
        reasoning_parts = []
        
        # Skills matching
        skills_score = 0.5
        if student.skills and job.requirements:
            student_skills = set([s.lower() for s in student.skills])
            requirements_text = job.requirements.lower()
            matched_skills = [s for s in student_skills if s in requirements_text]
            
            if matched_skills:
                skills_score = min(1.0, len(matched_skills) / max(1, len(student_skills) * 0.5))
                reasoning_parts.append(f"Matched skills: {', '.join(matched_skills)}")
            else:
                reasoning_parts.append("Limited skill overlap detected")
        scores.append(skills_score)
        
        # Location matching
        location_score = 0.8  # Default neutral
        if student.preferred_locations and job.location:
            job_location = job.location.lower()
            if any(loc.lower() in job_location for loc in student.preferred_locations):
                location_score = 1.0
                reasoning_parts.append("Location matches preferences")
            else:
                location_score = 0.4
                reasoning_parts.append("Location outside preferred areas")
        scores.append(location_score)
        
        # Experience level matching
        experience_score = 0.7
        title_lower = job.title.lower()
        desc_lower = job.description.lower()
        
        entry_keywords = ['entry', 'junior', 'graduate', 'new grad', 'fresh']
        senior_keywords = ['senior', 'lead', 'principal', '5+ years', '3+ years']
        
        if any(kw in title_lower or kw in desc_lower for kw in entry_keywords):
            experience_score = 0.9
            reasoning_parts.append("Entry-level position suitable for graduates")
        elif any(kw in title_lower or kw in desc_lower for kw in senior_keywords):
            experience_score = 0.3
            reasoning_parts.append("May require more experience than available")
        
        scores.append(experience_score)
        
        # Calculate overall score
        overall_score = sum(scores) / len(scores)
        
        component_scores = {
            'skills_match_score': skills_score,
            'location_match_score': location_score,
            'experience_match_score': experience_score,
        }
        
        reasoning = ". ".join(reasoning_parts) or "Basic compatibility check completed"
        
        return overall_score, component_scores, reasoning
    
    def match_student_to_jobs(
        self, 
        student: Student, 
        db: Session,
        days_back: int = 7
    ) -> List[JobMatch]:
        """
        Find and rank job matches for a student
        Only considers jobs from the last N days
        """
        # Get recent jobs
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        
        recent_jobs = db.query(Job).filter(
            Job.is_active == True,
            Job.scraped_at >= cutoff_date
        ).all()
        
        logger.info(f"Evaluating {len(recent_jobs)} jobs for student {student.email}")
        
        matches = []
        
        for job in recent_jobs:
            # Check if match already exists
            existing_match = db.query(JobMatch).filter(
                JobMatch.student_id == student.id,
                JobMatch.job_id == job.id
            ).first()
            
            if existing_match:
                continue
            
            # Calculate match score
            overall_score, component_scores, reasoning = self.calculate_match_score(
                student, job
            )
            
            # Only create match if score is above threshold
            if overall_score >= settings.min_match_score:
                match = JobMatch(
                    student_id=student.id,
                    job_id=job.id,
                    overall_score=overall_score,
                    skills_match_score=component_scores['skills_match_score'],
                    location_match_score=component_scores['location_match_score'],
                    experience_match_score=component_scores['experience_match_score'],
                    match_reasoning=reasoning,
                    notified=False
                )
                
                db.add(match)
                matches.append(match)
        
        db.commit()
        
        # Sort by score and limit to max jobs per user
        matches.sort(key=lambda m: m.overall_score, reverse=True)
        matches = matches[:settings.max_jobs_per_user]
        
        logger.info(f"Found {len(matches)} high-quality matches for {student.email}")
        
        return matches
    
    def match_all_students(self) -> Dict:
        """Run matching for all active students"""
        db = SessionLocal()
        
        try:
            students = db.query(Student).filter(Student.is_active == True).all()
            
            total_matches = 0
            students_processed = 0
            
            for student in students:
                try:
                    matches = self.match_student_to_jobs(student, db)
                    total_matches += len(matches)
                    students_processed += 1
                except Exception as e:
                    logger.error(f"Error matching jobs for {student.email}: {str(e)}")
            
            summary = {
                'students_processed': students_processed,
                'total_matches': total_matches,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            logger.info(f"Matching complete: {summary}")
            return summary
            
        finally:
            db.close()

