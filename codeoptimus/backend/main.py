# backend/main.py
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import os
import tempfile
import json

from utils.document_converter import DocumentConverter
from utils.memory import ConversationMemory
from agents.supervisor import SupervisorAgent

app = FastAPI(
    title="Resume Screening API",
    description="AI-powered resume screening and interview question generation",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
doc_converter = DocumentConverter()
memory_store = {}  # Simple in-memory store for sessions



# Pydantic models
class JobDescription(BaseModel):
    text: str
    title: Optional[str] = None
    company: Optional[str] = None

class AnalysisRequest(BaseModel):
    session_id: str
    job_description: JobDescription

class AnalysisResponse(BaseModel):
    success: bool
    session_id: str
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    processing_time: Optional[str] = None


class GenerateQuestionsRequest(BaseModel):
    session_id: str
    job_description: JobDescription

class GenerateQuestionsResponse(BaseModel):
    success: bool
    session_id: str
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class SessionStatus(BaseModel):
    session_id: str
    status: str
    current_step: str
    completed_steps: List[str]
    errors: List[str]

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Resume Screening API",
        "version": "1.0.0",
        "endpoints": {
            "upload_resume": "/upload-resume",
            "analyze": "/analyze",
            "status": "/status/{session_id}",
            "results": "/results/{session_id}",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

@app.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...),
    session_id: Optional[str] = Form(None)
):
    """
    Upload and process a resume file
    
    Args:
        file: Resume file (PDF, DOCX, or TXT)
        session_id: Optional session identifier
        
    Returns:
        Session information and extracted text preview
    """
    
    try:
        # Generate session ID if not provided
        if not session_id:
            session_id = f"session_{len(memory_store)}_{file.filename.replace('.', '_')}"
        
        # Validate file type
        file_extension = file.filename.split('.')[-1].lower()
        if file_extension not in ['pdf', 'docx', 'txt']:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {file_extension}. Supported types: PDF, DOCX, TXT"
            )
        
        # Convert file to text
        resume_text = await doc_converter.convert_to_text(file)
        
        if not resume_text:
            raise HTTPException(
                status_code=400,
                detail="Failed to extract text from uploaded file"
            )
        
        # Initialize session memory
        if session_id not in memory_store:
            memory_store[session_id] = ConversationMemory()
        
        memory = memory_store[session_id]
        memory.add_message("resume_text", resume_text)
        memory.add_message("resume_filename", file.filename)
        
        return {
            "success": True,
            "session_id": session_id,
            "filename": file.filename,
            "text_length": len(resume_text),
            "text_preview": resume_text[:300] + "..." if len(resume_text) > 300 else resume_text,
            "message": "Resume uploaded and processed successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(request: AnalysisRequest):
    """
    Analyze resume against job description
    
    Args:
        request: Analysis request with session ID and job description
        
    Returns:
        Complete analysis results
    """
    
    try:
        # Validate session
        if request.session_id not in memory_store:
            raise HTTPException(
                status_code=404,
                detail=f"Session {request.session_id} not found. Please upload a resume first."
            )
        
        memory = memory_store[request.session_id]
        resume_text = memory.get_message("resume_text")
        
        if not resume_text:
            raise HTTPException(
                status_code=400,
                detail="No resume found in session. Please upload a resume first."
            )
        
        # Validate job description
        if not request.job_description.text or len(request.job_description.text.strip()) < 20:
            raise HTTPException(
                status_code=400,
                detail="Job description is too short or empty"
            )
        
        # Store job description in memory
        memory.add_message("job_description", request.job_description.text)
        if request.job_description.title:
            memory.add_message("job_title", request.job_description.title)
        if request.job_description.company:
            memory.add_message("company", request.job_description.company)
        
        # Initialize supervisor and run workflow
        supervisor = SupervisorAgent(memory)
        
        # Validate inputs
        validation = supervisor.validate_workflow_inputs(resume_text, request.job_description.text)
        if not validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Input validation failed: {'; '.join(validation['errors'])}"
            )
        
        # Process workflow
        results = supervisor.process_workflow(resume_text, request.job_description.text)
        
        # Store results
        memory.add_message("analysis_results", results)
        
        return AnalysisResponse(
            success=True,
            session_id=request.session_id,
            results=results,
            processing_time=results.get("processing_time")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        return AnalysisResponse(
            success=False,
            session_id=request.session_id,
            error=f"Analysis failed: {str(e)}"
        )

@app.post("/generate-questions", response_model=GenerateQuestionsResponse)
async def generate(request: GenerateQuestionsRequest):
    """
    Generate Questions
    
    Args:
        request: Analysis request with session ID and job description
        
    Returns:
        Complete analysis results
    """
    
    try:
        # Validate session
        if request.session_id not in memory_store:
            raise HTTPException(
                status_code=404,
                detail=f"Session {request.session_id} not found. Please upload a resume first."
            )
        
        memory = memory_store[request.session_id]
        resume_text = memory.get_message("resume_text")
        
        if not resume_text:
            raise HTTPException(
                status_code=400,
                detail="No resume found in session. Please upload a resume first."
            )
        
        # Validate job description
        if not request.job_description.text or len(request.job_description.text.strip()) < 20:
            raise HTTPException(
                status_code=400,
                detail="Job description is too short or empty"
            )
        
        # Store job description in memory
        memory.add_message("job_description", request.job_description.text)
        if request.job_description.title:
            memory.add_message("job_title", request.job_description.title)
        if request.job_description.company:
            memory.add_message("company", request.job_description.company)
        
        # Initialize supervisor and run workflow
        supervisor = SupervisorAgent(memory)

        # Validate inputs
        validation = supervisor.validate_workflow_inputs(resume_text, request.job_description.text)
        if not validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Input validation failed: {'; '.join(validation['errors'])}"
            )
        
        # Process workflow
        results = supervisor.process_workflow_gen_questions(resume_text, request.job_description.text)
        
        # Store results
        memory.add_message("analysis_results", results)
        
        return AnalysisResponse(
            success=True,
            session_id=request.session_id,
            results=results,
            processing_time=results.get("processing_time")
        )
    
    except HTTPException:
        raise
    except Exception as e:
        return AnalysisResponse(
            success=False,
            session_id=request.session_id,
            error=f"Generation failed: {str(e)}"
        )



