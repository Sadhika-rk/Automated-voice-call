"""Custom exceptions for the Knowledge Base service"""


class KnowledgeBaseException(Exception):
    """Raised when the knowledge base encounters an internal error"""
    pass


class DocumentNotFoundException(Exception):
    """Raised when a requested document or course is not found"""
    pass


class EligibilityCheckException(Exception):
    """Raised when eligibility check inputs are invalid"""
    pass


class VectorStoreException(Exception):
    """Raised when FAISS vector store operations fail"""
    pass
