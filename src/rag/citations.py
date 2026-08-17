from typing import List, Dict, Any

class CitationExtractor:
    """Extracts and formats citation elements from search results."""
    
    @staticmethod
    def extract_from_chunks(chunks: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """
        Extract citation references from the retrieved search hits.
        
        Returns:
            List of dicts: [{"source": str, "title": str, "snippet": str}]
        """
        citations = []
        seen = set()
        
        for chunk in chunks:
            meta = chunk["metadata"]
            source = meta.get("source_path", "unknown")
            title = meta.get("title", "Unknown SOP")
            snippet = chunk["text"][:150] + "..."  # Brief snippet
            
            # De-duplicate citations on source path level
            if source not in seen:
                seen.add(source)
                citations.append({
                    "source": source,
                    "title": title,
                    "snippet": snippet
                })
                
        return citations
