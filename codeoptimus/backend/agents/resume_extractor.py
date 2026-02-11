# agents/resume_extractor.py
import re
import json
from typing import Dict, List, Any, Optional
from groq import Groq
import os

class ResumeExtractorAgent:
    """Agent responsible for parsing and extracting structured information from resumes"""
    
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
    
    def extract_resume_info(self, resume_text: str) -> Dict[str, Any]:
        """
        Extract structured information from resume text
        
        Args:
            resume_text: Raw resume text
            
        Returns:
            dict: Structured resume information
        """
        
        try:
            # Use LLM for structured extraction
            llm_extraction = self._extract_with_llm(resume_text)
            
            # Combine with rule-based extraction for validation
            rule_based_extraction = self._extract_with_rules(resume_text)
            
            # Merge results, preferring LLM results but filling gaps with rules
            final_extraction = self._merge_extractions(llm_extraction, rule_based_extraction)
            
            return final_extraction
        
        except Exception as e:
            print(f"Error in resume extraction: {e}")
            # Fallback to rule-based extraction only
            return self._extract_with_rules(resume_text)
    
    def _extract_with_llm(self, resume_text: str) -> Dict[str, Any]:
        """Use LLM to extract structured information"""
        
        extraction_prompt = f"""
        Please extract the following information from this resume text and return it as a JSON object:

        Required fields:
        - name: Full name of the candidate
        - email: Email address
        - phone: Phone number
        - experience_years: Total years of experience (as integer)
        - skills: List of technical skills
        - education_level: Highest education level (e.g., "Bachelor's", "Master's", "PhD")
        - education_details: List of education entries with degree, institution, year
        - work_experience: List of work experience entries with company, role, duration
        - certifications: List of certifications (if any)
        - summary: Brief professional summary

        Resume text:
        {resume_text}

        Return ONLY valid JSON, no other text.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert resume parser. Extract information accurately and return only valid JSON."},
                    {"role": "user", "content": extraction_prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            result = response.choices[0].message.content.strip()
            
            # Clean up the response in case it has markdown formatting
            if result.startswith("```json"):
                result = result[7:]
            if result.startswith("```"):
                result = result[3:]
            if result.endswith("```"):
                result = result[:-3]
            
            return json.loads(result)
        
        except Exception as e:
            print(f"LLM extraction failed: {e}")
            return {}
    
    def _extract_with_rules(self, resume_text: str) -> Dict[str, Any]:
        """Rule-based extraction as fallback/validation"""
        
        result = {
            "name": self._extract_name(resume_text),
            "email": self._extract_email(resume_text),
            "phone": self._extract_phone(resume_text),
            "experience_years": self._estimate_experience_years(resume_text),
            "skills": self._extract_skills(resume_text),
            "education_level": self._extract_education_level(resume_text),
            "education_details": self._extract_education_details(resume_text),
            "work_experience": self._extract_work_experience(resume_text),
            "certifications": self._extract_certifications(resume_text),
            "summary": self._extract_summary(resume_text)
        }
        
        return result
    
    def _extract_name(self, text: str) -> str:
        """Extract candidate name from resume"""
        lines = text.split('\n')[:5]  # Check first 5 lines
        
        for line in lines:
            line = line.strip()
            # Skip empty lines and common headers
            if not line or line.lower() in ['resume', 'cv', 'curriculum vitae']:
                continue
            
            # Look for name patterns (2-4 words, mostly alphabetic)
            words = line.split()
            if 2 <= len(words) <= 4 and all(word.replace('.', '').isalpha() for word in words):
                return line
        
        return "Unknown"
    
    def _extract_email(self, text: str) -> str:
        """Extract email address"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else ""
    
    def _extract_phone(self, text: str) -> str:
        """Extract phone number"""
        phone_patterns = [
            r'\+?1?[-.\s]?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
            r'\+?[0-9]{1,3}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}'
        ]
        
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return ''.join(matches[0]) if isinstance(matches[0], tuple) else matches[0]
        
        return ""
    
    def _estimate_experience_years(self, text: str) -> int:
        """Estimate years of experience"""
        # Look for explicit mentions
        exp_patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'(\d+)\+?\s*years?\s*experience',
            r'experience.*?(\d+)\+?\s*years?'
        ]
        
        for pattern in exp_patterns:
            matches = re.findall(pattern, text.lower())
            if matches:
                return int(matches[0])
        
        # Estimate from work history dates
        year_pattern = r'\b(19|20)\d{2}\b'
        years = [int(year) for year in re.findall(year_pattern, text)]
        
        if len(years) >= 2:
            return max(years) - min(years)
        
        return 0
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract technical skills"""
        # Common skill keywords
        skill_keywords = [
            'python', 'java', 'javascript', 'react', 'node.js', 'sql', 'mongodb',
            'aws', 'azure', 'docker', 'kubernetes', 'git', 'machine learning',
            'data science', 'html', 'css', 'angular', 'vue.js', 'c++', 'c#',
            'tensorflow', 'pytorch', 'pandas', 'numpy', 'flask', 'django',
            'rest api', 'graphql', 'microservices', 'agile', 'scrum'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        # Look for skills section
        skills_section_pattern = r'(?i)skills?:?\s*([^\n]+(?:\n[^\n]+)*?)(?=\n\s*[A-Z]|\n\s*$|$)'
        skills_match = re.search(skills_section_pattern, text)
        
        if skills_match:
            skills_text = skills_match.group(1)
            # Extract comma-separated or bullet-pointed skills
            additional_skills = re.findall(r'[•\-*]?\s*([A-Za-z0-9+#\.\s]{2,20})', skills_text)
            found_skills.extend([skill.strip() for skill in additional_skills if skill.strip()])
        
        # Remove duplicates and return
        return list(set(found_skills))
    
    def _extract_education_level(self, text: str) -> str:
        """Extract highest education level"""
        education_levels = {
            'phd': ['ph.d', 'phd', 'doctorate', 'doctoral'],
            'master': ['master', 'mba', 'ms', 'm.s', 'ma', 'm.a'],
            'bachelor': ['bachelor', 'ba', 'b.a', 'bs', 'b.s', 'be', 'b.e'],
            'associate': ['associate', 'aa', 'as'],
            'high school': ['high school', 'secondary school', 'diploma']
        }
        
        text_lower = text.lower()
        
        for level, keywords in education_levels.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return level.title()
        
        return "Unknown"
    
    def _extract_education_details(self, text: str) -> List[Dict[str, str]]:
        """Extract detailed education information"""
        # This is a simplified implementation
        education_pattern = r'(?i)(bachelor|master|phd|b\.?[sa]|m\.?[sa]|ph\.?d).*?(?:in\s+)?([a-z\s]+).*?(\d{4})?'
        matches = re.findall(education_pattern, text)
        
        education_details = []
        for degree, field, year in matches:
            education_details.append({
                'degree': degree,
                'field': field.strip(),
                'year': year if year else 'Unknown'
            })
        
        return education_details
    
    def _extract_work_experience(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience details"""
        # Simple pattern matching for work experience
        experience_entries = []
        
        # Look for company/role patterns
        job_pattern = r'(?i)(.*?)\s*[-–—]\s*(.*?)\s*(?:\(|\|)?\s*(\d{4})\s*[-–—]?\s*(\d{4}|present)?'
        matches = re.findall(job_pattern, text)
        
        for match in matches:
            if len(match) >= 3:
                experience_entries.append({
                    'role': match[0].strip(),
                    'company': match[1].strip(),
                    'start_year': match[2],
                    'end_year': match[3] if len(match) > 3 else 'Present'
                })
        
        return experience_entries[:5]  # Limit to 5 most recent
    
    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications"""
        cert_keywords = [
            'aws certified', 'azure certified', 'google cloud', 'pmp', 'cissp',
            'certified', 'certification', 'scrum master', 'agile'
        ]
        
        text_lower = text.lower()
        certifications = []
        
        for keyword in cert_keywords:
            if keyword in text_lower:
                # Try to extract the full certification name
                pattern = rf'({keyword}[^.\n]*)'
                matches = re.findall(pattern, text_lower)
                if matches:
                    certifications.extend(matches)
        
        return list(set(certifications))
    
    def _extract_summary(self, text: str) -> str:
        """Extract professional summary"""
        summary_patterns = [
            r'(?i)summary:?\s*([^\n]+(?:\n[^\n]+)*?)(?=\n\s*[A-Z]|\n\s*$|$)',
            r'(?i)objective:?\s*([^\n]+(?:\n[^\n]+)*?)(?=\n\s*[A-Z]|\n\s*$|$)',
            r'(?i)profile:?\s*([^\n]+(?:\n[^\n]+)*?)(?=\n\s*[A-Z]|\n\s*$|$)'
        ]
        
        for pattern in summary_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        # If no explicit summary, take first paragraph
        paragraphs = text.split('\n\n')
        if len(paragraphs) > 1:
            return paragraphs[1][:200] + "..." if len(paragraphs[1]) > 200 else paragraphs[1]
        
        return ""
    
    def _merge_extractions(self, llm_result: Dict[str, Any], rule_result: Dict[str, Any]) -> Dict[str, Any]:
        """Merge LLM and rule-based extraction results"""
        merged = {}
        
        for key in rule_result.keys():
            # Prefer LLM result if available and not empty
            if key in llm_result and llm_result[key]:
                merged[key] = llm_result[key]
            else:
                merged[key] = rule_result[key]
        
        # Add any additional keys from LLM result
        for key, value in llm_result.items():
            if key not in merged:
                merged[key] = value
        
        return merged
    
    def validate_extraction(self, extracted_info: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean extracted information"""
        
        # Ensure required fields exist
        required_fields = ['name', 'email', 'phone', 'experience_years', 'skills', 'education_level']
        
        for field in required_fields:
            if field not in extracted_info:
                extracted_info[field] = "" if field != 'skills' else []
        
        # Clean up skills list
        if isinstance(extracted_info['skills'], list):
            extracted_info['skills'] = [skill.strip() for skill in extracted_info['skills'] if skill.strip()]
        
        # Ensure experience_years is integer
        try:
            extracted_info['experience_years'] = int(extracted_info['experience_years'])
        except (ValueError, TypeError):
            extracted_info['experience_years'] = 0
        
        return extracted_info

# Test function
def test_resume_extractor():
    """Test the resume extractor with sample data"""
    
    sample_resume = """
    John Doe
    Software Engineer
    john.doe@email.com | (555) 123-4567
    
    SUMMARY
    Experienced software engineer with 5+ years of experience in full-stack development.
    
    SKILLS
    Python, JavaScript, React, Node.js, AWS, Docker, SQL
    
    EXPERIENCE
    Senior Software Engineer - Tech Corp (2020-Present)
    Software Engineer - StartupCo (2018-2020)
    
    EDUCATION
    Bachelor of Science in Computer Science - University XYZ (2018)
    """
    
    extractor = ResumeExtractorAgent()
    result = extractor._extract_with_rules(sample_resume)
    
    print("Resume extraction test:")
    print(f"Name: {result['name']}")
    print(f"Email: {result['email']}")
    print(f"Skills: {result['skills']}")
    print(f"Experience: {result['experience_years']} years")

if __name__ == "__main__":
    test_resume_extractor()