# agents/supervisor.py
from typing import Dict, List, Any
from datetime import datetime
import traceback
from dotenv import load_dotenv
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..','..')))


from .resume_extractor import ResumeExtractorAgent
from .jd_matcher import JDMatcherAgent
from .question_generator import QuestionGeneratorAgent
from backend.utils.memory import ConversationMemory


# GROQ API KEY
load_dotenv()
groq_api_key = os.environ.get("GROQ_API_KEY")

class SupervisorAgent:
    """
    Supervisor agent that coordinates the workflow between other agents
    and manages the overall resume screening process
    """
    
    def __init__(self, memory: ConversationMemory):
        self.memory = memory
        self.resume_extractor = ResumeExtractorAgent(api_key=groq_api_key)
        self.jd_matcher = JDMatcherAgent(api_key=groq_api_key)
        self.question_generator = QuestionGeneratorAgent(api_key=groq_api_key)
        
        # Workflow state tracking
        self.workflow_state = {
            "current_step": "initialized",
            "completed_steps": [],
            "errors": [],
            "start_time": None,
            "end_time": None
        }
    
    def process_workflow(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        """
        Execute the complete resume screening workflow
        
        Args:
            resume_text: Raw resume text
            jd_text: Job description text
            
        Returns:
            dict: Complete analysis results
        """
        
        self.workflow_state["start_time"] = datetime.now()
        results = {}
        
        try:
            # Step 1: Extract resume information
            self._update_workflow_state("extracting_resume")
            resume_info = self._extract_resume_info(resume_text)
            results["extracted_resume"] = resume_info
            self._mark_step_completed("resume_extraction")
            
            # Step 2: Match resume with job description
            self._update_workflow_state("matching_jd")
            match_analysis = self._match_resume_to_jd(resume_info, jd_text)
            results["jd_match"] = match_analysis
            self._mark_step_completed("jd_matching")
            
            # # Step 3: Generate interview questions
            # self._update_workflow_state("generating_questions")
            # questions = self._generate_questions(resume_info, jd_text, match_analysis)
            # results["questions"] = questions
            # self._mark_step_completed("question_generation")
            
            # Step 4: Create final summary
            self._update_workflow_state("creating_summary")
            summary = self._create_workflow_summary(results)
            results["workflow_summary"] = summary
            self._mark_step_completed("summary_creation")
            
            self._update_workflow_state("completed")
            
        except Exception as e:
            self._handle_workflow_error(e)
            results["error"] = str(e)
            results["workflow_state"] = self.workflow_state
        
        finally:
            self.workflow_state["end_time"] = datetime.now()
            results["processing_time"] = self._calculate_processing_time()


        return results
    
    def process_workflow_gen_questions(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        """
        Execute the complete resume screening workflow
        
        Args:
            resume_text: Raw resume text
            jd_text: Job description text
            
        Returns:
            dict: Complete analysis results
        """
        
        self.workflow_state["start_time"] = datetime.now()
        results = {}
        
        try:
            
            # Step 3: Generate interview questions
            self._update_workflow_state("generating_questions")
            resume_info = self._extract_resume_info(resume_text)
            match_analysis = self._match_resume_to_jd(resume_info, jd_text)
            questions = self._generate_questions(resume_info, jd_text, match_analysis)
            results["questions"] = questions
            self._mark_step_completed("question_generation")
            
            
        except Exception as e:
            self._handle_workflow_error(e)
            results["error"] = str(e)
            results["workflow_state"] = self.workflow_state
        
        return results
    
    def _extract_resume_info(self, resume_text: str) -> Dict[str, Any]:
        """Execute resume extraction step"""
        
        try:
            self.memory.add_message("workflow_step", "Starting resume extraction")
            
            # Extract structured information from resume
            extracted_info = self.resume_extractor.extract_resume_info(resume_text)
            
            # Validate extracted information
            validated_info = self.resume_extractor.validate_extraction(extracted_info)
            
            # Store in memory
            self.memory.add_message("extracted_resume_raw", extracted_info)
            self.memory.add_message("extracted_resume_validated", validated_info)
            
            self.memory.add_message("workflow_step", "Resume extraction completed successfully")
            
            return validated_info
        
        except Exception as e:
            error_msg = f"Resume extraction failed: {str(e)}"
            self.memory.add_message("workflow_error", error_msg)
            self.workflow_state["errors"].append(error_msg)
            raise
    
    def _match_resume_to_jd(self, resume_info: Dict[str, Any], jd_text: str) -> Dict[str, Any]:
        """Execute JD matching step"""
        
        try:
            self.memory.add_message("workflow_step", "Starting JD matching")
            
            # Perform matching analysis
            match_analysis = self.jd_matcher.match_resume_to_jd(resume_info, jd_text)
            
            # Store in memory
            self.memory.add_message("jd_match_analysis", match_analysis)
            
            # Log match score for monitoring
            match_score = match_analysis.get("match_score", 0)
            self.memory.add_message("match_score", match_score)
            
            self.memory.add_message("workflow_step", f"JD matching completed with {match_score}% match")
            
            return match_analysis
        
        except Exception as e:
            error_msg = f"JD matching failed: {str(e)}"
            self.memory.add_message("workflow_error", error_msg)
            self.workflow_state["errors"].append(error_msg)
            raise
    
    def _generate_questions(self, resume_info: Dict[str, Any], jd_text: str, match_analysis: Dict[str, Any]) -> Dict[str, List[str]]:
        """Execute question generation step"""
        
        try:
            self.memory.add_message("workflow_step", "Starting question generation")
            
            # Generate personalized questions
            questions = self.question_generator.generate_questions(resume_info, jd_text, match_analysis)
            
            # Customize questions based on role
            customized_questions = self.question_generator.customize_questions_by_role(questions, jd_text)
            
            # Rate questions by difficulty
            experience_years = resume_info.get("experience_years", 0)
            rated_questions = self.question_generator.rate_question_difficulty(customized_questions, experience_years)
            
            # Store in memory
            self.memory.add_message("generated_questions", customized_questions)
            self.memory.add_message("rated_questions", rated_questions)
            
            # Count questions generated
            tech_count = len(customized_questions.get("technical", []))
            behavioral_count = len(customized_questions.get("behavioral", []))
            
            self.memory.add_message("workflow_step", f"Question generation completed: {tech_count} technical, {behavioral_count} behavioral")
            
            return customized_questions
        
        except Exception as e:
            error_msg = f"Question generation failed: {str(e)}"
            self.memory.add_message("workflow_error", error_msg)
            self.workflow_state["errors"].append(error_msg)
            raise
    
    def _create_workflow_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Create a comprehensive summary of the workflow results"""
        
        try:
            resume_info = results.get("extracted_resume", {})
            match_analysis = results.get("jd_match", {})
            questions = results.get("questions", {})
            
            summary = {
                "candidate_profile": {
                    "name": resume_info.get("name", "Unknown"),
                    "experience_level": self._categorize_experience_level(resume_info.get("experience_years", 0)),
                    "top_skills": resume_info.get("skills", [])[:5],
                    "education": resume_info.get("education_level", "Unknown")
                },
                "job_match_summary": {
                    "overall_score": match_analysis.get("match_score", 0),
                    "match_category": self._categorize_match_score(match_analysis.get("match_score", 0)),
                    "key_strengths": match_analysis.get("strengths", [])[:3],
                    "main_gaps": match_analysis.get("gaps", [])[:3]
                },
                "interview_preparation": {
                    "total_questions": len(questions.get("technical", [])) + len(questions.get("behavioral", [])),
                    "technical_focus_areas": self._identify_technical_focus_areas(questions.get("technical", [])),
                    "behavioral_themes": self._identify_behavioral_themes(questions.get("behavioral", [])),
                    "recommended_interview_duration": self._suggest_interview_duration(resume_info.get("experience_years", 0))
                },
                "recommendations": self._generate_recommendations(results),
                "workflow_metadata": {
                    "processing_steps": len(self.workflow_state["completed_steps"]),
                    "errors_encountered": len(self.workflow_state["errors"]),
                    "workflow_status": "success" if not self.workflow_state["errors"] else "completed_with_errors"
                }
            }
            
            return summary
        
        except Exception as e:
            error_msg = f"Summary creation failed: {str(e)}"
            self.workflow_state["errors"].append(error_msg)
            return {"error": error_msg, "summary_available": False}
    
    def _categorize_experience_level(self, years: int) -> str:
        """Categorize experience level based on years"""
        if years <= 1:
            return "Entry Level"
        elif years <= 3:
            return "Junior"
        elif years <= 6:
            return "Mid-Level"
        elif years <= 10:
            return "Senior"
        else:
            return "Expert/Lead"
    
    def _categorize_match_score(self, score: int) -> str:
        """Categorize match score into qualitative categories"""
        if score >= 85:
            return "Excellent Match"
        elif score >= 70:
            return "Good Match"
        elif score >= 55:
            return "Moderate Match"
        elif score >= 40:
            return "Weak Match"
        else:
            return "Poor Match"
    
    def _identify_technical_focus_areas(self, technical_questions: List[str]) -> List[str]:
        """Identify main technical areas covered in questions"""
        
        focus_areas = []
        question_text = " ".join(technical_questions).lower()
        
        tech_areas = {
            "Programming Languages": ["python", "java", "javascript", "c++", "c#"],
            "Web Development": ["react", "angular", "vue", "html", "css", "frontend", "backend"],
            "Databases": ["sql", "mongodb", "database", "query", "nosql"],
            "Cloud & DevOps": ["aws", "azure", "docker", "kubernetes", "deployment"],
            "Data & AI": ["data", "machine learning", "analytics", "statistics"],
            "System Design": ["architecture", "design", "scalability", "performance"],
            "Testing": ["testing", "qa", "unit test", "integration"],
            "General Software Engineering": ["debugging", "version control", "code quality"]
        }
        
        for area, keywords in tech_areas.items():
            if any(keyword in question_text for keyword in keywords):
                focus_areas.append(area)
        
        return focus_areas[:4]  # Top 4 focus areas
    
    def _identify_behavioral_themes(self, behavioral_questions: List[str]) -> List[str]:
        """Identify main behavioral themes in questions"""
        
        themes = []
        question_text = " ".join(behavioral_questions).lower()
        
        behavioral_themes = {
            "Leadership & Teamwork": ["team", "lead", "leadership", "collaborate", "mentor"],
            "Problem Solving": ["problem", "challenge", "difficult", "solve", "overcome"],
            "Learning & Growth": ["learn", "new", "technology", "skill", "development", "growth"],
            "Communication": ["explain", "communicate", "present", "stakeholder", "feedback"],
            "Project Management": ["project", "deadline", "priority", "timeline", "deliver"],
            "Adaptability": ["change", "adapt", "flexible", "pivot", "different"],
            "Conflict Resolution": ["conflict", "disagree", "difficult", "handle", "resolve"]
        }
        
        for theme, keywords in behavioral_themes.items():
            if any(keyword in question_text for keyword in keywords):
                themes.append(theme)
        
        return themes[:4]  # Top 4 themes
    
    def _suggest_interview_duration(self, experience_years: int) -> str:
        """Suggest appropriate interview duration based on experience"""
        
        if experience_years <= 2:
            return "45-60 minutes"
        elif experience_years <= 5:
            return "60-75 minutes"
        else:
            return "75-90 minutes"
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations based on analysis"""
        
        recommendations = []
        
        resume_info = results.get("extracted_resume", {})
        match_analysis = results.get("jd_match", {})
        
        match_score = match_analysis.get("match_score", 0)
        experience_years = resume_info.get("experience_years", 0)
        gaps = match_analysis.get("gaps", [])
        
        # Score-based recommendations
        if match_score >= 80:
            recommendations.append("Strong candidate - proceed with technical interview")
        elif match_score >= 60:
            recommendations.append("Good candidate - consider for interview with focus on gap areas")
        elif match_score >= 40:
            recommendations.append("Moderate fit - conduct thorough screening call first")
        else:
            recommendations.append("Weak fit - consider if other candidates are unavailable")
        
        # Experience-based recommendations
        if experience_years < 2:
            recommendations.append("Focus on learning ability and potential rather than experience")
        elif experience_years > 8:
            recommendations.append("Assess leadership and mentoring capabilities")
        
        # Gap-based recommendations
        if gaps:
            top_gaps = gaps[:2]
            recommendations.append(f"Address skill gaps in: {', '.join(top_gaps)}")
        
        # Question-based recommendations
        if results.get("questions"):
            recommendations.append("Use generated questions as starting points, but be prepared to dive deeper")
        
        return recommendations
    
    def _update_workflow_state(self, step: str):
        """Update the current workflow step"""
        self.workflow_state["current_step"] = step
        self.memory.add_message("workflow_current_step", step)
    
    def _mark_step_completed(self, step: str):
        """Mark a workflow step as completed"""
        self.workflow_state["completed_steps"].append({
            "step": step,
            "completed_at": datetime.now().isoformat()
        })
    
    def _handle_workflow_error(self, error: Exception):
        """Handle workflow errors"""
        error_details = {
            "error_type": type(error).__name__,
            "error_message": str(error),
            "current_step": self.workflow_state["current_step"],
            "traceback": traceback.format_exc()
        }
        
        self.workflow_state["errors"].append(error_details)
        self.memory.add_message("workflow_error_details", error_details)
    
    def _calculate_processing_time(self) -> str:
        """Calculate total processing time"""
        if self.workflow_state["start_time"] and self.workflow_state["end_time"]:
            duration = self.workflow_state["end_time"] - self.workflow_state["start_time"]
            total_seconds = duration.total_seconds()
            
            if total_seconds < 60:
                return f"{total_seconds:.1f} seconds"
            else:
                minutes = int(total_seconds // 60)
                seconds = int(total_seconds % 60)
                return f"{minutes}m {seconds}s"
        
        return "Unknown"
    
    def get_workflow_status(self) -> Dict[str, Any]:
        """Get current workflow status"""
        return {
            "current_step": self.workflow_state["current_step"],
            "completed_steps": [step["step"] for step in self.workflow_state["completed_steps"]],
            "total_errors": len(self.workflow_state["errors"]),
            "processing_time": self._calculate_processing_time(),
            "is_complete": self.workflow_state["current_step"] == "completed"
        }
    
    def retry_failed_step(self, resume_text: str, jd_text: str, step_name: str) -> Dict[str, Any]:
        """Retry a specific failed step"""
        
        try:
            self.memory.add_message("retry_attempt", f"Retrying step: {step_name}")
            
            if step_name == "resume_extraction":
                return {"extracted_resume": self._extract_resume_info(resume_text)}
            
            elif step_name == "jd_matching":
                resume_info = self.memory.get_message("extracted_resume_validated")
                if not resume_info:
                    raise ValueError("Resume extraction must be completed before JD matching")
                return {"jd_match": self._match_resume_to_jd(resume_info, jd_text)}
            
            elif step_name == "question_generation":
                resume_info = self.memory.get_message("extracted_resume_validated")
                match_analysis = self.memory.get_message("jd_match_analysis")
                
                if not resume_info or not match_analysis:
                    raise ValueError("Previous steps must be completed before question generation")
                
                return {"questions": self._generate_questions(resume_info, jd_text, match_analysis)}
            
            else:
                raise ValueError(f"Unknown step: {step_name}")
        
        except Exception as e:
            error_msg = f"Retry failed for step {step_name}: {str(e)}"
            self.workflow_state["errors"].append(error_msg)
            self.memory.add_message("retry_error", error_msg)
            return {"error": error_msg}
    
    def validate_workflow_inputs(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        """Validate inputs before starting workflow"""
        
        validation_results = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Validate resume text
        if not resume_text or len(resume_text.strip()) < 50:
            validation_results["errors"].append("Resume text is too short or empty")
            validation_results["valid"] = False
        
        if len(resume_text) > 50000:  # 50KB limit
            validation_results["warnings"].append("Resume text is very long, processing may be slow")
        
        # Validate JD text
        if not jd_text or len(jd_text.strip()) < 20:
            validation_results["errors"].append("Job description is too short or empty")
            validation_results["valid"] = False
        
        if len(jd_text) > 20000:  # 20KB limit
            validation_results["warnings"].append("Job description is very long, processing may be slow")
        
        # Check for common file corruption indicators
        corruption_indicators = ['\x00', '\xff\xfe', '\xfe\xff']
        for indicator in corruption_indicators:
            if indicator in resume_text or indicator in jd_text:
                validation_results["errors"].append("Input text appears to be corrupted")
                validation_results["valid"] = False
                break
        
        return validation_results
    
    def get_processing_insights(self) -> Dict[str, Any]:
        """Get insights about the processing workflow"""
        
        insights = {
            "workflow_efficiency": {},
            "data_quality": {},
            "recommendations": []
        }
        
        # Workflow efficiency insights
        processing_time = self._calculate_processing_time()
        insights["workflow_efficiency"] = {
            "total_time": processing_time,
            "steps_completed": len(self.workflow_state["completed_steps"]),
            "errors_encountered": len(self.workflow_state["errors"]),
            "success_rate": (len(self.workflow_state["completed_steps"]) / 4) * 100  # 4 main steps
        }
        
        # Data quality insights
        resume_info = self.memory.get_message("extracted_resume_validated")
        if resume_info:
            insights["data_quality"] = {
                "resume_completeness": self._assess_resume_completeness(resume_info),
                "skill_extraction_quality": len(resume_info.get("skills", [])),
                "contact_info_available": bool(resume_info.get("email") and resume_info.get("phone"))
            }
        
        # Generate recommendations for improvement
        if self.workflow_state["errors"]:
            insights["recommendations"].append("Review error logs to improve input data quality")
        
        if processing_time and "minutes" in processing_time:
            insights["recommendations"].append("Consider optimizing workflow for better performance")
        
        return insights
    
    def _assess_resume_completeness(self, resume_info: Dict[str, Any]) -> float:
        """Assess how complete the extracted resume information is"""
        
        required_fields = ["name", "email", "skills", "experience_years"]
        optional_fields = ["phone", "education_level", "summary", "work_experience"]
        
        required_score = sum(1 for field in required_fields if resume_info.get(field))
        optional_score = sum(1 for field in optional_fields if resume_info.get(field))
        
        # Weight required fields more heavily
        total_score = (required_score * 2) + optional_score
        max_score = (len(required_fields) * 2) + len(optional_fields)
        
        return (total_score / max_score) * 100
    
    def export_workflow_report(self) -> Dict[str, Any]:
        """Export a comprehensive workflow report"""
        
        report = {
            "report_metadata": {
                "generated_at": datetime.now().isoformat(),
                "workflow_version": "1.0",
                "report_type": "resume_screening_analysis"
            },
            "workflow_summary": self.get_workflow_status(),
            "processing_insights": self.get_processing_insights(),
            "memory_summary": self.memory.get_memory_stats(),
            "detailed_results": {
                "extracted_resume": self.memory.get_message("extracted_resume_validated"),
                "jd_match_analysis": self.memory.get_message("jd_match_analysis"),
                "generated_questions": self.memory.get_message("generated_questions"),
                "workflow_summary": self.memory.get_message("workflow_summary")
            },
            "error_log": self.workflow_state["errors"],
            "recommendations": self._generate_final_recommendations()
        }
        
        return report
    
    def _generate_final_recommendations(self) -> List[str]:
        """Generate final recommendations for the hiring process"""
        
        recommendations = []
        
        # Get key data
        match_analysis = self.memory.get_message("jd_match_analysis")
        resume_info = self.memory.get_message("extracted_resume_validated")
        
        if match_analysis and resume_info:
            match_score = match_analysis.get("match_score", 0)
            experience_years = resume_info.get("experience_years", 0)
            
            # Overall hiring recommendation
            if match_score >= 80:
                recommendations.append("⭐ STRONG RECOMMEND: Proceed with full interview process")
            elif match_score >= 60:
                recommendations.append("✅ RECOMMEND: Schedule interview with focus on skill gaps")
            elif match_score >= 40:
                recommendations.append("⚠️ CONDITIONAL: Consider for interview if candidate pool is limited")
            else:
                recommendations.append("❌ NOT RECOMMENDED: Poor fit for current role requirements")
            
            # Interview process recommendations
            if experience_years <= 2:
                recommendations.append("🎓 Focus interview on learning ability and growth potential")
            elif experience_years >= 8:
                recommendations.append("👑 Include leadership and system design questions")
            
            # Specific focus areas
            gaps = match_analysis.get("gaps", [])
            if gaps:
                recommendations.append(f"🎯 Interview focus areas: {', '.join(gaps[:3])}")
        
        # Process improvement recommendations
        if self.workflow_state["errors"]:
            recommendations.append("🔧 Review input quality to reduce processing errors")
        
        return recommendations

# Test function
def test_supervisor():
    """Test the supervisor agent with sample data"""
    
    from utils.memory import ConversationMemory
    
    memory = ConversationMemory()
    supervisor = SupervisorAgent(memory)
    
    # Test workflow validation
    validation = supervisor.validate_workflow_inputs("Sample resume text", "Sample job description")
    print("Workflow validation:", validation)
    
    # Test workflow status
    status = supervisor.get_workflow_status()
    print("Workflow status:", status)
    
    print("Supervisor agent test completed!")

if __name__ == "__main__":
    test_supervisor()