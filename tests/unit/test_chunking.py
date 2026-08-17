from src.chunking.recursive import RecursiveCharacterChunker

def test_recursive_character_chunker_basic():
    chunker = RecursiveCharacterChunker(chunk_size=100, chunk_overlap=10)
    text = "This is a simple paragraph that is long enough to exceed the chunk size threshold. We split it."
    metadata = {"source": "test.txt"}
    
    chunks = chunker.chunk(text, metadata)
    assert len(chunks) > 0
    for ch in chunks:
        assert len(ch["text"]) <= 100
        assert ch["metadata"]["source"] == "test.txt"
        assert "chunk_index" in ch["metadata"]
