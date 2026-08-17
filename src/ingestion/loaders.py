import os
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class DocumentLoader:
    """Discovers and loads raw text documents from a directory."""
    
    def __init__(self, base_dir: str = "data/documents"):
        self.base_dir = base_dir

    def load(self) -> List[Dict[str, Any]]:
        """
        Scan document directories recursively and load files.
        
        Returns:
            A list of dicts with keys: "raw_text", "filepath", "filename".
        """
        documents = []
        if not os.path.exists(self.base_dir):
            logger.warning(f"Documents directory '{self.base_dir}' does not exist.")
            return []

        for root, _, files in os.walk(self.base_dir):
            for file in files:
                # We prioritize Markdown and text files
                if file.endswith((".md", ".txt")):
                    filepath = os.path.join(root, file)
                    try:
                        with open(filepath, "r", encoding="utf-8") as f:
                            raw_text = f.read()
                        documents.append({
                            "raw_text": raw_text,
                            "filepath": os.path.abspath(filepath),
                            "filename": file
                        })
                        logger.info(f"Loaded file: {file}")
                    except Exception as e:
                        logger.error(f"Failed to read file {file}: {e}")
                        
        logger.info(f"Total documents loaded: {len(documents)}")
        return documents
