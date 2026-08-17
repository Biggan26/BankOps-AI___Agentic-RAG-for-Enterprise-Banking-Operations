import time
import logging
from config.settings import settings
from src.database.connection import db_session
from src.agent.loop import AgentOrchestrator

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def run_latency_benchmark():
    db = db_session()
    try:
        logger.info("Initializing Latency Benchmark...")
        orchestrator = AgentOrchestrator()
        
        queries = [
            "Customer KYC has expired. What should I do?",
            "UPI failed but the account was debited.",
            "Block card CARD102.",
            "Case CASE-99999 SLA check",
            "Suspicious alert escalation status"
        ]
        
        print("\n" + "="*50)
        print("BANKOPS AI SYSTEM LATENCY BENCHMARK")
        print("="*50)
        
        total_time = 0.0
        for i, q in enumerate(queries):
            start = time.time()
            res = orchestrator.run(query=q, session_id=f"BENCH-{i}", db=db, user_role="customer_support")
            latency = time.time() - start
            total_time += latency
            print(f"Query [{i+1}] Latency: {latency:.4f}s | Intent: {res['intent']} | Steps: {len(res['trace'])}")
            
        print("-"*50)
        print(f"Average System Latency: {total_time / len(queries):.4f}s")
        print(f"Throughput Capacity    : {len(queries) / total_time:.2f} queries/sec")
        print("="*50 + "\n")
        
    except Exception as e:
        logger.error(f"Latency benchmark run failed: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run_latency_benchmark()
