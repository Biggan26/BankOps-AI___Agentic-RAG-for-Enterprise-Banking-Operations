from typing import Dict, Any, Optional
from qdrant_client.models import Filter, FieldCondition, MatchValue

def build_qdrant_filter(filter_dict: Optional[Dict[str, Any]]) -> Optional[Filter]:
    """
    Build a Qdrant query filter from a dictionary of criteria.
    
    Args:
        filter_dict: Key-value metadata criteria (e.g. {"category": "kyc"}).
        
    Returns:
        A Qdrant Filter object or None.
    """
    if not filter_dict:
        return None
        
    conditions = []
    for key, val in filter_dict.items():
        if val is not None:
            conditions.append(FieldCondition(
                key=key,
                match=MatchValue(value=val)
            ))
            
    return Filter(must=conditions) if conditions else None
