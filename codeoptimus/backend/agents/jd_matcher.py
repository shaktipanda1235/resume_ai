# agents/jd_matcher.py
import re
import json
from typing import Dict, List, Any, Set
from groq import Groq
import os
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Dict, Any, List
import re

# class JDMatcherAgent:
#     """Agent responsible for matching resumes against job descriptions"""
    
#     def __init__(self, api_key: str):
#         self.client = Groq(api_key=api_key)
#         self.model = "llama-3.3-70b-versatile"
    
#     def match_resume_to_jd(self, resume_info: Dict[str, Any], jd_text: str) -> Dict[str, Any]:
#         """
#         Match resume against job description and provide analysis
        
#         Args:
#             resume_info: Structured resume information
#             jd_text: Job description text
            
#         Returns:
#             dict: Match analysis results
#         """
        
#         try:
#             # Extract JD requirements
#             jd_requirements = self._parse_job_description(jd_text)
            
#             # Calculate match score using multiple methods
#             llm_analysis = self._get_llm_match_analysis(resume_info, jd_text)
#             rule_based_score = self._calculate_rule_based_score(resume_info, jd_requirements)
            
#             # Combine analyses
#             final_analysis = self._combine_match_analyses(llm_analysis, rule_based_score, jd_requirements)
            
#             return final_analysis
        
#         except Exception as e:
#             print(f"Error in JD matching: {e}")
#             # Fallback to basic analysis
#             return self._basic_match_analysis(resume_info, jd_text)
    
#     def _parse_job_description(self, jd_text: str) -> Dict[str, Any]:
#         """Parse job description to extract requirements"""
        
#         requirements = {
#             'required_skills': self._extract_required_skills(jd_text),
#             'preferred_skills': self._extract_preferred_skills(jd_text),
#             'experience_years': self._extract_required_experience(jd_text),
#             'education_requirements': self._extract_education_requirements(jd_text),
#             'job_title': self._extract_job_title(jd_text),
#             'key_responsibilities': self._extract_responsibilities(jd_text)
#         }
        
#         return requirements
    
#     def _extract_required_skills(self, jd_text: str) -> List[str]:
#         """Extract required skills from job description"""
        
#         # Common technical skills patterns
#         skill_patterns = [
#             r'(?i)(?:required|must have|essential).*?skills?:?\s*([^.]+)',
#             r'(?i)requirements?:?\s*([^.]+)',
#             r'(?i)(?:proficiency|experience)\s+(?:in|with)\s+([^.]+)'
#         ]
        
#         skills = set()
        
#         # Extract using patterns
#         for pattern in skill_patterns:
#             matches = re.findall(pattern, jd_text)
#             for match in matches:
#                 # Split by common separators
#                 skill_items = re.split(r'[,;•\-\n]', match)
#                 for item in skill_items:
#                     item = item.strip()
#                     if len(item) > 2 and len(item) < 30:  # Reasonable skill name length
#                         skills.add(item)
        
#         # Common technology keywords
#         tech_keywords = [
#             'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
#             'sql', 'mongodb', 'postgresql', 'mysql', 'aws', 'azure', 'gcp',
#             'docker', 'kubernetes', 'git', 'jenkins', 'terraform', 'ansible',
#             'machine learning', 'data science', 'artificial intelligence',
#             'html', 'css', 'typescript', 'c++', 'c#', 'golang', 'rust',
#             'django', 'flask', 'spring', 'express', 'rest api', 'graphql'
#         ]
        
#         jd_lower = jd_text.lower()
#         for keyword in tech_keywords:
#             if keyword in jd_lower:
#                 skills.add(keyword.title())
        
#         return list(skills)
    
#     def _extract_preferred_skills(self, jd_text: str) -> List[str]:
#         """Extract preferred/nice-to-have skills"""
        
#         preferred_patterns = [
#             r'(?i)(?:preferred|nice to have|bonus|plus).*?:?\s*([^.]+)',
#             r'(?i)(?:would be|is a) (?:plus|bonus|advantage).*?:?\s*([^.]+)'
#         ]
        
#         skills = set()
        
#         for pattern in preferred_patterns:
#             matches = re.findall(pattern, jd_text)
#             for match in matches:
#                 skill_items = re.split(r'[,;•\-\n]', match)
#                 for item in skill_items:
#                     item = item.strip()
#                     if len(item) > 2 and len(item) < 30:
#                         skills.add(item)
        
