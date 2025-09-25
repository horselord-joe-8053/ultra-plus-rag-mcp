from typing import Dict, Any, List, Optional
import os
from pathlib import Path
import pandas as pd
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from config.langchain_settings import load_langchain_config, LangChainConfig
from config.logging_config import get_logger, log_system_info
from config.profiles.profile_factory import ProfileFactory
from config.settings import PROFILE
from rag.generic_rag_agent import GenericRAGAgent
from rag.generic_data_processor import DataSchema
from reports.generic_report_builder import generate_report_from_question, ReportConfig
from servers.generic_mcp_server import ensure_mcp_http_server

# Get logger
logger = get_logger(__name__)

# Pydantic models
class QuestionRequest(BaseModel):
    question: str = Field(..., description="The question to ask about the data")

class QuestionResponse(BaseModel):
    question: str
    answer: str
    sources: List[Dict[str, Any]]
    confidence: str
    report_url: Optional[str] = None
    report_meta: Optional[Dict[str, Any]] = None
    timestamp: str

class SearchRequest(BaseModel):
    query: str = Field(..., description="The search query")
    top_k: int = Field(10, ge=1, le=50, description="Number of results to return")

class SearchResponse(BaseModel):
    query: str
    results: List[Dict[str, Any]]
    total_found: int

class StatsResponse(BaseModel):
    vectorstore: Dict[str, Any]
    data: Dict[str, Any]
    sensitization: Dict[str, Any]

class RebuildResponse(BaseModel):
    status: str
    message: str

# Global variables
config: LangChainConfig = None
rag_agent: GenericRAGAgent = None
data_schema: DataSchema = None
report_config: ReportConfig = None

def get_config() -> LangChainConfig:
    """Get the configuration."""
    global config
    if config is None:
        config = load_langchain_config()
    return config

def get_data_schema() -> DataSchema:
    """Get the data schema from the active profile."""
    global data_schema
    if data_schema is None:
        # Get active profile
        from config.settings import PROFILE
        profile = ProfileFactory.create_profile(PROFILE)
        data_schema = profile.get_data_schema()
    return data_schema

def get_report_config() -> ReportConfig:
    """Get the report configuration from the active profile."""
    global report_config
    if report_config is None:
        # Get active profile
        from config.settings import PROFILE
        profile = ProfileFactory.create_profile(PROFILE)
        report_config = profile.get_report_config()
    return report_config

def get_rag_agent() -> GenericRAGAgent:
    """Get the RAG agent instance."""
    global rag_agent
    if rag_agent is None:
        config = get_config()
        data_schema = get_data_schema()
        collection_name = f"{PROFILE}_data"  # Profile-specific collection name
        # Resolve provider configuration from active profile
        profile = ProfileFactory.create_profile(PROFILE)
        provider_config = profile.get_provider_config()
        rag_agent = GenericRAGAgent(config, data_schema, collection_name, provider_config)
    return rag_agent

# Create FastAPI app
app = FastAPI(
    title="Generic RAG System",
    description="Data Analysis with LangChain RAG - Profile-Aware",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    if os.environ.get("SKIP_STARTUP_INIT") == "1":
        logger.info("Skipping startup initialization due to SKIP_STARTUP_INIT=1")
        return
    # Log system information
    log_system_info()
    
    logger.info("Starting Generic RAG System...")
    
    # Initialize configuration
    global config
    config = load_langchain_config()
    
    # Initialize RAG agent
    try:
        global rag_agent
        rag_agent = get_rag_agent()
        logger.info("RAG agent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize RAG agent: {e}")
        raise
    
    # Start MCP server
    try:
        ensure_mcp_http_server()
        logger.info("MCP server started successfully")
    except Exception as e:
        logger.warning(f"Failed to start MCP server: {e}")
    
    logger.info("Generic RAG System started successfully")

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Generic RAG System API",
        "version": "2.0.0",
        "status": "running",
        "profile": PROFILE
    }

