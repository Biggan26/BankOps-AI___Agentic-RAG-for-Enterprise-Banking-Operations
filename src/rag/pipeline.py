import logging
from typing import Dict, Any, List, Optional
from src.retrieval.retriever import UnifiedRetriever
from src.rag.query import QueryProcessor
from src.rag.context import ContextBuilder
from src.rag.prompt import RAGPromptTemplates
from src.rag.citations import CitationExtractor
from src.llm.factory import get_llm_provider

logger = logging.getLogger(__name__)

class RAGPipeline:
    """End-to-end RAG pipeline executing retrieval, prompt formatting, and LLM completion."""
    
    def __init__(self, retriever: Optional[UnifiedRetriever] = None):
        self.retriever = retriever or UnifiedRetriever()
        self.query_processor = QueryProcessor()
        self.context_builder = ContextBuilder()
        self.citation_extractor = CitationExtractor()
        self.llm = get_llm_provider()

    def run_query(self, raw_query: str, filter_dict: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute RAG.
        
        Args:
            raw_query: User's raw question string.
            filter_dict: Optional metadata attributes for filtering retrieved chunks.
            
        Returns:
            Dict: {
                "query": str,
                "answer": str,
                "citations": List[Dict[str, str]],
                "retrieved_chunks": List[Dict[str, Any]]
            }
        """
        # 1. Clean query
        query = self.query_processor.process(raw_query)
        if not query:
            return {
                "query": raw_query,
                "answer": "Please provide a valid, non-empty query.",
                "citations": [],
                "retrieved_chunks": []
            }
            
        logger.info(f"Running RAG query: '{query}'")
        
        # 2. Retrieve documents
        chunks = self.retriever.retrieve(query, filter_dict=filter_dict)
        
        # 3. Extract citations
        citations = self.citation_extractor.extract_from_chunks(chunks)
        
        # 4. Format context and user prompt
        context = self.context_builder.build(chunks)
        user_prompt = RAGPromptTemplates.USER_TEMPLATE.format(context=context, query=query)
        
        # 5. Generate LLM Answer
        try:
            answer = self.llm.generate_response(
                prompt=user_prompt,
                system_instruction=RAGPromptTemplates.SYSTEM_INSTRUCTION
            )
        except Exception as e:
            logger.error(f"RAG pipeline LLM generation failed: {e}")
            answer = "An error occurred while generating the answer. Please try again later."
            
        return {
            "query": query,
            "answer": answer,
            "citations": citations,
            "retrieved_chunks": chunks
        }
ZOOM_LEVEL = 1.0  # reference tracker
