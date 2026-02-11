
import streamlit as st
import requests
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
import time
import uuid

from jobs_data import PREDEFINED_JOBS


class ResumeScreeningApp:
    def __init__(self):
        # FastAPI backend URL - adjust this based on your setup
        self.api_base_url = "http://localhost:8000"
        
        # Initialize session state
        if 'session_id' not in st.session_state:
            st.session_state.session_id = None
        if 'processing_results' not in st.session_state:
            st.session_state.processing_results = None
        if 'resume_uploaded' not in st.session_state:
            st.session_state.resume_uploaded = False
        if 'analysis_complete' not in st.session_state:
            st.session_state.analysis_complete = False
        
    def run(self):
        st.set_page_config(
            page_title="ResumeIQ",
            page_icon="🤖",
            layout="wide"
        )
        
        st.title("⚡ ResumeIQ: Screen & Interview with AI")
        st.markdown("---")
        
        # Check API connection
        self.check_api_connection()
        
        # Sidebar for configuration and session management
        with st.sidebar:
            st.header("Configuration")
            
            # API Server URL
            api_url = st.text_input(
                "FastAPI Server URL", 
                value=self.api_base_url,
                help="URL of your FastAPI backend server"
            )
            if api_url != self.api_base_url:
                self.api_base_url = api_url.rstrip('/')
            
            st.markdown("---")
            
            # Job Management
            st.header("Job Management")
            # if st.button("📋 View Available Jobs"):
            #     self.show_available_jobs()
            
            if st.button("➕ Add New Job"):
                self.show_add_job_form()
            
            st.markdown("---")

            # Session Management
            st.header("Session Management")
            if st.session_state.session_id:
                st.success(f"Session: {st.session_state.session_id[:20]}...")
                
                # Session status
                status = self.get_session_status()
                if status:
                    st.write(f"**Status:** {status['status']}")
                    st.write(f"**Current Step:** {status['current_step']}")
                    if status['completed_steps']:
                        st.write(f"**Completed:** {len(status['completed_steps'])} steps")
                
                # Session actions
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🔄 New Session"):
                        self.create_new_session()
                with col2:
                    if st.button("🗑️ Delete Session"):
                        self.delete_current_session()
            else:
                st.info("No active session")
            
            
            
            # All Sessions
            if st.button("📋 View All Sessions"):
                self.show_all_sessions()
            
            st.markdown("---")
            st.markdown("### Instructions")
            st.markdown("""
            1. Ensure FastAPI server is running
            2. Upload a resume (PDF, DOCX, or TXT)
            3. Provide a job description
            4. Click 'Analyze' to get results
            5. Review generated interview questions
            """)
        
        # Main content area
        self.render_main_content()

    def show_available_jobs(self):
        """Display available predefined jobs"""
        st.markdown("### 📋 Available Job Positions")
        
        for job_id, job_data in PREDEFINED_JOBS.items():
            with st.expander(f"🏢 {job_data['title']} - {job_data['company']}"):
                st.markdown(f"**Company:** {job_data['company']}")
                st.markdown(f"**Title:** {job_data['title']}")
                st.markdown("**Description:**")
                st.text_area(
                    "Job Description", 
                    value=job_data['description'][:500] + "..." if len(job_data['description']) > 500 else job_data['description'],
                    height=200,
                    disabled=True,
                    key=f"job_desc_{job_id}"
                )
    
    def show_add_job_form(self):
        """Show form to add a new job to the database"""
        st.markdown("### ➕ Add New Job Position")
        
        with st.form("add_job_form"):
            job_id = st.text_input("Job ID (unique identifier)", placeholder="e.g., backend_engineer")
            job_title = st.text_input("Job Title", placeholder="e.g., Backend Engineer")
            company = st.text_input("Company Name", placeholder="e.g., TechCorp Inc")
            job_description = st.text_area("Job Description", height=300, placeholder="Enter complete job description...")
            
            submitted = st.form_submit_button("Add Job Position")
            
            if submitted:
                if job_id and job_title and company and job_description:
                    # In a real application, you would save this to a database
                    # For now, we'll just show a success message
                    st.success(f"Job position '{job_title}' would be added to the database!")
                    st.info("Note: In the current implementation, jobs are stored in memory. Consider implementing a persistent database for production use.")
                else:
                    st.error("Please fill in all fields")
    
    def generate_questions(self,jd_text: str, job_title: str = "", company: str = ""):
        """Generate interview questions based on existing analysis"""
        with st.spinner("Generating interview questions..."):
            # payload = {"session_id": st.session_state.session_id}
            payload = {
                "session_id": st.session_state.session_id,
                "job_description": {
                    "text": jd_text,
                    "title": job_title or None,
                    "company": company or None
                }
                    }
            
            response = requests.post(f"{self.api_base_url}/generate-questions", json=payload, timeout=120)
            if response.status_code == 200:
                data = response.json()
                # append questions into existing results
                if 'questions' not in st.session_state.processing_results:
                    st.session_state.processing_results['questions'] = None
                st.session_state.processing_results['questions'] = data['results']['questions']
                st.session_state.questions_generated = True
                st.success("Interview questions generated successfully!")
                st.rerun()
            else:
                st.error(f"Question generation failed: {response.text}")

    def check_api_connection(self):
        """Check if FastAPI server is running"""
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=5)
            if response.status_code == 200:
                st.sidebar.success("✅ API Server Connected")
                return True
            else:
                st.sidebar.error("❌ API Server Error")
                return False
        except requests.exceptions.RequestException:
            st.sidebar.error("❌ API Server Unavailable")
            st.sidebar.warning("Make sure your FastAPI server is running!")
            return False
    
       
    def render_main_content(self):
        """Render the main application content"""
        
        # Step 1: Resume Upload
        st.subheader("📥 Resume Upload")
        
        uploaded_file = st.file_uploader(
            "Choose a resume file",
            type=['pdf', 'docx', 'txt'],
            help="Upload PDF, DOCX, or TXT files"
        )
        
        if uploaded_file and not st.session_state.resume_uploaded:
            if st.button("📤 Upload Resume", type="primary"):
                self.upload_resume(uploaded_file)
        
        elif st.session_state.resume_uploaded:
            st.success(f"✅ Resume uploaded successfully!")
        
        st.markdown("---")
        
        # Step 2: Job Description (only show if resume is uploaded)
        if st.session_state.resume_uploaded:
            st.subheader("📂 JD Matcher")
            
            # Job Input Method Selection
            st.write("**Choose how to provide job details:**")

            # Custom CSS to increase font size and spacing for radio buttons
            st.markdown("""
                <style>
                div[role="radiogroup"] > label {
                    font-size: 18px;           /* Change font size */
                    margin-right: 30px !important;  /* Add horizontal spacing */
                    padding: 8px 12px;
                }
                </style>
            """, unsafe_allow_html=True)

            
            job_input_method = st.radio(
                "Job Input Method",
                ["📋 Select from predefined jobs", "✍️ Enter job description manually"],
                horizontal=True,
                label_visibility="collapsed"
            )
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                job_title = ""
                company = ""
                jd_text = ""
                
                if job_input_method == "📋 Select from predefined jobs":
                    st.write("**Select a predefined job position:**")
                    
                    # Create job options for selectbox
                    job_options = ["Select a job..."] + [
                        f"{job_data['title']} - {job_data['company']}" 
                        for job_data in PREDEFINED_JOBS.values()
                    ]
                    
                    selected_job = st.selectbox(
                        "Available Positions",
                        options=job_options,
                        index=0
                    )
                    
                    if selected_job != "Select a job...":
                        # Find the selected job data
                        selected_job_data = None
                        for job_id, job_data in PREDEFINED_JOBS.items():
                            if f"{job_data['title']} - {job_data['company']}" == selected_job:
                                selected_job_data = job_data
                                break
                        
                        if selected_job_data:
                            job_title = selected_job_data['title']
                            company = selected_job_data['company']
                            jd_text = selected_job_data['description']
                            
                            # Display job details
                            st.success(f"✅ Selected: **{job_title}** at **{company}**")
                            
                            with st.expander("📄 View Job Description"):
                                st.text_area(
                                    "Job Description Preview",
                                    value=jd_text,
                                    height=200,
                                    disabled=True,
                                    key="predefined_jd_preview"
                                )
                
                else:  # Manual input
                    job_title = st.text_input(
                        "Job Title (Optional)", 
                        placeholder="e.g., Senior Software Engineer"
                    )
                    company = st.text_input(
                        "Company (Optional)", 
                        placeholder="e.g., Tech Corp Inc."
                    )
                    jd_text = st.text_area(
                        "Job Description *",
                        height=200,
                        placeholder="Paste the complete job description here...",
                        key="manual_jd_input"
                    )
                
                # Initialize flag in session state
                if "jd_submitted" not in st.session_state:
                    st.session_state.jd_submitted = False
                
                # Only show button if not already clicked and JD is provided
                job_ready = bool(jd_text.strip())
                
                if not st.session_state.jd_submitted and job_ready:
                    if st.button("📤 Analyse JD", type="primary"):
                        st.session_state.jd_submitted = True
                        st.session_state.current_job_data = {
                            'title': job_title,
                            'company': company,
                            'description': jd_text,
                            'method': job_input_method
                        }
                        st.rerun()
                
                elif st.session_state.jd_submitted:
                    st.success("✅ Job description submitted successfully!")
                    
                    # Show current job info
                    if hasattr(st.session_state, 'current_job_data'):
                        job_data = st.session_state.current_job_data
                        st.info(f"**Current Job:** {job_data.get('title', 'N/A')} at {job_data.get('company', 'N/A')}")
                    
                    # Option to change job
                    if st.button("🔄 Change Job", help="Select a different job or modify job description"):
                        st.session_state.jd_submitted = False
                        if hasattr(st.session_state, 'current_job_data'):
                            delattr(st.session_state, 'current_job_data')
                        st.rerun()
                
                elif not job_ready:
                    st.info("💡 Please select a predefined job or enter a job description to continue")
            
            with col2:
                st.write("**Analysis Options:**")
                
                # Show available predefined jobs count
                if job_input_method == "📋 Select from predefined jobs":
                    st.metric("Available Jobs", len(PREDEFINED_JOBS))
                    
                    if st.button("👀 Preview All Jobs", help="View all available predefined jobs"):
                        with st.expander("📋 All Available Jobs", expanded=True):
                            for job_id, job_data in PREDEFINED_JOBS.items():
                                st.write(f"**{job_data['title']}** - {job_data['company']}")
                
                # Analysis button - only enabled when job is submitted
                analysis_ready = st.session_state.jd_submitted and hasattr(st.session_state, 'current_job_data')
                
                if st.button("🚀 Start Analysis", type="primary", disabled=not analysis_ready):
                    if analysis_ready:
                        job_data = st.session_state.current_job_data
                        self.analyze_match(
                            job_data['description'], 
                            job_data['title'], 
                            job_data['company']
                        )
                
                if st.session_state.analysis_complete:
                    if st.button("🔄 Retry Analysis"):
                        if analysis_ready:
                            job_data = st.session_state.current_job_data
                            self.analyze_match(
                                job_data['description'], 
                                job_data['title'], 
                                job_data['company']
                            )
                    
                    if st.button("📊 Refresh Results"):
                        self.load_results()
                
                # Quick Stats
                if analysis_ready:
                    st.markdown("---")
                    st.write("**Quick Info:**")
                    job_data = st.session_state.current_job_data
                    method_display = job_data['method'].split(' ', 1)[1] if ' ' in job_data['method'] else job_data['method']
                    st.write(f"📝 Method: {method_display}")
                    if job_data.get('title'):
                        st.write(f"💼 Role: {job_data['title']}")
                    if job_data.get('company'):
                        st.write(f"🏢 Company: {job_data['company']}")
        
        # Step 3: Results (only show if analysis is complete)
        if st.session_state.analysis_complete and st.session_state.processing_results:
            st.markdown("---")
            st.subheader("🧠 Interview Intelligence")
            self.display_results(st.session_state.processing_results, job_data)
    
    def create_new_session(self):
        """Create a new session"""
        st.session_state.session_id = None
        st.session_state.processing_results = None
        st.session_state.resume_uploaded = False
        st.session_state.analysis_complete = False
        st.rerun()
    
    def delete_current_session(self):
        """Delete current session"""
        if st.session_state.session_id:
            try:
                response = requests.delete(f"{self.api_base_url}/sessions/{st.session_state.session_id}")
                if response.status_code == 200:
                    st.success("Session deleted successfully!")
                    self.create_new_session()
                else:
                    st.error("Failed to delete session")
            except Exception as e:
                st.error(f"Error deleting session: {str(e)}")
    
    def show_all_sessions(self):
        """Display all active sessions"""
        try:
            response = requests.get(f"{self.api_base_url}/sessions")
            if response.status_code == 200:
                data = response.json()
                
                st.markdown("### All Active Sessions")
                if data['total_sessions'] == 0:
                    st.info("No active sessions found")
                else:
                    for session in data['sessions']:
                        with st.expander(f"Session: {session['session_id'][:20]}..."):
                            st.json(session)
            else:
                st.error("Failed to fetch sessions")
        except Exception as e:
            st.error(f"Error fetching sessions: {str(e)}")
    
    def get_session_status(self) -> Optional[Dict]:
        """Get current session status"""
        if not st.session_state.session_id:
            return None
        
        try:
            response = requests.get(f"{self.api_base_url}/status/{st.session_state.session_id}")
            if response.status_code == 200:
                return response.json()
        except Exception:
            pass
        return None
    
    def upload_resume(self, uploaded_file):
        """Upload resume to FastAPI"""
        with st.spinner("Uploading and processing resume..."):
            try:
                # Prepare the files for upload
                files = {
                    'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)
                }
                
                # Prepare form data
                data = {}
                if st.session_state.session_id:
                    data['session_id'] = st.session_state.session_id
                
                # Make request to FastAPI
                response = requests.post(
                    f"{self.api_base_url}/upload-resume",
                    files=files,
                    data=data,
                    timeout=60
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.session_state.session_id = result['session_id']
                    st.session_state.resume_uploaded = True
                    st.success("Resume uploaded successfully!")
                    st.rerun()
                else:
                    error_detail = response.json().get('detail', 'Unknown error') if response.content else 'Server error'
                    st.error(f"Upload failed: {error_detail}")
                    
            except requests.exceptions.Timeout:
                st.error("Upload timed out. Please try again.")
            except requests.exceptions.ConnectionError:
                st.error("Failed to connect to the API server.")
            except Exception as e:
                st.error(f"Upload error: {str(e)}")
    
    def show_resume_preview(self):
        """Show resume preview from current session"""
        try:
            response = requests.get(f"{self.api_base_url}/results/{st.session_state.session_id}")
            if response.status_code == 200:
                data = response.json()
                st.write("**Session Information:**")
                st.json(data.get('memory_stats', {}))
        except Exception as e:
            st.error(f"Error loading preview: {str(e)}")
    
    def analyze_resume(self, jd_text: str, job_title: str = "", company: str = ""):
        """Analyze resume against job description"""
        with st.spinner("Analyzing resume and generating questions..."):
            try:
                # Prepare request data
                request_data = {
                    "session_id": st.session_state.session_id,
                    "job_description": {
                        "text": jd_text,
                        "title": job_title if job_title else None,
                        "company": company if company else None
                    }
                }
                
                # Make request to FastAPI
                response = requests.post(
                    f"{self.api_base_url}/analyze",
                    json=request_data,
                    timeout=120
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result['success']:
                        st.session_state.processing_results = result['results']
                        st.session_state.analysis_complete = True
                        st.success("Analysis completed successfully!")
                        st.rerun()
                    else:
                        st.error(f"Analysis failed: {result.get('error', 'Unknown error')}")
                else:
                    error_detail = response.json().get('detail', 'Unknown error') if response.content else 'Server error'
                    st.error(f"Analysis failed: {error_detail}")
                    
            except requests.exceptions.Timeout:
                st.error("Analysis timed out. The process is taking longer than expected.")
            except requests.exceptions.ConnectionError:
                st.error("Failed to connect to the API server.")
            except Exception as e:
                st.error(f"Analysis error: {str(e)}")

    def analyze_match(self, jd_text: str, job_title: str = "", company: str = ""):
        """Analyze resume against job description (match only)"""
        with st.spinner("Analyzing resume match..."):
            payload = {
                "session_id": st.session_state.session_id,
                "job_description": {
                    "text": jd_text,
                    "title": job_title or None,
                    "company": company or None
                }
            }
            response = requests.post(f"{self.api_base_url}/analyze", json=payload, timeout=120)
            if response.status_code == 200:
                data = response.json()
                st.session_state.processing_results = data['results']
                st.session_state.analysis_complete = True
                st.success("JD matching completed successfully!")
                st.rerun()
            else:
                st.error(f"Match analysis failed: {response.text}")
    
    def load_results(self):
        """Load results from current session"""
        try:
            response = requests.get(f"{self.api_base_url}/results/{st.session_state.session_id}")
            if response.status_code == 200:
                data = response.json()
                st.session_state.processing_results = data['results']
                st.success("Results refreshed!")
                st.rerun()
            else:
                st.error("No results found for this session")
        except Exception as e:
            st.error(f"Error loading results: {str(e)}")
    
    def display_results(self, results: Dict[str, Any], job_data: Dict[str,Any]):
        """Display comprehensive analysis results"""
        
        # Create tabs for different sections
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "👤 Resume Analysis", "🎯 Job Match", "❓ Interview Questions"])
        
        with tab1:
            st.subheader("Analysis Overview")
            
            # Key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if "jd_match" in results and "match_score" in results["jd_match"]:
                    match_score = results["jd_match"]["match_score"]
                    st.metric("Match Score", f"{match_score}%", delta=f"{match_score-50}%")
                else:
                    st.metric("Match Score", "N/A")
            
            with col2:
                if "extracted_resume" in results and "experience_years" in results["extracted_resume"]:
                    exp_years = results["extracted_resume"]["experience_years"]
                    st.metric("Experience", f"{exp_years} years")
                else:
                    st.metric("Experience", "N/A")
            
            with col3:
                if "extracted_resume" in results and "skills" in results["extracted_resume"]:
                    skills_count = len(results["extracted_resume"]["skills"])
                    st.metric("Skills Count", skills_count)
                else:
                    st.metric("Skills Count", "N/A")
            
            with col4:
                if "questions" in results:
                    total_questions = len(results["questions"].get("technical", [])) + len(results["questions"].get("behavioral", []))
                    st.metric("Questions Generated", total_questions)
                else:
                    st.metric("Questions Generated", "N/A")
            
            # Processing information
            if "processing_time" in results:
                st.info(f"⏱️ Processing time: {results['processing_time']}")
        
        with tab2:
            st.subheader("👤 Extracted Resume Information")
            
            if "extracted_resume" in results:
                resume_info = results["extracted_resume"]
                
                # Personal Information
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Professional Summary:**")
                    if resume_info.get("summary"):
                        st.info(resume_info["summary"])
                    else:
                        st.info("No summary extracted")
                
                with col2:
                    st.write("**Education:**")
                    education = resume_info.get("education_level", "N/A")
                    st.write(f"Level: {education}")
                
                # Skills
                if resume_info.get("skills"):
                    st.write("**Skills:**")
                    skills = resume_info["skills"]
                    
                    # Display skills as tags
                    skills_html = " ".join([f'<span style="background-color: #e1f5fe; padding: 4px 8px; border-radius: 12px; margin: 2px; display: inline-block;">{skill}</span>' for skill in skills])
                    st.markdown(skills_html, unsafe_allow_html=True)
                
                # Experience
                if resume_info.get("experience"):
                    st.write("**Work Experience:**")
                    for exp in resume_info["experience"]:
                        st.write(f"• {exp}")
                
                # Complete resume data
                with st.expander("View Complete Extracted Data"):
                    st.json(resume_info)
            else:
                st.warning("No resume information extracted")
        
        with tab3:
            st.subheader("🎯 Job Description Match Analysis")
            
            if "jd_match" in results:
                match_info = results["jd_match"]
                
                # Match score with progress bar
                if "match_score" in match_info:
                    match_score = match_info["match_score"]
                    st.write("**Overall Match Score:**")
                    st.progress(match_score / 100)
                    
                    # Color-coded feedback
                    if match_score >= 80:
                        st.success(f"Excellent Match: {match_score}%")
                    elif match_score >= 60:
                        st.info(f"Good Match: {match_score}%")
                    elif match_score >= 40:
                        st.warning(f"Fair Match: {match_score}%")
                    else:
                        st.error(f"Poor Match: {match_score}%")
                
                # Match summary
                if match_info.get("summary"):
                    st.write("**Match Summary:**")
                    st.info(match_info["summary"])
                
                # Strengths and gaps in columns
                col1, col2 = st.columns(2)
                
                with col1:
                    if match_info.get("strengths"):
                        st.write("**✅ Strengths:**")
                        for strength in match_info["strengths"]:
                            st.success(f"• {strength}")
                
                with col2:
                    if match_info.get("gaps"):
                        st.write("**❌ Skill Gaps:**")
                        for gap in match_info["gaps"]:
                            st.error(f"• {gap}")
                
                # Recommendations
                if match_info.get("recommendations"):
                    st.write("**💡 Recommendations:**")
                    for rec in match_info["recommendations"]:
                        st.info(f"• {rec}")
            else:
                st.warning("No job match analysis available")
        
        # with tab4:
        #     st.subheader("❓ Generated Interview Questions")
            
        #     if "questions" in results:
        #         questions = results["questions"]
                
        #         # Technical Questions
        #         if questions.get("technical"):
        #             st.write("### 🔧 Technical Questions")
        #             for i, question in enumerate(questions["technical"], 1):
        #                 with st.expander(f"Technical Question {i}"):
        #                     st.write(question)
                            
        #                     # Add difficulty indicator if available
        #                     if isinstance(question, dict) and "difficulty" in question:
        #                         difficulty = question["difficulty"]
        #                         if difficulty == "easy":
        #                             st.success("Difficulty: Easy")
        #                         elif difficulty == "medium":
        #                             st.warning("Difficulty: Medium")
        #                         else:
        #                             st.error("Difficulty: Hard")
                
        #         # Behavioral Questions
        #         if questions.get("behavioral"):
        #             st.write("### 🧠 Behavioral Questions")
        #             for i, question in enumerate(questions["behavioral"], 1):
        #                 with st.expander(f"Behavioral Question {i}"):
        #                     st.write(question)
                
        #         # Custom Questions (if any)
        #         if questions.get("custom"):
        #             st.write("### 🎯 Custom Questions")
        #             for i, question in enumerate(questions["custom"], 1):
        #                 with st.expander(f"Custom Question {i}"):
        #                     st.write(question)
        #     else:
        #         st.warning("No interview questions generated")


        with tab4:
            st.subheader("❓ Generated Interview Questions")
            # print(results['questions'])
            if "questions" not in results:
                st.info("Generate interview questions based on match analysis.")
                if st.button("🧩 Generate Questions", key="gen_q_btn"):
                    self.generate_questions(
                                job_data['description'], 
                                job_data['title'], 
                                job_data['company']
                            )
                    # self.generate_questions()
            elif "questions" in results:
                questions = results["questions"]
                
                # Technical Questions
                if questions.get("technical"):
                    st.write("### 🔧 Technical Questions")
                    for i, question in enumerate(questions["technical"], 1):
                        with st.expander(f"Technical Question {i}"):
                            st.write(question)
                            
                            # Add difficulty indicator if available
                            if isinstance(question, dict) and "difficulty" in question:
                                difficulty = question["difficulty"]
                                if difficulty == "easy":
                                    st.success("Difficulty: Easy")
                                elif difficulty == "medium":
                                    st.warning("Difficulty: Medium")
                                else:
                                    st.error("Difficulty: Hard")
                
                # Behavioral Questions
                if questions.get("behavioral"):
                    st.write("### 🧠 Behavioral Questions")
                    for i, question in enumerate(questions["behavioral"], 1):
                        with st.expander(f"Behavioral Question {i}"):
                            st.write(question)
                
                # Custom Questions (if any)
                if questions.get("custom"):
                    st.write("### 🎯 Custom Questions")
                    for i, question in enumerate(questions["custom"], 1):
                        with st.expander(f"Custom Question {i}"):
                            st.write(question)
            else:
                st.warning("No interview questions generated")
        
        # Export Section
        st.markdown("---")
        st.subheader("📥 Export Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📄 Download JSON Report"):
                self.export_results(results, "json")
        
        with col2:
            if st.button("📝 Download Text Report"):
                self.export_results(results, "txt")
        
        with col3:
            if st.button("📊 Download Full Report"):
                self.export_full_report()
    
    def export_results(self, results: Dict[str, Any], format_type: str = "json"):
        """Export results in specified format"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format_type == "json":
            export_data = {
                "timestamp": datetime.now().isoformat(),
                "session_id": st.session_state.session_id,
                "results": results
            }
            
            st.download_button(
                label="Download JSON Report",
                data=json.dumps(export_data, indent=2),
                file_name=f"resume_analysis_{timestamp}.json",
                mime="application/json"
            )
        
        elif format_type == "txt":
            # Create a comprehensive text report
            report_lines = []
            report_lines.append("RESUME SCREENING ANALYSIS REPORT")
            report_lines.append("=" * 50)
            report_lines.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            report_lines.append(f"Session ID: {st.session_state.session_id}")
            report_lines.append("")
            
            # Resume info
            if "extracted_resume" in results:
                resume_info = results["extracted_resume"]
                report_lines.append("RESUME INFORMATION")
                report_lines.append("-" * 30)
                report_lines.append(f"Experience Years: {resume_info.get('experience_years', 'N/A')}")
                report_lines.append(f"Education Level: {resume_info.get('education_level', 'N/A')}")
                if resume_info.get("skills"):
                    report_lines.append(f"Skills: {', '.join(resume_info['skills'])}")
                if resume_info.get("summary"):
                    report_lines.append(f"Summary: {resume_info['summary']}")
                report_lines.append("")
            
            # Match info
            if "jd_match" in results:
                match_info = results["jd_match"]
                report_lines.append("JOB MATCH ANALYSIS")
                report_lines.append("-" * 30)
                report_lines.append(f"Match Score: {match_info.get('match_score', 0)}%")
                if match_info.get("summary"):
                    report_lines.append(f"Summary: {match_info['summary']}")
                
                if match_info.get("strengths"):
                    report_lines.append("\nStrengths:")
                    for strength in match_info["strengths"]:
                        report_lines.append(f"  ✓ {strength}")
                
                if match_info.get("gaps"):
                    report_lines.append("\nSkill Gaps:")
                    for gap in match_info["gaps"]:
                        report_lines.append(f"  ✗ {gap}")
                
                report_lines.append("")
            
            # Questions
            if "questions" in results:
                questions = results["questions"]
                report_lines.append("INTERVIEW QUESTIONS")
                report_lines.append("-" * 30)
                
                if questions.get("technical"):
                    report_lines.append("Technical Questions:")
                    for i, q in enumerate(questions["technical"], 1):
                        report_lines.append(f"{i}. {q}")
                    report_lines.append("")
                
                if questions.get("behavioral"):
                    report_lines.append("Behavioral Questions:")
                    for i, q in enumerate(questions["behavioral"], 1):
                        report_lines.append(f"{i}. {q}")
            
            report_text = "\n".join(report_lines)
            
            st.download_button(
                label="Download Text Report",
                data=report_text,
                file_name=f"resume_analysis_{timestamp}.txt",
                mime="text/plain"
            )
    
    def export_full_report(self):
        """Export comprehensive report using FastAPI endpoint"""
        if not st.session_state.session_id:
            st.error("No active session to export")
            return
        
        with st.spinner("Generating comprehensive report..."):
            try:
                response = requests.post(f"{self.api_base_url}/export/{st.session_state.session_id}")
                if response.status_code == 200:
                    report_data = response.json()
                    
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    st.download_button(
                        label="Download Comprehensive Report",
                        data=json.dumps(report_data, indent=2),
                        file_name=f"comprehensive_report_{timestamp}.json",
                        mime="application/json"
                    )
                else:
                    st.error("Failed to generate comprehensive report")
            except Exception as e:
                st.error(f"Error generating report: {str(e)}")

def main():
    app = ResumeScreeningApp()
    app.run()

if __name__ == "__main__":
    main()


















###################################################################


# import streamlit as st
# import requests
# import json
# from datetime import datetime
# from typing import Dict, List, Any, Optional
# import uuid

# from jobs_data import PREDEFINED_JOBS


# class ResumeScreeningApp:
#     def __init__(self):
#         self.api_base_url = "http://localhost:8000"
#         if 'session_id' not in st.session_state:
#             st.session_state.session_id = None
#         if 'resume_uploaded' not in st.session_state:
#             st.session_state.resume_uploaded = False
#         if 'analysis_complete' not in st.session_state:
#             st.session_state.analysis_complete = False
#         if 'questions_generated' not in st.session_state:
#             st.session_state.questions_generated = False

#     def run(self):
#         st.set_page_config(page_title="ResumeIQ", page_icon="🤖", layout="wide")
#         st.title("⚡ ResumeIQ: Screen & Interview with AI")
#         st.markdown("---")
#         self.check_api_connection()
#         with st.sidebar:
#             self.sidebar_controls()
#         self.render_main_content()

#     # ... [sidebar and other helper methods unchanged] ...

#     def analyze_match(self, jd_text: str, job_title: str = "", company: str = ""):
#         """Analyze resume against job description (match only)"""
#         with st.spinner("Analyzing resume match..."):
#             payload = {
#                 "session_id": st.session_state.session_id,
#                 "job_description": {
#                     "text": jd_text,
#                     "title": job_title or None,
#                     "company": company or None
#                 }
#             }
#             response = requests.post(f"{self.api_base_url}/analyze-match", json=payload, timeout=120)
#             if response.status_code == 200:
#                 data = response.json()
#                 st.session_state.processing_results = data['results']
#                 st.session_state.analysis_complete = True
#                 st.success("JD matching completed successfully!")
#                 st.rerun()
#             else:
#                 st.error(f"Match analysis failed: {response.text}")

#     def generate_questions(self):
#         """Generate interview questions based on existing analysis"""
#         with st.spinner("Generating interview questions..."):
#             payload = {"session_id": st.session_state.session_id}
#             response = requests.post(f"{self.api_base_url}/generate-questions", json=payload, timeout=120)
#             if response.status_code == 200:
#                 data = response.json()
#                 # append questions into existing results
#                 st.session_state.processing_results['questions'] = data['questions']
#                 st.session_state.questions_generated = True
#                 st.success("Interview questions generated successfully!")
#                 st.rerun()
#             else:
#                 st.error(f"Question generation failed: {response.text}")

#     def render_main_content(self):
#         st.subheader("📥 Resume Upload")
#         uploaded_file = st.file_uploader("Choose a resume file", type=['pdf','docx','txt'])
#         if uploaded_file and not st.session_state.resume_uploaded:
#             if st.button("📤 Upload Resume", type="primary"):
#                 self.upload_resume(uploaded_file)
#         elif st.session_state.resume_uploaded:
#             st.success("✅ Resume uploaded successfully!")

#         st.markdown("---")

#         if st.session_state.resume_uploaded:
#             # JD matching stage
#             self.render_jd_input()

#         # Results and Interview Intelligence
#         if st.session_state.analysis_complete and st.session_state.processing_results:
#             st.markdown("---")
#             self.display_results(st.session_state.processing_results)

#     def display_results(self, results: Dict[str, Any]):
#         tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview","👤 Resume Analysis","🎯 Job Match","❓ Interview Questions"])
#         # ... Overview, Resume Analysis, Job Match tabs unchanged ...

#         with tab4:
#             st.subheader("❓ Interview Questions")
#             # If not yet generated, show button
#             if not st.session_state.questions_generated:
#                 st.info("Generate interview questions based on match analysis.")
#                 if st.button("🧩 Generate Questions", key="gen_q_btn"):
#                     self.generate_questions()
#             else:
#                 questions = results.get("questions", {})
#                 # display technical, behavioral, custom as before
#                 if questions.get("technical"):
#                     st.write("### 🔧 Technical Questions")
#                     for i, q in enumerate(questions["technical"],1):
#                         st.write(f"{i}. {q}")
#                 if questions.get("behavioral"):
#                     st.write("### 🧠 Behavioral Questions")
#                     for i, q in enumerate(questions["behavioral"],1):
#                         st.write(f"{i}. {q}")

#     # ... other methods unchanged, but replace analyze_resume calls with analyze_match ...


# def main():
#     app = ResumeScreeningApp()
#     app.run()

# if __name__ == "__main__":
#     main()
