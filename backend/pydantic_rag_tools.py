"""
PydanticAI tools for semantic RAG Q&A about uploaded PDFs.
These tools allow the agent to answer questions using Weaviate semantic search.
"""

from pydantic_ai import RunContext
from typing import Optional
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from rag.semantic_rag import (
    semantic_rag_query,
    get_document_summary,
    semantic_search_with_filters,
    multi_hop_semantic_query
)


def search_pdf_content(question: str, limit: int = 5) -> str:
    """
    Tool for PydanticAI: Search PDF content semantically.
    
    Use this tool when the user asks questions about the uploaded PDFs.
    
    Args:
        question: The user's question about the PDF content
        limit: Maximum number of relevant chunks to retrieve
    
    Returns:
        Relevant context from the PDFs
    """
    result = semantic_rag_query(question, limit=limit)
    
    if not result["answer_ready"]:
        return "No relevant information found in the uploaded documents. Please upload PDFs first."
    
    # Return formatted context for the agent
    response = f"Found {result['num_chunks']} relevant sections:\n\n"
    response += result["context_text"]
    
    return response


def list_uploaded_documents() -> str:
    """
    Tool for PydanticAI: Get a list of uploaded documents.
    
    Use this tool when the user asks what documents are available.
    
    Returns:
        Summary of uploaded documents
    """
    summary = get_document_summary()
    
    if not summary["has_documents"]:
        return "No documents have been uploaded yet."
    
    response = f"I have access to {summary['document_count']} document(s):\n\n"
    for doc in summary["documents"]:
        response += f"- {doc['filename']} ({doc['chunk_count']} sections)\n"
    
    return response


def search_specific_document(filename: str, question: str, limit: int = 3) -> str:
    """
    Tool for PydanticAI: Search within a specific document.
    
    Use this tool when the user asks about a specific document.
    
    Args:
        filename: The name of the document to search
        question: The question about that document
        limit: Maximum number of chunks
    
    Returns:
        Context from the specified document
    """
    result = semantic_search_with_filters(question, filename=filename, limit=limit)
    
    if not result["success"] or not result["context"]:
        return f"No relevant information found in {filename}."
    
    response = f"From {filename}:\n\n"
    response += result["context_text"]
    
    return response


def answer_complex_question(main_question: str, related_questions: list[str]) -> str:
    """
    Tool for PydanticAI: Multi-hop semantic search for complex questions.
    
    Use this tool when you need to gather information from multiple perspectives
    to answer a complex question.
    
    Args:
        main_question: The primary question
        related_questions: List of related questions to help gather comprehensive context
    
    Returns:
        Combined context from multiple semantic searches
    """
    all_questions = [main_question] + related_questions
    result = multi_hop_semantic_query(all_questions, limit_per_question=2)
    
    if not result["answer_ready"]:
        return "No relevant information found."
    
    response = f"Gathered context from {result['num_chunks']} relevant sections:\n\n"
    response += result["context_text"]
    
    return response


# Tool definitions for PydanticAI Agent
RAG_TOOLS = [
    search_pdf_content,
    list_uploaded_documents,
    search_specific_document,
    answer_complex_question
]