@app.get("/health")
async def health_check(agent: GenericRAGAgent = Depends(get_rag_agent)):
    """Health check endpoint."""
    try:
        stats = agent.get_stats()
        
        return {
            "status": "healthy",
            "version": "2.0.0",
            "profile": PROFILE,
            "vectorstore_status": stats.get("vectorstore", {}).get("status", "unknown"),
            "data_records": stats.get("data", {}).get("total_records", 0)
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {e}")

@app.post("/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest, agent: GenericRAGAgent = Depends(get_rag_agent)):
    """Ask a question about the data."""
    try:
        logger.info(f"Processing question: {request.question}")
        
        # Get answer from RAG agent
        result = agent.answer_question(request.question)
        
        # Generate report if requested
        report_url = None
        report_meta = None
        
        # Check if question contains report-related keywords
        report_keywords = ["report", "pdf", "document", "summary", "export"]
        if any(keyword in request.question.lower() for keyword in report_keywords):
            try:
                report_config = get_report_config()
                data_schema = get_data_schema()
                config = get_config()
                
                report_path, meta = generate_report_from_question(
                    request.question,
                    config.csv_file,
                    report_config
                )
                report_url = f"/reports/{Path(report_path).name}"
                report_meta = meta
                logger.info(f"Report generated: {report_path}")
            except Exception as e:
                logger.warning(f"Failed to generate report: {e}")
        
        return QuestionResponse(
            question=request.question,
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"],
            report_url=report_url,
            report_meta=report_meta,
            timestamp=result["timestamp"]
        )
        
    except Exception as e:
        logger.error(f"Error processing question: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing question: {e}")

@app.post("/search", response_model=SearchResponse)
async def search_data(request: SearchRequest, agent: GenericRAGAgent = Depends(get_rag_agent)):
    """Search for relevant data chunks."""
    try:
        logger.info(f"Searching for: {request.query}")
        
        # Search for relevant chunks
        results = agent.search_relevant_chunks(request.query, request.top_k)
        
        return SearchResponse(
            query=request.query,
            results=results,
            total_found=len(results)
        )
        
    except Exception as e:
        logger.error(f"Error searching data: {e}")
        raise HTTPException(status_code=500, detail=f"Error searching data: {e}")

@app.get("/stats", response_model=StatsResponse)
async def get_stats(agent: GenericRAGAgent = Depends(get_rag_agent)):
    """Get system statistics."""
    try:
        stats = agent.get_stats()
        return StatsResponse(**stats)
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting stats: {e}")

@app.post("/rebuild", response_model=RebuildResponse)
async def rebuild_vectorstore(agent: GenericRAGAgent = Depends(get_rag_agent)):
    """Rebuild the vector store."""
    try:
        logger.info("Rebuilding vector store...")
        
        success = agent.rebuild_vectorstore()
        
        if success:
            return RebuildResponse(
                status="success",
                message="Vector store rebuilt successfully"
            )
        else:
            return RebuildResponse(
                status="error",
                message="Failed to rebuild vector store"
            )
            
    except Exception as e:
        logger.error(f"Error rebuilding vector store: {e}")
        raise HTTPException(status_code=500, detail=f"Error rebuilding vector store: {e}")

@app.get("/reports/{filename}")
async def get_report(filename: str):
    """Download a generated report."""
    try:
        from reports.generic_report_builder import STORAGE_REPORTS_DIR
        
        file_path = STORAGE_REPORTS_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Report not found")
        
        return FileResponse(
            path=str(file_path),
            filename=filename,
            media_type="application/pdf"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving report: {e}")
        raise HTTPException(status_code=500, detail=f"Error serving report: {e}")

@app.get("/profile")
async def get_profile_info():
    """Get current profile information."""
    try:
        from config.settings import PROFILE
        profile = ProfileFactory.create_profile(PROFILE)
        
        return {
            "active_profile": PROFILE,
            "profile_name": profile.profile_name,
            "language": profile.language,
            "locale": profile.locale,
            "test_data_path": profile.get_test_data_path(),
            "data_schema": {
                "required_columns": profile.get_data_schema().required_columns,
                "sensitive_columns": profile.get_data_schema().sensitive_columns,
                "date_columns": profile.get_data_schema().date_columns,
                "text_columns": profile.get_data_schema().text_columns
            }
        }
    except Exception as e:
        logger.error(f"Error getting profile info: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting profile info: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
