import os
from typing import Dict, Any

class MetadataExtractor:
    """Extracts metadata from file paths and names for search filtering."""
    
    @staticmethod
    def extract(document: Dict[str, Any], base_dir: str = "data/documents") -> Dict[str, Any]:
        filepath = document["filepath"]
        filename = document["filename"]
        
        # Absolute base path normalization
        abs_base = os.path.abspath(base_dir)
        relative_path = os.path.relpath(filepath, abs_base)
        
        # Extract folder structure to determine category
        path_parts = relative_path.split(os.sep)
        
        # Determine domain (the folder directly under documents/, e.g., kyc, cards)
        if len(path_parts) > 1:
            domain = path_parts[0]
            category = "/".join(path_parts[:-1])
        else:
            domain = "general"
            category = "uncategorized"
            
        metadata = {
            "source_path": relative_path,
            "filename": filename,
            "domain": domain,
            "category": category,
            "title": document.get("title", filename),
            "version": "1.0",
            "effective_date": "2026-08-17"  # Default reference date matching execution
        }
        
        doc_with_meta = document.copy()
        doc_with_meta["metadata"] = metadata
        return doc_with_meta
