import re
from typing import Dict, Any

class DocumentParser:
    """Parses raw text documents to extract metadata like title."""
    
    @staticmethod
    def parse(document: Dict[str, Any]) -> Dict[str, Any]:
        raw_text = document["raw_text"]
        title = "Untitled Document"
        
        # Extract title from first markdown header if present
        match = re.search(r'^#\s+(.+)$', raw_text, re.MULTILINE)
        if match:
            title = match.group(1).strip()
        else:
            # Fallback to filename without extension
            filename = document["filename"]
            title = re.sub(r'\.[^.]+$', '', filename).replace('_', ' ').title()
            
        return {
            **document,
            "title": title
        }