#         return list(skills)
    
#     def _extract_required_experience(self, jd_text: str) -> int:
#         """Extract required years of experience"""
        
#         exp_patterns = [
#             r'(\d+)\+?\s*years?\s*of\s*experience',
#             r'(\d+)\+?\s*years?\s*experience',
#             r'minimum\s*(\d+)\s*years?',
#             r'at\s*least\s*(\d+)\s*years?'
#         ]
        
#         for pattern in exp_patterns:
#             matches = re.findall(pattern, jd_text.lower())
#             if matches:
#                 return int(matches[0])
        
#         return 0
    
#     def _extract_education_requirements(self, jd_text: str) -> str:
#         """Extract education requirements"""
        
#         education_patterns = [
#             r'(?i)(bachelor|master|phd|doctorate).*?(?:degree|in)',
#             r'(?i)(b\.?[sa]|m\.?[sa]|ph\.?d).*?(?:degree|in)',
#             r'(?i)degree.*?(bachelor|master|phd)'
#         ]
        
#         for pattern in education_patterns:
#             matches = re.findall(pattern, jd_text)
#             if matches:
#                 return matches[0].title()
        
#         return "Unknown"
    
#     def _extract_job_title(self, jd_text: str) -> str:
#         """Extract job title from JD"""
        
#         # Look for title patterns in the first few lines
#         lines = jd_text.split('\n')[:5]
        
#         title_keywords = [
#             'engineer', 'developer', 'analyst', 'manager', 'director',
#             'lead', 'senior', 'junior', 'intern', 'specialist', 'consultant'
#         ]
        
#         for line in lines:
#             line_lower = line.lower()
#             if any(keyword in line_lower for keyword in title_keywords):
#                 return line.strip()
        
#         return "Unknown Position"
    
#     def _extract_responsibilities(self, jd_text: str) -> List[str]:
#         """Extract key responsibilities"""
        
#         responsibility_patterns = [
#             r'(?i)(?:responsibilities|duties|role).*?:([^.]+(?:\.[^.]+)*)',
#             r'(?i)you will.*?:([^.]+(?:\.[^.]+)*)',
#             r'(?i)the candidate will([^.]+(?:\.[^.]+)*)'
#         ]
        
#         responsibilities = []
        
#         for pattern in responsibility_patterns:
#             matches = re.findall(pattern, jd_text)
#             for match in matches:
#                 # Split by bullet points or line breaks
#                 items = re.split(r'[•\-*\n]', match)
#                 for item in items:
#                     item = item.strip()
#                     if len(item) > 10:  # Meaningful responsibility length
#                         responsibilities.append(item)
        
#         return responsibilities[:5]  # Top 5 responsibilities
    
#     def _get_llm_match_analysis(self, resume_info: Dict[str, Any], jd_text: str) -> Dict[str, Any]:
#         """Use LLM to analyze resume-JD match"""
        
#         match_prompt = f"""
#         Analyze how well this candidate's resume matches the job description.
        
#         Resume Information:
#         - Name: {resume_info.get('name', 'Unknown')}
#         - Experience: {resume_info.get('experience_years', 0)} years
#         - Skills: {', '.join(resume_info.get('skills', []))}
#         - Education: {resume_info.get('education_level', 'Unknown')}
        
#         Job Description:
#         {jd_text[:1000]}...
        
#         Please provide analysis in the following JSON format:
#         {{
#             "match_score": <integer 0-100>,
#             "summary": "<brief match summary>",
#             "strengths": ["<strength1>", "<strength2>", ...],
#             "gaps": ["<gap1>", "<gap2>", ...],
#             "recommendations": ["<rec1>", "<rec2>", ...]
#         }}
        
#         Return ONLY valid JSON.
#         """
        
#         try:
#             response = self.client.chat.completions.create(
#                 model=self.model,
#                 messages=[
#                     {"role": "system", "content": "You are an expert recruiter analyzing candidate-job fit. Provide accurate, helpful analysis."},
#                     {"role": "user", "content": match_prompt}
#                 ],
#                 temperature=0.2,
#                 max_tokens=800
#             )
            
#             result = response.choices[0].message.content.strip()
            
#             # Clean up response
#             if result.startswith("```json"):
#                 result = result[7:]
#             if result.endswith("```"):
#                 result = result[:-3]
            
#             return json.loads(result)
        
