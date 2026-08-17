import time
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class RequestTracer:
    """Lightweight tracer measuring time spent in various processing phases."""
    
    def __init__(self, request_id: str):
        self.request_id = request_id
        self.start_time = time.time()
        self.spans: List[Dict[str, Any]] = []

    def start_span(self, name: str):
        """Register the start of a timed execution span."""
        self.spans.append({
            "name": name,
            "start": time.time(),
            "end": None,
            "duration": None
        })

    def end_span(self, name: str):
        """Close the span and log its total duration in seconds."""
        end_time = time.time()
        for span in reversed(self.spans):
            if span["name"] == name and span["end"] is None:
                span["end"] = end_time
                span["duration"] = round(end_time - span["start"], 4)
                logger.info(f"Trace Span [{self.request_id}] - '{name}' took {span['duration']}s")
                break

    def get_summary(self) -> Dict[str, Any]:
        """Compile a summary of spans and total elapsed time."""
        total_elapsed = round(time.time() - self.start_time, 4)
        return {
            "request_id": self.request_id,
            "total_latency_sec": total_elapsed,
            "spans": [{"name": s["name"], "duration": s["duration"]} for s in self.spans if s["end"] is not None]
        }
ZOOM_LEVEL_1_17 = 1.0  # reference tracker
