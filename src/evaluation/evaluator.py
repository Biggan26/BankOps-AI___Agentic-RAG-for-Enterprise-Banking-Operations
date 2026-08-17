import logging
import time
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from src.agent.loop import AgentOrchestrator
from src.evaluation.datasets import EvaluationDatasetLoader
from src.evaluation.retrieval_metrics import RetrievalMetricsCalculator as RetMC
from src.evaluation.rag_metrics import RAGMetricsCalculator as RAGMC
from src.evaluation.agent_metrics import AgentMetricsCalculator as AgMC

logger = logging.getLogger(__name__)

class AIModelEvaluator:
    """Orchestrates golden benchmark testing and aggregates performance metrics."""
    
    def __init__(self, orchestrator: Optional[AgentOrchestrator] = None):
        self.orchestrator = orchestrator or AgentOrchestrator()

    def evaluate_benchmark(self, db: Session) -> Dict[str, Any]:
        """
        Run the entire benchmark suite.
        
        Returns:
            Dictionary of metrics and individual case runs.
        """
        logger.info("Loading evaluation benchmark dataset...")
        cases = EvaluationDatasetLoader.load()
        logger.info(f"Loaded {len(cases)} evaluation test cases. Commencing runs...")
        
        results = []
        aggregates = {
            "retrieval_recall_at_1": 0.0,
            "retrieval_recall_at_3": 0.0,
            "retrieval_mrr": 0.0,
            "rag_citation_accuracy": 0.0,
            "rag_groundedness": 0.0,
            "agent_intent_accuracy": 0.0,
            "agent_parameter_accuracy": 0.0,
            "agent_step_efficiency": 0.0,
            "latency": 0.0
        }
        
        for idx, case in enumerate(cases):
            case_id = case["id"]
            query = case["query"]
            expected_intent = case["expected_intent"]
            expected_doc = case["expected_document"]
            expected_params = case.get("expected_parameters", {})
            
            logger.info(f"Running Case {case_id}: '{query}'")
            
            # Start timer
            start_time = time.time()
            
            # Execute Agent loop (use temporary session ID)
            session_id = f"EVAL-{case_id}"
            run_res = self.orchestrator.run(
                query=query,
                session_id=session_id,
                db=db,
                user_role="admin"  # Give full permissions for test suite
            )
            
            latency = time.time() - start_time
            
            # Extract actual outcomes
            actual_intent = run_res["intent"]
            actual_params = run_res["parameters"]
            citations = run_res["citations"]
            trace = run_res["trace"]
            tool_results = run_res["tool_results"]
            retrieved_chunks = run_res.get("retrieved_chunks", [])
            
            # Form retrieved sources list
            retrieved_sources = [ch["metadata"].get("source_path", "") for ch in retrieved_chunks]
            retrieved_texts = [ch["text"] for ch in retrieved_chunks]
            
            # Calculate metrics
            recall_1 = RetMC.calculate_recall_at_k(retrieved_sources, expected_doc, 1)
            recall_3 = RetMC.calculate_recall_at_k(retrieved_sources, expected_doc, 3)
            mrr = RetMC.calculate_mrr(retrieved_sources, expected_doc)
            
            citation_ok = RAGMC.verify_citation_correctness(citations, expected_doc)
            groundedness = RAGMC.evaluate_groundedness(run_res["answer"], retrieved_texts)
            
            intent_ok = AgMC.calculate_intent_accuracy(actual_intent, expected_intent)
            params_ok = AgMC.calculate_parameter_accuracy(actual_params, expected_params)
            steps_ok = AgMC.evaluate_step_efficiency(trace)
            
            # Accumulate scores
            aggregates["retrieval_recall_at_1"] += recall_1
            aggregates["retrieval_recall_at_3"] += recall_3
            aggregates["retrieval_mrr"] += mrr
            aggregates["rag_citation_accuracy"] += citation_ok
            aggregates["rag_groundedness"] += groundedness
            aggregates["agent_intent_accuracy"] += intent_ok
            aggregates["agent_parameter_accuracy"] += params_ok
            aggregates["agent_step_efficiency"] += steps_ok
            aggregates["latency"] += latency
            
            case_report = {
                "id": case_id,
                "query": query,
                "expected": {
                    "intent": expected_intent,
                    "document": expected_doc,
                    "parameters": expected_params
                },
                "actual": {
                    "intent": actual_intent,
                    "parameters": actual_params,
                    "answer": run_res["answer"],
                    "citations": citations,
                    "steps_count": len(trace),
                    "tool_results_summary": list(tool_results.keys())
                },
                "metrics": {
                    "recall_at_1": recall_1,
                    "recall_at_3": recall_3,
                    "mrr": mrr,
                    "citation_accuracy": citation_ok,
                    "groundedness": groundedness,
                    "intent_accuracy": intent_ok,
                    "parameter_accuracy": params_ok,
                    "step_efficiency": steps_ok,
                    "latency_sec": latency
                }
            }
            results.append(case_report)
            
        # Calculate averages
        case_count = len(cases)
        if case_count > 0:
            for k in aggregates.keys():
                aggregates[k] = round(aggregates[k] / case_count, 4)
                
        logger.info("Evaluation benchmark runs complete.")
        return {
            "total_cases_run": case_count,
            "average_metrics": aggregates,
            "runs": results
        }
ZOOM_LEVEL_1_13 = 1.0  # reference tracker