#         except Exception as e:
#             print(f"LLM match analysis failed: {e}")
#             return {}
    
#     def _calculate_rule_based_score(self, resume_info: Dict[str, Any], jd_requirements: Dict[str, Any]) -> Dict[str, Any]:
#         """Calculate match score using rule-based approach"""
        
#         total_score = 0
#         max_score = 0
#         analysis = {
#             "skill_matches": [],
#             "skill_gaps": [],
#             "experience_match": False,
#             "education_match": False
#         }
        
#         # Skill matching (40% weight)
#         candidate_skills = [skill.lower() for skill in resume_info.get('skills', [])]
#         required_skills = [skill.lower() for skill in jd_requirements.get('required_skills', [])]
#         preferred_skills = [skill.lower() for skill in jd_requirements.get('preferred_skills', [])]
        
#         skill_score = 0
#         skill_max = len(required_skills) * 2 + len(preferred_skills)  # Required skills worth double
        
#         for skill in required_skills:
#             if any(skill in candidate_skill or candidate_skill in skill for candidate_skill in candidate_skills):
#                 skill_score += 2
#                 analysis["skill_matches"].append(skill)
#             else:
#                 analysis["skill_gaps"].append(skill)
        
#         for skill in preferred_skills:
#             if any(skill in candidate_skill or candidate_skill in skill for candidate_skill in candidate_skills):
#                 skill_score += 1
#                 analysis["skill_matches"].append(skill)
        
#         total_score += skill_score * 0.4
#         max_score += skill_max * 0.4
        
#         # Experience matching (30% weight)
#         candidate_exp = resume_info.get('experience_years', 0)
#         required_exp = jd_requirements.get('experience_years', 0)
        
#         if candidate_exp >= required_exp:
#             exp_score = 1.0
#             analysis["experience_match"] = True
#         elif candidate_exp >= required_exp * 0.8:  # 80% of required experience
#             exp_score = 0.8
#         elif candidate_exp >= required_exp * 0.6:  # 60% of required experience
#             exp_score = 0.6
#         else:
#             exp_score = 0.4
        
#         total_score += exp_score * 0.3
#         max_score += 0.3
        
#         # Education matching (20% weight)
#         education_levels = {'high school': 1, 'associate': 2, 'bachelor': 3, 'master': 4, 'phd': 5}
        
#         candidate_edu = resume_info.get('education_level', '').lower()
#         required_edu = jd_requirements.get('education_requirements', '').lower()
        
#         candidate_edu_level = education_levels.get(candidate_edu, 0)
#         required_edu_level = education_levels.get(required_edu, 0)
        
#         if candidate_edu_level >= required_edu_level:
#             edu_score = 1.0
#             analysis["education_match"] = True
#         else:
#             edu_score = candidate_edu_level / max(required_edu_level, 1) if required_edu_level > 0 else 0.5
        
#         total_score += edu_score * 0.2
#         max_score += 0.2
        
#         # Miscellaneous factors (10% weight)
#         misc_score = 0.5  # Default moderate score
#         total_score += misc_score * 0.1
#         max_score += 0.1
        
#         # Calculate final percentage
#         final_score = int((total_score / max_score) * 100) if max_score > 0 else 0
        
#         return {
#             "rule_based_score": final_score,
#             "skill_analysis": analysis
#         }
    
#     def _combine_match_analyses(self, llm_analysis: Dict[str, Any], rule_analysis: Dict[str, Any], jd_requirements: Dict[str, Any]) -> Dict[str, Any]:
#         """Combine LLM and rule-based analyses"""
        
#         # Use LLM score if available, otherwise use rule-based
#         match_score = llm_analysis.get('match_score', rule_analysis.get('rule_based_score', 0))
        
#         # Combine strengths and gaps
#         strengths = llm_analysis.get('strengths', [])
#         if rule_analysis.get('skill_analysis', {}).get('skill_matches'):
#             strengths.extend([f"Strong in {skill}" for skill in rule_analysis['skill_analysis']['skill_matches'][:3]])
        
#         gaps = llm_analysis.get('gaps', [])
#         if rule_analysis.get('skill_analysis', {}).get('skill_gaps'):
#             gaps.extend([f"Missing {skill}" for skill in rule_analysis['skill_analysis']['skill_gaps'][:3]])
        
#         # Generate summary
#         summary = llm_analysis.get('summary', self._generate_summary(match_score, strengths, gaps))
        
