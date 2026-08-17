from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from src.database.connection import get_db
from src.api.schemas import ChatRequest, ChatResponse
from src.agent.loop import AgentOrchestrator

router = APIRouter()

# Instantiate single global orchestrator to share memory cache across requests
orchestrator = AgentOrchestrator()

@router.post("/chat", response_model=ChatResponse)
def execute_chat_turn(payload: ChatRequest, db: Session = Depends(get_db)):
    """
    Submit an operational query to the BankOps Agent.
    Runs the full ReAct loop, checks parameters/memory, executes tools, and runs RAG retrieval.
    """
    try:
        result = orchestrator.run(
            query=payload.query,
            session_id=payload.session_id,
            db=db,
            user_role=payload.role
        )
        return ChatResponse(
            answer=result["answer"],
            citations=result["citations"],
            trace=result["trace"],
            intent=result["intent"],
            parameters=result["parameters"],
            tool_results=result["tool_results"]
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Agent loop error: {str(e)}")
ZOOM_LEVEL_1_8 = 1.0  # reference tracker
