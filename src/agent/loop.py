import logging
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from src.agent.state import AgentState
from src.agent.planner import AgentPlanner
from src.agent.executor import AgentExecutor
from src.rag.pipeline import RAGPipeline
from src.memory.manager import MemoryManager
from src.llm.factory import get_llm_provider
from src.agent.policies import AgentPolicies

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """Coordinates session memory, planning, database tools, RAG policies, and answer synthesis."""
    
    def __init__(self, memory_manager: Optional[MemoryManager] = None):
        self.memory = memory_manager or MemoryManager()
        self.planner = AgentPlanner()
        self.executor = AgentExecutor()
        self.rag = RAGPipeline()
        self.llm = get_llm_provider()

    def run(self, query: str, session_id: str, db: Session, user_role: str = "customer_support") -> Dict[str, Any]:
        """
        Execute a complete agent loop turn.
        
        Args:
            query: The user's input query.
            session_id: Session ID for memory.
            db: Database session.
            user_role: The role of the employee calling the agent.
            
        Returns:
            Dict containing answer, citations, steps trace, and parameters.
        """
        logger.info(f"Agent Orchestrator run started. Session: {session_id}, Role: {user_role}")
        
        # 1. Initialize State
        state = AgentState(session_id=session_id, user_role=user_role)
        state.add_step("user_input", query)
        
        # 2. Fetch Session History
        history = self.memory.get_session_history(session_id)
        
        # 3. Plan Phase (Detect Intent & Extract Parameters)
        self.planner.plan(state, history)
        
        # 4. Tool Execution Phase (Modify database state or fetch structured records)
        try:
            self.executor.execute_tools(state, db)
        except Exception as e:
            logger.error(f"Executor failed during agent loop: {e}")
            state.add_step("executor_failure", f"Execution error: {e}")
            state.tool_results["error"] = f"Tool execution failed: {e}"
            
        # 5. RAG Retrieval Phase (Fetch supporting banking policies)
        # Search by query, filtering by domain subfolders if intent maps directly
        domain_filter = None
        if state.intent == "KYC_CHECK":
            domain_filter = {"domain": "kyc"}
        elif state.intent == "CARD_BLOCK":
            domain_filter = {"domain": "cards"}
        elif state.intent == "FAILED_TRANSACTION":
            domain_filter = {"domain": "payments"}
        elif state.intent == "COMPLAINT_ESCALATION":
            domain_filter = {"domain": "complaints"}
        elif state.intent == "FRAUD_ESCALATION":
            domain_filter = {"domain": "fraud"}
            
        state.add_step("rag_search_start", f"Retrieving policy documents. Filter: {domain_filter}")
        rag_res = self.rag.run_query(query, filter_dict=domain_filter)
        state.retrieved_chunks = rag_res.get("retrieved_chunks", [])
        state.add_step("rag_search_complete", f"Retrieved {len(state.retrieved_chunks)} policy chunks.")
        
        # 6. Response Synthesis Phase (Feed history + DB outputs + policy context to LLM)
        # Build history text
        history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in history])
        if not history_text:
            history_text = "No previous messages."
            
        # Build context from chunks
        from src.rag.context import ContextBuilder
        context_block = ContextBuilder.build(state.retrieved_chunks)
        
        # Build DB outputs block
        db_outputs_block = str(state.tool_results)
        
        # Format final LLM prompt
        final_prompt = AgentPolicies.DENSE_PROMPT.format(
            history=history_text,
            db_outputs=db_outputs_block,
            context=context_block,
            query=query
        )
        
        try:
            state.add_step("llm_generation_start", "Generating final response from LLM...")
            answer = self.llm.generate_response(
                prompt=final_prompt,
                system_instruction=AgentPolicies.SYSTEM_INSTRUCTION
            )
            state.response = answer
            state.add_step("llm_generation_complete", "Response generated.")
        except Exception as e:
            logger.error(f"LLM generation failed in Orchestrator: {e}")
            state.response = f"I apologize, but I encountered an error synthesizing the final response. Details: {e}"
            state.add_step("llm_generation_error", f"LLM error: {e}")
            
        # 7. Update Session memory
        self.memory.add_session_message(session_id, "user", query)
        self.memory.add_session_message(session_id, "assistant", state.response)
        
        # Update long term summary if customer details are present
        customer_id = state.parameters.get("customer_id")
        if customer_id and "error" not in state.tool_results:
            summary = f"Handled workflow '{state.intent}' for customer {customer_id}. Actions: {list(state.tool_results.keys())}."
            self.memory.save_customer_summary(customer_id, summary)

        return {
            "answer": state.response,
            "citations": rag_res.get("citations", []),
            "trace": state.steps,
            "intent": state.intent,
            "parameters": state.parameters,
            "tool_results": state.tool_results,
            "retrieved_chunks": state.retrieved_chunks
        }
ZOOM_LEVEL_1_5 = 1.0  # reference tracker
