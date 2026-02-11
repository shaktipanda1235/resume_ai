import streamlit as st
import requests
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
import time
import uuid


# Job Database - You can move this to a separate file or database
PREDEFINED_JOBS = {
    "software_engineer_senior": {
        "title": "Senior Software Engineer",
        "company": "TechCorp",
        "description": """We are seeking a Senior Software Engineer to join our dynamic team. 

Key Responsibilities:
- Design, develop, and maintain scalable web applications
- Lead technical discussions and mentor junior developers
- Collaborate with cross-functional teams to deliver high-quality software
- Implement best practices for code quality, testing, and deployment
- Participate in system architecture decisions

Required Skills:
- 5+ years of experience in software development
- Proficiency in Python, JavaScript, or Java
- Experience with cloud platforms (AWS, GCP, or Azure)
- Strong knowledge of databases (SQL and NoSQL)
- Familiarity with containerization (Docker, Kubernetes)
- Experience with version control systems (Git)
- Understanding of CI/CD pipelines

Preferred Skills:
- Experience with microservices architecture
- Knowledge of frontend frameworks (React, Angular, or Vue.js)
- Experience with DevOps practices
- Strong problem-solving and communication skills"""
    },
    "data_scientist": {
        "title": "Data Scientist",
        "company": "DataTech Solutions",
        "description": """Join our data science team to drive insights and innovation through data.

Key Responsibilities:
- Develop and implement machine learning models and algorithms
- Analyze large datasets to extract meaningful insights
- Create data visualizations and reports for stakeholders
- Collaborate with engineering teams to deploy ML models
- Design and execute A/B tests and experiments

Required Skills:
- 3+ years of experience in data science or analytics
- Proficiency in Python or R
- Strong knowledge of machine learning algorithms
- Experience with SQL and database management
- Familiarity with data visualization tools (Tableau, Power BI, or similar)
- Statistical analysis and hypothesis testing
- Experience with pandas, numpy, scikit-learn

Preferred Skills:
- Experience with deep learning frameworks (TensorFlow, PyTorch)
- Knowledge of big data technologies (Spark, Hadoop)
- Cloud platform experience (AWS SageMaker, Google ML Engine)
- Experience with MLOps and model deployment"""
    },
    "product_manager": {
        "title": "Product Manager",
        "company": "InnovateCorp",
        "description": """We're looking for a Product Manager to drive product strategy and execution.

Key Responsibilities:
- Define product roadmap and strategy based on market research
- Work closely with engineering, design, and marketing teams
- Gather and prioritize product requirements from stakeholders
- Analyze product metrics and user feedback
- Manage product launches and go-to-market strategies

Required Skills:
- 4+ years of product management experience
- Strong analytical and problem-solving skills
- Experience with product management tools (Jira, Confluence, etc.)
- Understanding of software development lifecycle
- Excellent communication and presentation skills
- Data-driven decision making
- User experience (UX) understanding

Preferred Skills:
- MBA or equivalent business experience
- Experience in agile development methodologies
- Knowledge of A/B testing and experimentation
- Technical background or engineering experience
- Experience with customer research and user interviews"""
    },
    "devops_engineer": {
        "title": "DevOps Engineer",
        "company": "CloudFirst Inc",
        "description": """Seeking a DevOps Engineer to enhance our infrastructure and deployment processes.

Key Responsibilities:
- Design and maintain CI/CD pipelines
- Manage cloud infrastructure and ensure scalability
- Implement monitoring and alerting systems
- Automate deployment and infrastructure provisioning
- Ensure security best practices across all systems

Required Skills:
- 3+ years of DevOps or infrastructure experience
- Strong knowledge of cloud platforms (AWS, GCP, Azure)
- Experience with containerization (Docker, Kubernetes)
- Proficiency in scripting languages (Python, Bash, PowerShell)
- Experience with Infrastructure as Code (Terraform, CloudFormation)
- Knowledge of monitoring tools (Prometheus, Grafana, ELK stack)
- Understanding of networking and security principles

Preferred Skills:
- Certification in cloud platforms
- Experience with service mesh technologies
- Knowledge of GitOps practices
- Experience with database administration
- Understanding of compliance and governance frameworks"""
    },
    "frontend_developer": {
        "title": "Frontend Developer",
        "company": "WebSolutions Ltd",
        "description": """Join our frontend team to create exceptional user experiences.

Key Responsibilities:
- Develop responsive and interactive web applications
- Collaborate with UX/UI designers to implement designs
- Optimize applications for maximum speed and scalability
- Ensure cross-browser compatibility and accessibility
- Write clean, maintainable, and well-documented code

Required Skills:
- 3+ years of frontend development experience
- Proficiency in HTML, CSS, and JavaScript
- Experience with modern JavaScript frameworks (React, Vue.js, or Angular)
- Knowledge of CSS preprocessors (Sass, Less)
- Understanding of responsive design principles
- Experience with version control systems (Git)
- Knowledge of build tools and bundlers (Webpack, Vite)

Preferred Skills:
- Experience with TypeScript
- Knowledge of testing frameworks (Jest, Cypress)
- Understanding of performance optimization techniques
- Experience with component libraries and design systems
- Knowledge of accessibility standards (WCAG)"""
    },
    "marketing_manager": {
        "title": "Digital Marketing Manager",
        "company": "GrowthCo",
        "description": """We're seeking a Digital Marketing Manager to lead our marketing initiatives.

Key Responsibilities:
- Develop and execute comprehensive digital marketing strategies
- Manage multi-channel marketing campaigns
- Analyze campaign performance and optimize for ROI
- Collaborate with creative teams on content development
- Monitor market trends and competitor activities

Required Skills:
- 4+ years of digital marketing experience
- Proficiency in marketing automation tools
- Strong analytical skills and data interpretation
- Experience with SEO/SEM and social media marketing
- Knowledge of email marketing best practices
- Understanding of conversion optimization
- Excellent written and verbal communication skills

Preferred Skills:
- Experience with marketing analytics tools (Google Analytics, Adobe Analytics)
- Knowledge of CRM systems and lead management
- Experience with A/B testing and experimentation
- Understanding of content marketing strategies
- Certification in Google Ads, Facebook Marketing, or similar"""
    }
}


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
            if st.button("📋 View Available Jobs"):
                self.show_available_jobs()
            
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
            
            st.markdown("---")
            
            # All Sessions
            if st.button("📋 View All Sessions"):
                self.show_all_sessions()
            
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
        st.subheader("Step 1: 📋 Resume Upload")
        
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
            
            # # Show current session info
            # if st.session_state.session_id:
            #     with st.expander("View Resume Preview"):
            #         self.show_resume_preview()
        
        st.markdown("---")
        
        # Step 2: Job Description (only show if resume is uploaded)
        if st.session_state.resume_uploaded:
            st.subheader("Step 2: 💼 Job Description & Analysis")
            
            col1, col2 = st.columns([2, 1])
            
            # with col1:
            #     job_title = st.text_input("Job Title (Optional)", placeholder="e.g., Senior Software Engineer")
            #     company = st.text_input("Company (Optional)", placeholder="e.g., Tech Corp Inc.")
            #     jd_text = st.text_area(
            #         "Job Description *",
            #         height=200,
            #         placeholder="Paste the complete job description here..."
            #     )

            ##Change #########################################
            # with col1:
            #     job_title = st.text_input("Job Title (Optional)", placeholder="e.g., Senior Software Engineer")
            #     company = st.text_input("Company (Optional)", placeholder="e.g., Tech Corp Inc.")
            #     jd_text = st.text_area(
            #         "Job Description *",
            #         height=200,
            #         placeholder="Paste the complete job description here..."
            #     )

            #     # Only runs when button is clicked
            #     if st.button("📤 Analyse JD"):
            #         if jd_text.strip() == "":
            #             st.warning("Please enter the job description before submitting.")
            #         else:
            #             # Call your JD analysis function here
            #             jd_text = jd_text

            #####################################################################
            with col1:
                job_title = st.text_input("Job Title (Optional)", placeholder="e.g., Senior Software Engineer")
                company = st.text_input("Company (Optional)", placeholder="e.g., Tech Corp Inc.")
                jd_text = st.text_area(
                    "Job Description *",
                    height=200,
                    placeholder="Paste the complete job description here..."
                )

                # Initialize flag in session state
                if "jd_submitted" not in st.session_state:
                    st.session_state.jd_submitted = False

                # Only show button if not already clicked
                if not st.session_state.jd_submitted:
                    if st.button("📤 Analyse JD"):
                        if jd_text.strip() == "":
                            st.warning("Please enter the job description before submitting.")
                        else:
                            st.session_state.jd_submitted = True  # Hide button on next rerun
                            jd_text = jd_text
                else:
                    st.success("✅ Job description submitted successfully!")
            #####################################

            with col2:
                st.write("**Analysis Options:**")
                
                if st.button("🚀 Start Analysis", type="primary", disabled=not jd_text):
                    self.analyze_resume(jd_text, job_title, company)
                
                if st.session_state.analysis_complete:
                    if st.button("🔄 Retry Analysis"):
                        self.analyze_resume(jd_text, job_title, company)
                    
                    if st.button("📊 Refresh Results"):
                        self.load_results()
        
        # Step 3: Results (only show if analysis is complete)
        if st.session_state.analysis_complete and st.session_state.processing_results:
            st.markdown("---")
            st.subheader("Step 3: 📊 Analysis Results")
            self.display_results(st.session_state.processing_results)
    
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
    
    def display_results(self, results: Dict[str, Any]):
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
        
        with tab4:
            st.subheader("❓ Generated Interview Questions")
            
            if "questions" in results:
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