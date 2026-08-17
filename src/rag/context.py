from typing import List, Dict, Any

class ContextBuilder:
    """Formats retrieved vector/lexical search hits into an LLM context block."""
    
    @staticmethod
    def build(chunks: List[Dict[str, Any]]) -> str:
        """
        Convert list of chunk results to formatted string context.
        
        Args:
            chunks: List of retrieved dicts containing 'text' and 'metadata'.
            
        Returns:
            A single formatted string block.
        """
        if not chunks:
            return "No matching policy documents found in the knowledge base."
            
        context_parts = []
        for idx, chunk in enumerate(chunks):
            meta = chunk["metadata"]
            title = meta.get("title", meta.get("filename", "Unknown Policy"))
            source = meta.get("source_path", "unknown")
            text = chunk["text"]
            
            # Formatted text block with markers
            part = (
                f"Document [{idx+1}]: {title}\n"
                f"Source: {source}\n"
                f"Content:\n{text}\n"
                f"---"
            )
            context_parts.append(part)
            
        return "\n\n".join(context_parts)
