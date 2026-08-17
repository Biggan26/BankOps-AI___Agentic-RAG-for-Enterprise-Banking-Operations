import hashlib

class HashUtilities:
    """Helper class to compute text MD5/SHA256 hashes."""
    
    @staticmethod
    def compute_md5(text: str) -> str:
        """Compute MD5 hash of text."""
        if not text:
            return ""
        return hashlib.md5(text.encode('utf-8')).hexdigest()

    @staticmethod
    def compute_sha256(text: str) -> str:
        """Compute SHA256 hash of text."""
        if not text:
            return ""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
