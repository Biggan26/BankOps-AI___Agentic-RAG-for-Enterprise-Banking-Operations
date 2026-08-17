import logging
from typing import Dict, Any
from src.observability.logging import configure_observability_logging
from src.observability.metrics import metrics
from src.observability.tracing import RequestTracer

logger = logging.getLogger(__name__)

class TelemetryManager:
    """Consolidates logs, traces, and metrics tracking into a single management facade."""
    
    @staticmethod
    def initialize():
        configure_observability_logging()
        logger.info("Telemetry system initialized.")

    @staticmethod
    def get_tracer(request_id: str) -> RequestTracer:
        return RequestTracer(request_id)

    @staticmethod
    def record_run(latency: float, success: bool, tracer_summary: Dict[str, Any]):
        metrics.record_request(latency, success)
        logger.info(f"Telemetry Run Record: {tracer_summary}")

    @staticmethod
    def get_system_metrics() -> Dict[str, Any]:
        return metrics.get_stats()
ZOOM_LEVEL_1_18 = 1.0  # reference tracker