@app.get("/status/{session_id}", response_model=SessionStatus)
async def get_session_status(session_id: str):
    """
    Get current status of a session
    
    Args:
        session_id: Session identifier
        
    Returns:
        Current session status
    """
    
    if session_id not in memory_store:
        raise HTTPException(
            status_code=404,
            detail=f"Session {session_id} not found"
        )
    
    memory = memory_store[session_id]
    
    # Check if supervisor exists and get status
    current_step = memory.get_message("workflow_current_step") or "initialized"
    
    return SessionStatus(
        session_id=session_id,
        status="active" if session_id in memory_store else "inactive",
        current_step=current_step,
        completed_steps=memory.get_message("completed_steps") or [],
        errors=memory.get_message("workflow_errors") or []
    )

@app.get("/results/{session_id}")
async def get_results(session_id: str):
    """
    Get analysis results for a session
    
    Args:
        session_id: Session identifier
        
    Returns:
        Complete analysis results
    """
    
    if session_id not in memory_store:
        raise HTTPException(
            status_code=404,
            detail=f"Session {session_id} not found"
        )
    
    memory = memory_store[session_id]
    results = memory.get_message("analysis_results")
    
    
    if not results:
        raise HTTPException(
            status_code=404,
            detail="No analysis results found for this session"
        )
    
    return {
        "session_id": session_id,
        "results": results,
        "memory_stats": memory.get_memory_stats()
    }

@app.post("/sessions/{session_id}/retry")
async def retry_analysis_step(session_id: str, step_name: str):
    """
    Retry a specific analysis step
    
    Args:
        session_id: Session identifier
        step_name: Name of step to retry
        
    Returns:
        Retry results
    """
    
    if session_id not in memory_store:
        raise HTTPException(
            status_code=404,
            detail=f"Session {session_id} not found"
        )
    
    memory = memory_store[session_id]
    resume_text = memory.get_message("resume_text")
    jd_text = memory.get_message("job_description")
    
    if not resume_text or not jd_text:
        raise HTTPException(
            status_code=400,
            detail="Resume and job description required for retry"
        )
    
    supervisor = SupervisorAgent(memory)
    retry_results = supervisor.retry_failed_step(resume_text, jd_text, step_name)
    
    return {
        "session_id": session_id,
        "retried_step": step_name,
        "results": retry_results
    }

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """
    Delete a session and its data
    
    Args:
        session_id: Session identifier
        
    Returns:
        Deletion confirmation
    """
    
    if session_id not in memory_store:
        raise HTTPException(
            status_code=404,
            detail=f"Session {session_id} not found"
        )
    
    del memory_store[session_id]
    
    return {
        "success": True,
        "message": f"Session {session_id} deleted successfully"
    }

@app.get("/sessions")
async def list_sessions():
    """
    List all active sessions
    
    Returns:
        List of active session IDs
    """
    
    sessions = []
    for session_id, memory in memory_store.items():
        sessions.append({
            "session_id": session_id,
            "memory_stats": memory.get_memory_stats(),
            "has_resume": bool(memory.get_message("resume_text")),
            "has_job_description": bool(memory.get_message("job_description")),
            "has_results": bool(memory.get_message("analysis_results"))
        })
    
    return {
        "total_sessions": len(sessions),
        "sessions": sessions
    }

@app.post("/export/{session_id}")
async def export_session_report(session_id: str):
    """
    Export comprehensive session report
    
    Args:
        session_id: Session identifier
        
    Returns:
        Complete session report
    """
    
    if session_id not in memory_store:
        raise HTTPException(
            status_code=404,
            detail=f"Session {session_id} not found"
        )
    
    memory = memory_store[session_id]
    
    # Check if we have a supervisor with results
    if memory.get_message("analysis_results"):
        supervisor = SupervisorAgent(memory)
        report = supervisor.export_workflow_report()
    else:
        # Basic report without workflow results
        report = {
            "session_id": session_id,
            "memory_export": memory.export_memory(),
            "status": "incomplete_analysis"
        }
    
    return report

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)