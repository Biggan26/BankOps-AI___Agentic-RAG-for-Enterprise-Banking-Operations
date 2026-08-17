import os
import json
import logging
from config.settings import settings
from src.database.connection import db_session
from src.evaluation.evaluator import AIModelEvaluator
from src.evaluation.reports import EvaluationReportFormatter

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Ensure output directories exist
os.makedirs(os.path.join("evaluation", "results"), exist_ok=True)
os.makedirs(os.path.join("evaluation", "reports"), exist_ok=True)

def run_evaluation():
    db = db_session()
    try:
        logger.info("Initializing Evaluation Suite...")
        evaluator = AIModelEvaluator()
        
        # Run benchmark
        report = evaluator.evaluate_benchmark(db)
        
        # Write JSON metrics
        json_path = os.path.join("evaluation", "results", "metrics.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)
        logger.info(f"Raw metrics saved to {json_path}")
        
        # Generate and save Markdown report
        markdown_content = EvaluationReportFormatter.format_to_markdown(report)
        md_path = os.path.join("evaluation", "reports", "evaluation_report.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(markdown_content)
        logger.info(f"Summary markdown report saved to {md_path}")
        
        # Print summary output to terminal
        print("\n" + "="*50)
        print("BANKOPS AI EVALUATION RESULTS SUMMARY")
        print("="*50)
        print(f"Total Cases Run: {report['total_cases_run']}")
        avg = report["average_metrics"]
        print(f"Retrieval Recall@1      : {avg['retrieval_recall_at_1'] * 100}%")
        print(f"Retrieval Recall@3      : {avg['retrieval_recall_at_3'] * 100}%")
        print(f"Retrieval MRR            : {avg['retrieval_mrr']}")
        print(f"RAG Citation Accuracy    : {avg['rag_citation_accuracy'] * 100}%")
        print(f"RAG Groundedness Score   : {avg['rag_groundedness'] * 100}%")
        print(f"Agent Intent Accuracy    : {avg['agent_intent_accuracy'] * 100}%")
        print(f"Agent Parameter Accuracy : {avg['agent_parameter_accuracy'] * 100}%")
        print(f"Agent Step Efficiency   : {avg['agent_step_efficiency'] * 100}%")
        print(f"Average Turn Latency     : {avg['latency']}s")
        print("="*50 + "\n")
        
    except Exception as e:
        logger.error(f"Error during benchmark evaluation run: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    run_evaluation()
