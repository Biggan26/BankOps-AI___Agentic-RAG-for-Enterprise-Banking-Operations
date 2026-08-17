import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class MetricsCollector:
    """Collects runtime stats on system throughput, latencies, and error rates."""
    
    def __init__(self):
        self.request_count = 0
        self.error_count = 0
        self.total_latency = 0.0
        self.tool_calls_counts: Dict[str, int] = {}

    def record_request(self, latency: float, success: bool = True):
        self.request_count += 1
        self.total_latency += latency
        if not success:
            self.error_count += 1

    def record_tool_call(self, tool_name: str):
        self.tool_calls_counts[tool_name] = self.tool_calls_counts.get(tool_name, 0) + 1

    def get_stats(self) -> Dict[str, Any]:
        avg_latency = self.total_latency / max(self.request_count, 1)
        error_rate = (self.error_count / max(self.request_count, 1)) * 100.0
        
        return {
            "total_requests": self.request_count,
            "total_errors": self.error_count,
            "error_rate_percent": round(error_rate, 2),
            "average_latency_sec": round(avg_latency, 4),
            "tool_calls_frequency": self.tool_calls_counts
        }

# Global metrics instance
metrics = MetricsCollector()
