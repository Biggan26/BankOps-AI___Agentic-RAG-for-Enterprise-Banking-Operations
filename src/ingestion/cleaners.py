import re
from typing import Dict, Any

class DocumentCleaner:
    """Cleans raw text data by removing excessive whitespace and normalization."""
    
    @staticmethod
    def clean(document: Dict[str, Any]) -> Dict[str, Any]:
        text = document["raw_text"]
        
        # Replace multiple spaces with a single space
        text = re.sub(r'[ \t]+', ' ', text)
        
        # Replace more than two newlines with exactly two newlines (to preserve markdown paragraphs)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Strip leading/trailing whitespaces
        text = text.strip()
        
        cleaned_doc = document.copy()
        cleaned_doc["raw_text"] = text
        return cleaned_doc
