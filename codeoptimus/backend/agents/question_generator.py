# agents/question_generator.py
import json
import random
from typing import Dict, List, Any
from groq import Groq
import os

class QuestionGeneratorAgent:
    """Agent responsible for generating personalized interview questions"""
    
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
        
        # Question templates for fallback
        self.technical_templates = {
            'python': [
                "Explain the difference between lists and tuples in Python.",
                "How do you handle exceptions in Python?",
                "What are Python decorators and how do you use them?",
                "Explain the concept of list comprehensions with an example."
            ],
            'javascript': [
                "What is the difference between let, const, and var in JavaScript?",
                "Explain closures in JavaScript with an example.",
                "How does asynchronous programming work in JavaScript?",
                "What are promises and how do you use them?"
            ],
            'react': [
                "What are React hooks and why are they useful?",
                "Explain the component lifecycle in React.",
                "How do you manage state in a React application?",
                "What is the virtual DOM and how does it work?"
            ],
            'sql': [
                "What is the difference between INNER JOIN and LEFT JOIN?",
                "How do you optimize a slow SQL query?",
                "Explain the concept of database normalization.",
                "What are indexes and how do they improve performance?"
            ],
            'general': [
                "How do you approach debugging a complex issue?",
                "Describe your experience with version control systems.",
                "How do you ensure code quality in your projects?",
                "What testing strategies do you typically use?"
            ]
        }
        
        self.behavioral_templates = [
            "Tell me about a challenging project you worked on and how you overcame the difficulties.",
            "Describe a time when you had to learn a new technology quickly. How did you approach it?",
            "How do you handle conflicting priorities and tight deadlines?",
            "Give an example of when you had to work with a difficult team member.",
            "Describe a time when you made a mistake in your work. How did you handle it?",
            "Tell me about a time when you had to explain a technical concept to a non-technical person.",
            "How do you stay updated with the latest technologies and industry trends?",
            "Describe a situation where you had to take ownership of a problem that wasn't directly your responsibility."
        ]
    
    def generate_questions(self, resume_info: Dict[str, Any], jd_text: str, match_analysis: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Generate personalized interview questions based on resume and JD
        
        Args:
            resume_info: Structured resume information
            jd_text: Job description text
            match_analysis: Results from JD matching
            
        Returns:
            dict: Technical and behavioral questions
        """
        
        try:
            # Generate questions using LLM
            llm_questions = self._generate_with_llm(resume_info, jd_text, match_analysis)
            
            # Generate fallback questions using templates
            template_questions = self._generate_with_templates(resume_info, jd_text)
            
            # Combine and deduplicate
            final_questions = self._combine_questions(llm_questions, template_questions)
            
            return final_questions
        
        except Exception as e:
            print(f"Error generating questions: {e}")
            # Fallback to template-based generation
            return self._generate_with_templates(resume_info, jd_text)
    
    def _generate_with_llm(self, resume_info: Dict[str, Any], jd_text: str, match_analysis: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate questions using LLM"""
        
        question_prompt = f"""
        Generate personalized interview questions for this candidate based on their resume and the job description.
        
        Candidate Information:
        - Name: {resume_info.get('name', 'Unknown')}
        - Experience: {resume_info.get('experience_years', 0)} years
        - Skills: {', '.join(resume_info.get('skills', []))}
        - Education: {resume_info.get('education_level', 'Unknown')}
        
        Job Description (first 500 chars):
        {jd_text[:500]}...
        
        Match Analysis:
        - Match Score: {match_analysis.get('match_score', 0)}%
        - Strengths: {', '.join(match_analysis.get('strengths', [])[:3])}
        - Gaps: {', '.join(match_analysis.get('gaps', [])[:3])}
        
        Please generate questions in the following JSON format:
        {{
            "technical": [
                "<technical question 1 based on their skills>",
                "<technical question 2 testing knowledge gaps>",
                "<technical question 3 relevant to job requirements>",
                "<technical question 4 about their experience>",
                "<technical question 5 problem-solving>"
            ],
            "behavioral": [
                "<behavioral question 1 about their experience level>",
                "<behavioral question 2 about teamwork>",
                "<behavioral question 3 about handling challenges>",
                "<behavioral question 4 about learning and growth>",
                "<behavioral question 5 about their career goals>"
            ]
        }}
        
        Make questions specific to the candidate's background and the role requirements.
        Return ONLY valid JSON.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert interviewer who creates personalized, insightful interview questions. Focus on the candidate's specific background and the role requirements."},
                    {"role": "user", "content": question_prompt}
                ],
                temperature=0.7,
                max_tokens=1200
            )
            
            result = response.choices[0].message.content.strip()
            
            # Clean up response
            if result.startswith("```json"):
                result = result[7:]
            if result.startswith("```"):
                result = result[3:]
            if result.endswith("```"):
                result = result[:-3]
            
            return json.loads(result)
        
        except Exception as e:
            print(f"LLM question generation failed: {e}")
            return {"technical": [], "behavioral": []}
    
    def _generate_with_templates(self, resume_info: Dict[str, Any], jd_text: str) -> Dict[str, List[str]]:
        """Generate questions using predefined templates"""
        
        candidate_skills = [skill.lower() for skill in resume_info.get('skills', [])]
        experience_years = resume_info.get('experience_years', 0)
        
        technical_questions = []
        behavioral_questions = []
        
        # Technical questions based on skills
        for skill in candidate_skills[:3]:  # Focus on top 3 skills
            if skill in self.technical_templates:
                questions = self.technical_templates[skill]
                technical_questions.extend(random.sample(questions, min(2, len(questions))))
        
        # Add general technical questions
        general_tech = self.technical_templates['general']
        technical_questions.extend(random.sample(general_tech, min(2, len(general_tech))))
        
        # Ensure we have at least 5 technical questions
        while len(technical_questions) < 5:
            available_questions = []
            for questions in self.technical_templates.values():
                available_questions.extend(questions)
            
            remaining = [q for q in available_questions if q not in technical_questions]
            if remaining:
                technical_questions.append(random.choice(remaining))
            else:
                break
        
        # Behavioral questions based on experience level
        if experience_years <= 2:
            # Junior-focused behavioral questions
            behavioral_focus = [
                "Describe your experience working in a team environment during your studies or internships.",
                "How do you approach learning new technologies or frameworks?",
                "Tell me about a project you're particularly proud of and why.",
                "How do you handle feedback and criticism of your work?",
                "Describe a time when you had to meet a challenging deadline."
            ]
        elif experience_years <= 5:
            # Mid-level behavioral questions
            behavioral_focus = [
                "Tell me about a time when you had to mentor or help a junior colleague.",
                "Describe a situation where you had to make a technical decision with limited information.",
                "How do you balance technical debt with feature development?",
                "Tell me about a time when you disagreed with a technical approach taken by your team.",
                "Describe your experience with code reviews and how you handle feedback."
            ]
        else:
            # Senior-level behavioral questions
            behavioral_focus = [
                "Describe your experience leading a technical project or team.",
                "How do you approach architectural decisions for large-scale systems?",
                "Tell me about a time when you had to refactor or redesign a major system component.",
                "How do you influence technical decisions across multiple teams?",
                "Describe your approach to balancing innovation with system stability."
            ]
        
        behavioral_questions.extend(behavioral_focus)
        
        # Add some general behavioral questions
        general_behavioral = random.sample(self.behavioral_templates, 3)
        behavioral_questions.extend(general_behavioral)
        
        return {
            "technical": technical_questions[:5],
            "behavioral": behavioral_questions[:5]
        }
    
    def _combine_questions(self, llm_questions: Dict[str, List[str]], template_questions: Dict[str, List[str]]) -> Dict[str, List[str]]:
        """Combine LLM and template-generated questions"""
        
        combined = {
            "technical": [],
            "behavioral": []
        }
        
        for question_type in ["technical", "behavioral"]:
            # Start with LLM questions if available
            if llm_questions.get(question_type):
                combined[question_type].extend(llm_questions[question_type])
            
            # Fill gaps with template questions
            template_list = template_questions.get(question_type, [])
            needed = 5 - len(combined[question_type])
            
            if needed > 0 and template_list:
                # Add template questions that aren't too similar to existing ones
                for template_q in template_list:
                    if needed <= 0:
                        break
                    
                    # Simple similarity check
                    is_similar = False
                    for existing_q in combined[question_type]:
                        if self._questions_similar(template_q, existing_q):
                            is_similar = True
                            break
                    
                    if not is_similar:
                        combined[question_type].append(template_q)
                        needed -= 1
            
            # Ensure we have exactly 5 questions of each type
            combined[question_type] = combined[question_type][:5]
        
        return combined
    
    def _questions_similar(self, q1: str, q2: str) -> bool:
        """Check if two questions are similar"""
        
        # Simple keyword-based similarity check
        words1 = set(q1.lower().split())
        words2 = set(q2.lower().split())
        
        # Remove common words
        common_words = {'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'about', 'how', 'what', 'when', 'where', 'why', 'you', 'your', 'do', 'did', 'does', 'can', 'could', 'would', 'should', 'tell', 'me', 'describe', 'explain'}
        
        words1 = words1 - common_words
        words2 = words2 - common_words
        
        if not words1 or not words2:
            return False
        
        # Calculate Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        similarity = intersection / union if union > 0 else 0
        
        return similarity > 0.3  # Consider similar if > 30% overlap
    
    def generate_follow_up_questions(self, original_questions: Dict[str, List[str]], resume_info: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate follow-up questions based on the original questions"""
        
        follow_ups = {
            "technical": [],
            "behavioral": []
        }
        
        # Technical follow-ups
        tech_follow_up_templates = [
            "Can you walk me through how you would implement this in a real project?",
            "What challenges might you encounter with this approach?",
            "How would you test this implementation?",
            "What would you do if this solution didn't perform well at scale?",
            "Can you think of alternative approaches to solve this problem?"
        ]
        
        # Behavioral follow-ups
        behavioral_follow_up_templates = [
            "What did you learn from that experience?",
            "How would you handle a similar situation differently now?",
            "What was the outcome and how did it impact the team/project?",
            "How did others react to your approach?",
            "What skills did you develop through this experience?"
        ]
        
        follow_ups["technical"] = random.sample(tech_follow_up_templates, min(3, len(tech_follow_up_templates)))
        follow_ups["behavioral"] = random.sample(behavioral_follow_up_templates, min(3, len(behavioral_follow_up_templates)))
        
        return follow_ups
    
    def customize_questions_by_role(self, questions: Dict[str, List[str]], jd_text: str) -> Dict[str, List[str]]:
        """Customize questions based on specific role requirements"""
        
        role_keywords = {
            'frontend': ['ui', 'ux', 'frontend', 'front-end', 'react', 'angular', 'vue', 'css', 'html'],
            'backend': ['backend', 'back-end', 'api', 'server', 'database', 'microservices'],
            'fullstack': ['fullstack', 'full-stack', 'full stack'],
            'data': ['data', 'analytics', 'machine learning', 'ai', 'statistics'],
            'devops': ['devops', 'infrastructure', 'deployment', 'ci/cd', 'kubernetes', 'docker'],
            'mobile': ['mobile', 'ios', 'android', 'react native', 'flutter'],
            'qa': ['qa', 'testing', 'quality assurance', 'automation'],
            'lead': ['lead', 'senior', 'architect', 'principal', 'manager']
        }
        
        jd_lower = jd_text.lower()
        detected_roles = []
        
        for role, keywords in role_keywords.items():
            if any(keyword in jd_lower for keyword in keywords):
                detected_roles.append(role)
        
        # Add role-specific questions if roles detected
        if detected_roles:
            customized_questions = questions.copy()
            
            for role in detected_roles[:2]:  # Focus on top 2 detected roles
                role_specific = self._get_role_specific_questions(role)
                
                # Replace some generic questions with role-specific ones
                if role_specific['technical']:
                    customized_questions['technical'][-1] = role_specific['technical'][0]
                
                if role_specific['behavioral']:
                    customized_questions['behavioral'][-1] = role_specific['behavioral'][0]
            
            return customized_questions
        
        return questions
    
    def _get_role_specific_questions(self, role: str) -> Dict[str, List[str]]:
        """Get questions specific to a role"""
        
        role_questions = {
            'frontend': {
                'technical': [
                    "How do you ensure cross-browser compatibility in your applications?",
                    "Describe your approach to responsive web design.",
                    "How do you optimize frontend performance?"
                ],
                'behavioral': [
                    "Describe a time when you had to implement a complex UI component.",
                    "How do you collaborate with designers to implement their vision?"
                ]
            },
            'backend': {
                'technical': [
                    "How do you design scalable API endpoints?",
                    "Describe your approach to database optimization.",
                    "How do you handle security in backend applications?"
                ],
                'behavioral': [
                    "Tell me about a time when you had to optimize a slow-performing system.",
                    "How do you ensure data integrity in your applications?"
                ]
            },
            'data': {
                'technical': [
                    "How do you approach feature engineering for machine learning models?",
                    "Describe your experience with data pipeline design.",
                    "How do you validate the accuracy of your data analysis?"
                ],
                'behavioral': [
                    "Tell me about a data project that provided significant business value.",
                    "How do you communicate complex data insights to non-technical stakeholders?"
                ]
            },
            'devops': {
                'technical': [
                    "How do you implement CI/CD pipelines?",
                    "Describe your approach to infrastructure as code.",
                    "How do you monitor and maintain system reliability?"
                ],
                'behavioral': [
                    "Tell me about a time when you had to troubleshoot a critical production issue.",
                    "How do you balance system stability with rapid deployment needs?"
                ]
            },
            'lead': {
                'technical': [
                    "How do you make architectural decisions for large-scale systems?",
                    "Describe your approach to technical debt management.",
                    "How do you evaluate and adopt new technologies?"
                ],
                'behavioral': [
                    "Tell me about a time when you had to lead a team through a challenging project.",
                    "How do you mentor junior developers and help them grow?"
                ]
            }
        }
        
        return role_questions.get(role, {'technical': [], 'behavioral': []})
    
    def rate_question_difficulty(self, questions: Dict[str, List[str]], experience_years: int) -> Dict[str, List[Dict[str, Any]]]:
        """Rate questions by difficulty and suggest appropriate ones based on experience"""
        
        rated_questions = {
            "technical": [],
            "behavioral": []
        }
        
        for question_type, question_list in questions.items():
            for question in question_list:
                difficulty = self._assess_question_difficulty(question, question_type)
                appropriate = self._is_appropriate_for_experience(difficulty, experience_years)
                
                rated_questions[question_type].append({
                    "question": question,
                    "difficulty": difficulty,
                    "appropriate": appropriate,
                    "suggested_time": self._suggest_answer_time(difficulty)
                })
        
        return rated_questions
    
    def _assess_question_difficulty(self, question: str, question_type: str) -> str:
        """Assess the difficulty level of a question"""
        
        question_lower = question.lower()
        
        # Keywords that indicate difficulty levels
        beginner_keywords = ['what is', 'define', 'explain', 'basic', 'simple', 'introduction']
        intermediate_keywords = ['how do you', 'describe', 'compare', 'implement', 'design']
        advanced_keywords = ['optimize', 'scale', 'architect', 'complex', 'advanced', 'performance', 'security']
        
        advanced_score = sum(1 for keyword in advanced_keywords if keyword in question_lower)
        intermediate_score = sum(1 for keyword in intermediate_keywords if keyword in question_lower)
        beginner_score = sum(1 for keyword in beginner_keywords if keyword in question_lower)
        
        if advanced_score > 0:
            return "Advanced"
        elif intermediate_score > beginner_score:
            return "Intermediate"
        else:
            return "Beginner"
    
    def _is_appropriate_for_experience(self, difficulty: str, experience_years: int) -> bool:
        """Check if a question difficulty is appropriate for the candidate's experience"""
        
        if experience_years <= 2:
            return difficulty in ["Beginner", "Intermediate"]
        elif experience_years <= 5:
            return difficulty in ["Intermediate", "Advanced"]
        else:
            return True  # Senior candidates should handle all difficulty levels
    
    def _suggest_answer_time(self, difficulty: str) -> str:
        """Suggest appropriate time for answering based on difficulty"""
        
        time_mapping = {
            "Beginner": "2-3 minutes",
            "Intermediate": "3-5 minutes",
            "Advanced": "5-7 minutes"
        }
        
        return time_mapping.get(difficulty, "3-5 minutes")

# Test function
def test_question_generator():
    """Test the question generator with sample data"""
    
    sample_resume = {
        'name': 'John Doe',
        'skills': ['Python', 'JavaScript', 'React'],
        'experience_years': 3,
        'education_level': 'Bachelor'
    }
    
    sample_jd = "We are looking for a Frontend Developer with React experience."
    
    sample_match_analysis = {
        'match_score': 85,
        'strengths': ['Strong React skills', 'Good JavaScript knowledge'],
        'gaps': ['Limited backend experience']
    }
    
    generator = QuestionGeneratorAgent()
    questions = generator._generate_with_templates(sample_resume, sample_jd)
    
    print("Question Generator test:")
    print(f"Technical questions: {len(questions['technical'])}")
    print(f"Behavioral questions: {len(questions['behavioral'])}")
    print(f"Sample technical: {questions['technical'][0]}")
    print(f"Sample behavioral: {questions['behavioral'][0]}")

if __name__ == "__main__":
    test_question_generator()