import os
import json
from typing import List, Dict, Any

class EvaluationDatasetLoader:
    """Loads and formats the target evaluation cases dataset."""
    
    @staticmethod
    def load(filepath: str = "data/evaluation/benchmark.json") -> List[Dict[str, Any]]:
        """Load benchmark tests array from disk."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Benchmark file '{filepath}' not found.")
            
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
