from typing import List, Dict, Any

class AgentMetricsCalculator:
    """Evaluates agent intent detection, parameter extraction accuracy, and step counts."""
    
    @staticmethod
    def calculate_intent_accuracy(actual_intent: str, expected_intent: str) -> float:
        return 1.0 if actual_intent == expected_intent else 0.0

    @staticmethod
    def calculate_parameter_accuracy(actual_params: dict, expected_params: dict) -> float:
        """Precision of extracted variables."""
        if not expected_params:
            return 1.0  # None expected, 100% correct
            
        matches = 0
        for k, v in expected_params.items():
            if actual_params.get(k) == v:
                matches += 1
                
        return float(matches) / float(len(expected_params))

    @staticmethod
    def evaluate_step_efficiency(steps_trace: List[dict], max_allowed_steps: int = 10) -> float:
        """Score 1.0 if agent completed within limits, 0.0 if exceeded."""
        return 1.0 if len(steps_trace) <= max_allowed_steps else 0.0