#         return {
#             "match_score": match_score,
#             "summary": summary,
#             "strengths": list(set(strengths))[:5],  # Remove duplicates, limit to 5
#             "gaps": list(set(gaps))[:5],
#             "recommendations": llm_analysis.get('recommendations', []),
#             "jd_requirements": jd_requirements
#         }
    
#     def _generate_summary(self, score: int, strengths: List[str], gaps: List[str]) -> str:
#         """Generate a match summary based on score and analysis"""
        
#         if score >= 80:
#             match_level = "excellent"
#         elif score >= 60:
#             match_level = "good"
#         elif score >= 40:
#             match_level = "moderate"
#         else:
#             match_level = "poor"
        
#         summary = f"This candidate shows a {match_level} match ({score}%) for the position. "
        
#         if strengths:
#             summary += f"Key strengths include {', '.join(strengths[:2])}. "
        
#         if gaps:
#             summary += f"Areas for development include {', '.join(gaps[:2])}."
        
#         return summary
    
#     def _basic_match_analysis(self, resume_info: Dict[str, Any], jd_text: str) -> Dict[str, Any]:
#         """Fallback basic analysis when other methods fail"""
        
#         # Simple keyword matching
#         resume_text = ' '.join([
#             resume_info.get('name', ''),
#             ' '.join(resume_info.get('skills', [])),
#             str(resume_info.get('experience_years', 0))
#         ]).lower()
        
#         jd_lower = jd_text.lower()
        
#         # Count common keywords
#         common_keywords = ['python', 'java', 'sql', 'javascript', 'experience', 'software', 'development']
#         matches = sum(1 for keyword in common_keywords if keyword in resume_text and keyword in jd_lower)
        
#         score = min(int((matches / len(common_keywords)) * 100), 100)
        
#         return {
#             "match_score": score,
#             "summary": f"Basic analysis shows {score}% compatibility based on keyword matching.",
#             "strengths": ["Keyword alignment detected"],
#             "gaps": ["Detailed analysis unavailable"],
#             "recommendations": ["Manual review recommended"]
#         }


