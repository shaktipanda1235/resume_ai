
# 📄 AI Resume Screening & Interview Question Generator

A comprehensive AI-powered system for resume screening and personalized interview question generation using OpenAI GPT models.

## 🚀 Features

- **Resume Processing**: Converts PDF, DOCX, and TXT files to structured data
- **Job Matching**: Intelligent matching between resumes and job descriptions
- **Question Generation**: Personalized technical and behavioral interview questions
- **Agent-Based Architecture**: Modular design with specialized agents
- **Memory Management**: Context-aware processing across workflow steps
- **RESTful API**: FastAPI backend with comprehensive endpoints
- **Interactive UI**: Streamlit frontend for easy interaction

## 🏗️ Architecture

```
├── main.py                 # Streamlit application entry point
├── backend/
│   └── main.py            # FastAPI backend server
├── agents/
│   ├── resume_extractor.py    # Resume parsing agent
│   ├── jd_matcher.py         # Job description matching agent
│   ├── question_generator.py # Interview question generation agent
│   └── supervisor.py         # Workflow coordination agent
├── utils/
│   ├── document_converter.py # File format conversion utilities
│   └── memory.py            # Conversation memory management
└── requirements.txt        # Python dependencies
```

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- Groq API key

### Setup Steps

1. **Clone or create the project structure:**
```bash
mkdir resume-screening-agent
cd resume-screening-agent
```

2. **Create the directory structure:**
```bash
mkdir -p agents utils backend
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
# Create a .env file or export directly
export GROQ_API_KEY="your-groq-api-key-here"
```

## 🚀 Usage

### Option 1: Streamlit Application (Recommended)

1. **Run the Streamlit app:**
```bash
streamlit run main.py
```

2. **Open your browser** to `http://localhost:8501`

3. **Use the application:**
   - Enter your OpenAI API key in the sidebar
   - Upload a resume (PDF, DOCX, or TXT)
   - Paste a job description
   - Click "Process" to get analysis and questions

### Option 2: FastAPI Backend + Custom Frontend

1. **Start the FastAPI server:**
```bash
cd backend
python main.py
# or
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

2. **API Documentation** available at `http://localhost:8000/docs`

3. **Example API Usage:**
```python
import requests

# Upload resume
with open("resume.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/upload-resume",
        files={"file": f},
        data={"session_id": "my_session"}
    )

session_id = response.json()["session_id"]

# Analyze
analysis_request = {
    "session_id": session_id,
    "job_description": {
        "text": "We are looking for a Python developer...",
        "title": "Senior Python Developer",
        "company": "Tech Corp"
    }
}

response = requests.post(
    "http://localhost:8000/analyze",
    json=analysis_request
)

results = response.json()
```

## 📝 File Structure Setup

Create these files in your project directory:

### 1. Create `agents/__init__.py` (empty file)
### 2. Create `utils/__init__.py` (empty file)
### 3. Create `backend/__init__.py` (empty file)

### 4. Create `.env` file:
```
GROQ_API_KEY=your_actual_api_key_here
```

### 5. Create `.gitignore` file:
```
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
.env
.venv
venv/
env/
*.log
.DS_Store
```

## 🧪 Testing

### Test Individual Components:

```bash
# Test document converter
python -c "from utils.document_converter import test_converter; test_converter()"

# Test memory system
python -c "from utils.memory import test_memory; test_memory()"

# Test resume extractor
python -c "from agents.resume_extractor import test_resume_extractor; test_resume_extractor()"

# Test JD matcher
python -c "from agents.jd_matcher import test_jd_matcher; test_jd_matcher()"

# Test question generator
python -c "from agents.question_generator import test_question_generator; test_question_generator()"

# Test supervisor
python -c "from agents.supervisor import test_supervisor; test_supervisor()"
```

### Run Full Workflow Test:


# test_workflow.py
```python
from utils.document_converter import DocumentConverter
from utils.memory import ConversationMemory
from agents.supervisor import SupervisorAgent
import time

def test_full_workflow():
    # Sample data
    sample_resume = """
    John Doe
    Software Engineer
    john.doe@email.com | (555) 123-4567

    SKILLS
    Python, JavaScript, React, SQL, AWS

    EXPERIENCE
    Senior Software Engineer - Tech Corp (2020-Present)
    - Led development of microservices architecture
    - Managed team of 5 developers

    EDUCATION
    Bachelor of Science in Computer Science - University XYZ (2018)
    """

    sample_jd = """
    Senior Full-Stack Developer

    We are seeking a Senior Full-Stack Developer with 3+ years of experience.

    Required Skills:
    - Python
    - JavaScript
    - React
    - SQL
    - AWS experience preferred

    Requirements:
    - Bachelor's degree in Computer Science or related field
    - Strong problem-solving skills
    - Experience with agile development
    """

    # Initialize
    memory = ConversationMemory()
    supervisor = SupervisorAgent(memory)

    start = time.time()
    results = supervisor.process_workflow(sample_resume, sample_jd)
    elapsed = time.time() - start

    # Print results
    print("=== WORKFLOW TEST RESULTS ===")
    print(f"Match Score: {results.get('jd_match', {}).get('match_score', 0):.1f}%")
    print(f"Technical Questions: {len(results.get('questions', {}).get('technical', []))}")
    print(f"Behavioral Questions: {len(results.get('questions', {}).get('behavioral', []))}")
    print(f"Processing Time: {elapsed:.2f} seconds")

    if results.get('questions', {}).get('technical'):
        print("\n--- Sample Technical Questions ---")
        for q in results['questions']['technical'][:5]:
            print(f"- {q}")

    if results.get('questions', {}).get('behavioral'):
        print("\n--- Sample Behavioral Questions ---")
        for q in results['questions']['behavioral'][:5]:
            print(f"- {q}")

if __name__ == "__main__":
    test_full_workflow()


