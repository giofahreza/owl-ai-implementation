"""
FastAPI server for the OWL AI Agent.
Simple endpoint to process prompts and execute tasks.
"""
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pydantic import BaseModel, Field

from ..logging_config import get_logger
from ..agents import ProductionOwlAgent

logger = get_logger(__name__)

# Global agent instance
agent: Optional[ProductionOwlAgent] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global agent
    
    logger.info("Starting OWL AI Agent API server")
    
    # Initialize agent
    try:
        agent = ProductionOwlAgent()
        logger.info("Agent initialized successfully")
    except Exception as e:
        logger.error("Failed to initialize agent", error=str(e))
        raise
    
    yield
    
    # Cleanup
    logger.info("Shutting down OWL AI Agent API server")
    agent = None


# FastAPI app
app = FastAPI(
    title="OWL AI Agent",
    version="1.0.0",
    description="Simple OWL AI Agent with Gemini LLM and tools",
    docs_url="/docs",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class PromptRequest(BaseModel):
    """Prompt request model."""
    prompt: str = Field(..., description="User prompt/command")


class PromptResponse(BaseModel):
    """Prompt response model."""
    response: str = Field(..., description="Agent response")
    success: bool = Field(..., description="Whether the request was successful")
    error: Optional[str] = Field(None, description="Error message if failed")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "OWL AI Agent - Send your prompts to /prompt",
        "docs": "/docs"
    }


@app.post("/prompt", response_model=PromptResponse)
async def process_prompt(request: PromptRequest):
    """Process a user prompt and execute tasks using OWL AI."""
    try:
        if agent is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Agent not initialized"
            )
        
        logger.info("Processing prompt", prompt_length=len(request.prompt))
        
        # Process the prompt with the agent
        response = agent.chat(request.prompt)
        
        if response.success:
            return PromptResponse(
                response=response.content,
                success=True
            )
        else:
            return PromptResponse(
                response="Sorry, I encountered an error processing your request.",
                success=False,
                error=response.error
            )
        
    except Exception as e:
        logger.error("Prompt processing failed", error=str(e))
        return PromptResponse(
            response="Sorry, I encountered an error.",
            success=False,
            error=str(e)
        )


if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "src.api.server:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