class JDMatcherAgent:
    """Agent responsible for matching resumes against job descriptions"""
    
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
        # Initialize TF-IDF vectorizer for cosine similarity
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            lowercase=True
        )
    
    def match_resume_to_jd(self, resume_info: Dict[str, Any], jd_text: str) -> Dict[str, Any]:
        """
        Match resume against job description and provide analysis
        
        Args:
            resume_info: Structured resume information
            jd_text: Job description text
            
        Returns:
            dict: Match analysis results
        """
        
        try:
            # Extract JD requirements
            jd_requirements = self._parse_job_description(jd_text)
            
            # Calculate match score using multiple methods
            llm_analysis = self._get_llm_match_analysis(resume_info, jd_text)
            rule_based_score = self._calculate_rule_based_score(resume_info, jd_requirements)
            cosine_similarity_score = self._calculate_cosine_similarity(resume_info, jd_text)
            
            # Combine analyses
            final_analysis = self._combine_match_analyses(
                llm_analysis, 
                rule_based_score, 
                cosine_similarity_score,
                jd_requirements
            )
            
            return final_analysis
        
        except Exception as e:
            print(f"Error in JD matching: {e}")
            # Fallback to basic analysis
            return self._basic_match_analysis(resume_info, jd_text)
    
    def _calculate_cosine_similarity(self, resume_info: Dict[str, Any], jd_text: str) -> Dict[str, Any]:
        """
        Calculate cosine similarity between resume and job description
        
        Args:
            resume_info: Structured resume information
            jd_text: Job description text
            
        Returns:
            dict: Cosine similarity analysis results
        """
        try:
            # Prepare resume text
            resume_text = self._prepare_resume_text(resume_info)

            # Prepare JD text (clean and preprocess)
            clean_jd_text = self._preprocess_text(jd_text)
            clean_resume_text = self._preprocess_text(resume_text)
            
            # Create TF-IDF vectors
            tfidf_matrix = self.vectorizer.fit_transform([clean_resume_text, clean_jd_text])
            
            
            # Calculate cosine similarity
            similarity_matrix = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            similarity_score = similarity_matrix[0][0]

            # Convert to percentage
            similarity_percentage = int(similarity_score * 100)
            
            # Get top matching terms
            feature_names = self.vectorizer.get_feature_names_out()
            resume_vector = tfidf_matrix[0].toarray()[0]
            jd_vector = tfidf_matrix[1].toarray()[0]
            
            # Find common important terms
            common_terms = self._find_common_important_terms(
                feature_names, resume_vector, jd_vector
            )
            
            return {
                "cosine_similarity_score": similarity_percentage,
                "similarity_raw": similarity_score,
                "common_terms": common_terms,
                "analysis_method": "tf_idf_cosine"
            }
            
        except Exception as e:
            print(f"Error calculating cosine similarity: {e}")
            return {
                "cosine_similarity_score": 0,
                "similarity_raw": 0.0,
                "common_terms": [],
                "analysis_method": "tf_idf_cosine",
                "error": str(e)
            }
    
    def _prepare_resume_text(self, resume_info: Dict[str, Any]) -> str:
        """
        Convert structured resume information to text format
        
        Args:
            resume_info: Structured resume data
            
        Returns:
            str: Concatenated resume text
        """
        text_parts = []
        
        # Add name
        if resume_info.get('name'):
            text_parts.append(resume_info['name'])
        
        # Add skills
        if resume_info.get('skills'):
            skills_text = ' '.join(resume_info['skills'])
            text_parts.append(skills_text)
        
        # Add experience information
        if resume_info.get('experience_years'):
            text_parts.append(f"{resume_info['experience_years']} years experience")
        
        # Add education
        if resume_info.get('education_level'):
            text_parts.append(resume_info['education_level'])
        
        # Add any additional text fields
        for field in ['summary', 'description', 'work_experience', 'projects']:
            if resume_info.get(field):
                if isinstance(resume_info[field], list):
                    text_parts.extend(resume_info[field])
                else:
                    text_parts.append(str(resume_info[field]))
        
        text_parts = [str(i) for i in text_parts]
        return ' '.join(text_parts)
    
    def _preprocess_text(self, text: str) -> str:
        """
        Clean and preprocess text for better similarity calculation
        
        Args:
            text: Raw text to preprocess
            
        Returns:
            str: Cleaned text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep alphanumeric and spaces
        text = re.sub(r'[^a-zA-Z0-9\s+#]', ' ', text)
        
        # Handle programming languages and technical terms
        # Replace common variations
        replacements = {
            'javascript': 'javascript js',
            'python': 'python py',
            'c++': 'cpp cplusplus',
            'c#': 'csharp dotnet',
            'node.js': 'nodejs node',
            'react.js': 'react reactjs',
            'vue.js': 'vue vuejs',
            'angular.js': 'angular angularjs'
        }
        
        for original, replacement in replacements.items():
            text = text.replace(original, replacement)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _find_common_important_terms(self, feature_names: np.ndarray, 
                                   resume_vector: np.ndarray, 
                                   jd_vector: np.ndarray, 
                                   top_n: int = 10) -> List[str]:
        """
        Find the most important common terms between resume and JD
        
        Args:
            feature_names: Array of feature names from TF-IDF
            resume_vector: TF-IDF vector for resume
            jd_vector: TF-IDF vector for JD
            top_n: Number of top terms to return
            
        Returns:
            list: Most important common terms
        """
        try:
            # Find terms that appear in both documents
            common_indices = np.where((resume_vector > 0) & (jd_vector > 0))[0]
            
            if len(common_indices) == 0:
                return []
            
            # Calculate importance score (product of TF-IDF scores)
            importance_scores = resume_vector[common_indices] * jd_vector[common_indices]
            
            # Get top terms
            top_indices = common_indices[np.argsort(importance_scores)[::-1][:top_n]]
            common_terms = [feature_names[i] for i in top_indices]
            
            return common_terms
            
        except Exception as e:
            print(f"Error finding common terms: {e}")
            return []
    
    def _combine_match_analyses(self, llm_analysis: Dict[str, Any], 
                              rule_analysis: Dict[str, Any], 
                              cosine_analysis: Dict[str, Any],
                              jd_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Combine LLM, rule-based, and cosine similarity analyses"""
        
        # Extract scores
        llm_score = llm_analysis.get('match_score', 0)
        rule_score = rule_analysis.get('rule_based_score', 0)
        cosine_score = cosine_analysis.get('cosine_similarity_score', 0)
        
        # Calculate weighted final score
        # LLM: 50%, Rule-based: 30%, Cosine similarity: 20%
        weights = {'llm': 0.5, 'rule': 0.3, 'cosine': 0.2}
        
        final_score = int(
            llm_score * weights['llm'] + 
            rule_score * weights['rule'] + 
            cosine_score * weights['cosine']
        )
        
        # Combine strengths and gaps
        strengths = llm_analysis.get('strengths', [])
        if rule_analysis.get('skill_analysis', {}).get('skill_matches'):
            strengths.extend([f"Strong in {skill}" for skill in rule_analysis['skill_analysis']['skill_matches'][:3]])
        
        # Add cosine similarity insights
        if cosine_analysis.get('common_terms'):
            strengths.append(f"Text similarity in: {', '.join(cosine_analysis['common_terms'][:3])}")
        
        gaps = llm_analysis.get('gaps', [])
        if rule_analysis.get('skill_analysis', {}).get('skill_gaps'):
            gaps.extend([f"Missing {skill}" for skill in rule_analysis['skill_analysis']['skill_gaps'][:3]])
        
        # Generate enhanced summary
        summary = self._generate_enhanced_summary(
            final_score, llm_score, rule_score, cosine_score, strengths, gaps
        )
        
        return {
            "match_score": final_score,
            "score_breakdown": {
                "llm_score": llm_score,
                "rule_based_score": rule_score,
                "cosine_similarity_score": cosine_score,
                "weights_used": weights
            },
            "summary": summary,
            "strengths": list(set(strengths))[:5],  # Remove duplicates, limit to 5
            "gaps": list(set(gaps))[:5],
            "recommendations": llm_analysis.get('recommendations', []),
            "jd_requirements": jd_requirements,
            "cosine_analysis": cosine_analysis
        }
    
    def _generate_enhanced_summary(self, final_score: int, llm_score: int, 
                                 rule_score: int, cosine_score: int,
                                 strengths: List[str], gaps: List[str]) -> str:
        """Generate an enhanced summary with multiple score insights"""
        
        if final_score >= 80:
            match_level = "excellent"
        elif final_score >= 60:
            match_level = "good"
        elif final_score >= 40:
            match_level = "moderate"
        else:
            match_level = "poor"
        
        summary = f"This candidate shows a {match_level} overall match ({final_score}%) for the position. "
        summary += f"Breakdown: AI analysis ({llm_score}%), Rule-based ({rule_score}%), Text similarity ({cosine_score}%). "
        
        if strengths:
            summary += f"Key strengths include {', '.join(strengths[:2])}. "
        
        if gaps:
            summary += f"Areas for development include {', '.join(gaps[:2])}."
        
        return summary

    # ... (rest of the existing methods remain unchanged)
    
    def _parse_job_description(self, jd_text: str) -> Dict[str, Any]:
        """Parse job description to extract requirements"""
        
        requirements = {
            'required_skills': self._extract_required_skills(jd_text),
            'preferred_skills': self._extract_preferred_skills(jd_text),
            'experience_years': self._extract_required_experience(jd_text),
            'education_requirements': self._extract_education_requirements(jd_text),
            'job_title': self._extract_job_title(jd_text),
            'key_responsibilities': self._extract_responsibilities(jd_text)
        }

        
        return requirements
    
        
    def _extract_required_skills(self, jd_text: str) -> List[str]:
        """Extract required skills from job description"""
        
        # Common technical skills patterns
        skill_patterns = [
            r'(?i)(?:required|must have|essential).*?skills?:?\s*([^.]+)',
            r'(?i)requirements?:?\s*([^.]+)',
            r'(?i)(?:proficiency|experience)\s+(?:in|with)\s+([^.]+)'
        ]
        
        skills = set()
        
        # Extract using patterns
        for pattern in skill_patterns:
            matches = re.findall(pattern, jd_text)
            for match in matches:
                # Split by common separators
                skill_items = re.split(r'[,;•\-\n]', match)
                for item in skill_items:
                    item = item.strip()
                    if len(item) > 2 and len(item) < 30:  # Reasonable skill name length
                        skills.add(item)
        
        # Common technology keywords
        tech_keywords = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
            'sql', 'mongodb', 'postgresql', 'mysql', 'aws', 'azure', 'gcp',
            'docker', 'kubernetes', 'git', 'jenkins', 'terraform', 'ansible',
            'machine learning', 'data science', 'artificial intelligence',
            'html', 'css', 'typescript', 'c++', 'c#', 'golang', 'rust',
            'django', 'flask', 'spring', 'express', 'rest api', 'graphql'
        ]
        
        jd_lower = jd_text.lower()
        for keyword in tech_keywords:
            if keyword in jd_lower:
                skills.add(keyword.title())
        
        return list(skills)
    
    def _extract_preferred_skills(self, jd_text: str) -> List[str]:
        """Extract preferred/nice-to-have skills"""
        
        preferred_patterns = [
            r'(?i)(?:preferred|nice to have|bonus|plus).*?:?\s*([^.]+)',
            r'(?i)(?:would be|is a) (?:plus|bonus|advantage).*?:?\s*([^.]+)'
        ]
        
        skills = set()
        
        for pattern in preferred_patterns:
            matches = re.findall(pattern, jd_text)
            for match in matches:
                skill_items = re.split(r'[,;•\-\n]', match)
                for item in skill_items:
                    item = item.strip()
                    if len(item) > 2 and len(item) < 30:
                        skills.add(item)
        
        return list(skills)
    

    def _extract_required_experience(self, jd_text: str) -> int:
        """Extract required years of experience"""
        
        exp_patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'(\d+)\+?\s*years?\s*experience',
            r'minimum\s*(\d+)\s*years?',
            r'at\s*least\s*(\d+)\s*years?'
        ]
        
        for pattern in exp_patterns:
            matches = re.findall(pattern, jd_text.lower())
            if matches:
                return int(matches[0])
        
        return 0
    
    def _extract_education_requirements(self, jd_text: str) -> str:
        """Extract education requirements"""
        
        education_patterns = [
            r'(?i)(bachelor|master|phd|doctorate).*?(?:degree|in)',
            r'(?i)(b\.?[sa]|m\.?[sa]|ph\.?d).*?(?:degree|in)',
            r'(?i)degree.*?(bachelor|master|phd)'
        ]
        
        for pattern in education_patterns:
            matches = re.findall(pattern, jd_text)
            if matches:
                return matches[0].title()
        
        return "Unknown"
    
    def _extract_job_title(self, jd_text: str) -> str:
        """Extract job title from JD"""
        
        # Look for title patterns in the first few lines
        lines = jd_text.split('\n')[:5]
        
        title_keywords = [
            'engineer', 'developer', 'analyst', 'manager', 'director',
            'lead', 'senior', 'junior', 'intern', 'specialist', 'consultant'
        ]
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in title_keywords):
                return line.strip()
        
        return "Unknown Position"
    
    def _extract_responsibilities(self, jd_text: str) -> List[str]:
        """Extract key responsibilities"""
        
        responsibility_patterns = [
            r'(?i)(?:responsibilities|duties|role).*?:([^.]+(?:\.[^.]+)*)',
            r'(?i)you will.*?:([^.]+(?:\.[^.]+)*)',
            r'(?i)the candidate will([^.]+(?:\.[^.]+)*)'
        ]
        
        responsibilities = []
        
        for pattern in responsibility_patterns:
            matches = re.findall(pattern, jd_text)
            for match in matches:
                # Split by bullet points or line breaks
                items = re.split(r'[•\-*\n]', match)
                for item in items:
                    item = item.strip()
                    if len(item) > 10:  # Meaningful responsibility length
                        responsibilities.append(item)
        
        return responsibilities[:5]  # Top 5 responsibilities
    

    def _calculate_rule_based_score(self, resume_info: Dict[str, Any], jd_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate match score using rule-based approach"""
        
        total_score = 0
        max_score = 0
        analysis = {
            "skill_matches": [],
            "skill_gaps": [],
            "experience_match": False,
            "education_match": False
        }
        
        # Skill matching (40% weight)
        candidate_skills = [skill.lower() for skill in resume_info.get('skills', [])]
        required_skills = [skill.lower() for skill in jd_requirements.get('required_skills', [])]
        preferred_skills = [skill.lower() for skill in jd_requirements.get('preferred_skills', [])]
        
        skill_score = 0
        skill_max = len(required_skills) * 2 + len(preferred_skills)  # Required skills worth double
        
        for skill in required_skills:
            if any(skill in candidate_skill or candidate_skill in skill for candidate_skill in candidate_skills):
                skill_score += 2
                analysis["skill_matches"].append(skill)
            else:
                analysis["skill_gaps"].append(skill)
        
        for skill in preferred_skills:
            if any(skill in candidate_skill or candidate_skill in skill for candidate_skill in candidate_skills):
                skill_score += 1
                analysis["skill_matches"].append(skill)
        
        total_score += skill_score * 0.4
        max_score += skill_max * 0.4
        
        # Experience matching (30% weight)
        candidate_exp = resume_info.get('experience_years', 0)
        required_exp = jd_requirements.get('experience_years', 0)
        
        if candidate_exp >= required_exp:
            exp_score = 1.0
            analysis["experience_match"] = True
        elif candidate_exp >= required_exp * 0.8:  # 80% of required experience
            exp_score = 0.8
        elif candidate_exp >= required_exp * 0.6:  # 60% of required experience
            exp_score = 0.6
        else:
            exp_score = 0.4
        
        total_score += exp_score * 0.3
        max_score += 0.3
        
        # Education matching (20% weight)
        education_levels = {'high school': 1, 'associate': 2, 'bachelor': 3, 'master': 4, 'phd': 5}
        
        candidate_edu = resume_info.get('education_level', '').lower()
        required_edu = jd_requirements.get('education_requirements', '').lower()
        
        candidate_edu_level = education_levels.get(candidate_edu, 0)
        required_edu_level = education_levels.get(required_edu, 0)
        
        if candidate_edu_level >= required_edu_level:
            edu_score = 1.0
            analysis["education_match"] = True
        else:
            edu_score = candidate_edu_level / max(required_edu_level, 1) if required_edu_level > 0 else 0.5
        
        total_score += edu_score * 0.2
        max_score += 0.2
        
        # Miscellaneous factors (10% weight)
        misc_score = 0.5  # Default moderate score
        total_score += misc_score * 0.1
        max_score += 0.1
        
        # Calculate final percentage
        final_score = int((total_score / max_score) * 100) if max_score > 0 else 0
        
        return {
            "rule_based_score": final_score,
            "skill_analysis": analysis
        }
    
    def _get_llm_match_analysis(self, resume_info: Dict[str, Any], jd_text: str) -> Dict[str, Any]:
        """Use LLM to analyze resume-JD match"""
        
        match_prompt = f"""
        Analyze how well this candidate's resume matches the job description.
        
        Resume Information:
        - Name: {resume_info.get('name', 'Unknown')}
        - Experience: {resume_info.get('experience_years', 0)} years
        - Skills: {', '.join(resume_info.get('skills', []))}
        - Education: {resume_info.get('education_level', 'Unknown')}
        
        Job Description:
        {jd_text[:1000]}...
        
        Please provide analysis in the following JSON format:
        {{
            "match_score": <integer 0-100>,
            "summary": "<brief match summary>",
            "strengths": ["<strength1>", "<strength2>", ...],
            "gaps": ["<gap1>", "<gap2>", ...],
            "recommendations": ["<rec1>", "<rec2>", ...]
        }}
        
        Return ONLY valid JSON.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert recruiter analyzing candidate-job fit. Provide accurate, helpful analysis."},
                    {"role": "user", "content": match_prompt}
                ],
                temperature=0.2,
                max_tokens=800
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
            print(f"LLM match analysis failed: {e}")
            return {}
  


    
    
# Test function
def test_jd_matcher():
    """Test the JD matcher with sample data"""
    
    from dotenv import load_dotenv
    import sys
    import os

    load_dotenv()
    groq_api_key = os.environ.get("GROQ_API_KEY")
    sample_resume = {
        'name': 'John Doe',
        'skills': ['Python', 'JavaScript', 'React', 'SQL'],
        'experience_years': 5,
        'education_level': 'Bachelor'
    }
    
    sample_jd = """
    Senior Software Engineer
    
    We are looking for a Senior Software Engineer with 3+ years of experience.
    
    Required Skills:
    - Python
    - JavaScript
    - SQL
    - React
    
    Preferred:
    - AWS experience
    - Docker knowledge
    """
    
    matcher = JDMatcherAgent(api_key=groq_api_key)
    jd_requirements = matcher._parse_job_description(sample_jd)
    rule_analysis = matcher._calculate_rule_based_score(sample_resume, jd_requirements)
    
    print("JD Matcher test:")
    print(f"Required skills: {jd_requirements['required_skills']}")
    print(f"Match score: {rule_analysis['rule_based_score']}%")

if __name__ == "__main__":
    test_jd_matcher()