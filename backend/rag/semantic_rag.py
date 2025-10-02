"""
Semantic RAG query functions for PydanticAI agent.
These tools allow the agent to semantically search PDF content.
"""

from pathlib import Path
from dotenv import dotenv_values
import weaviate
from weaviate.classes.init import Auth
from typing import List, Dict, Any, Optional

# Load backend/.env
env = dotenv_values(Path(__file__).resolve().parent.parent / ".env")


def semantic_rag_query(
    question: str,
    limit: int = 5,
    similarity_threshold: float = 0.5
) -> Dict[str, Any]:
    """
    Semantic RAG query for answering questions about uploaded PDFs.
    This is the main function PydanticAI will use.
    
    Args:
        question: Natural language question about the PDFs
        limit: Maximum number of relevant chunks to return
        similarity_threshold: Minimum similarity score (0-1)
    
    Returns:
        Dictionary with relevant context and metadata
    """
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=env["WEAVIATE_URL"],
        auth_credentials=Auth.api_key(env["WEAVIATE_API_KEY"]),
    )
    
    try:
        if not client.collections.exists("ResearchPaper"):
            return {
                "success": False,
                "message": "No documents uploaded yet",
                "context": [],
                "answer_ready": False
            }
        
        collection = client.collections.get("ResearchPaper")
        
        # Semantic search using vector similarity
        print(f"🔍 Semantic RAG query: {question}")
        response = collection.query.near_text(
            query=question,
            limit=limit,
            return_metadata=['distance', 'certainty']
        )
        
        # Filter by similarity threshold
        relevant_chunks = []
        for obj in response.objects:
            similarity = 1 - obj.metadata.distance if obj.metadata.distance else 0
            
            if similarity >= similarity_threshold:
                relevant_chunks.append({
                    "text": obj.properties.get("chunk_text", ""),
                    "filename": obj.properties.get("filename", ""),
                    "chunk_index": obj.properties.get("chunk_index", 0),
                    "similarity": round(similarity, 3),
                    "certainty": round(obj.metadata.certainty, 3) if obj.metadata.certainty else 0
                })
        
        # Sort by similarity
        relevant_chunks.sort(key=lambda x: x['similarity'], reverse=True)
        
        print(f"✓ Found {len(relevant_chunks)} relevant chunks (similarity >= {similarity_threshold})")
        
        # Build context string for the agent
        context_text = "\n\n---\n\n".join([
            f"[Source: {chunk['filename']}, Chunk {chunk['chunk_index']}, Similarity: {chunk['similarity']}]\n{chunk['text']}"
            for chunk in relevant_chunks
        ])
        
        client.close()
        
        return {
            "success": True,
            "question": question,
            "context": relevant_chunks,
            "context_text": context_text,
            "num_chunks": len(relevant_chunks),
            "answer_ready": len(relevant_chunks) > 0
        }
        
    except Exception as e:
        print(f"❌ Semantic RAG error: {e}")
        import traceback
        traceback.print_exc()
        client.close()
        return {
            "success": False,
            "message": f"Error: {str(e)}",
            "context": [],
            "answer_ready": False
        }


def multi_hop_semantic_query(
    questions: List[str],
    limit_per_question: int = 3
) -> Dict[str, Any]:
    """
    Multi-hop semantic search for complex questions.
    Useful when the agent needs to gather context from multiple perspectives.
    
    Args:
        questions: List of related questions to search for
        limit_per_question: Max chunks per question
    
    Returns:
        Combined semantic results
    """
    all_chunks = []
    seen_chunks = set()
    
    for question in questions:
        result = semantic_rag_query(question, limit=limit_per_question)
        
        if result["success"]:
            for chunk in result["context"]:
                # Deduplicate by filename + chunk_index
                chunk_id = f"{chunk['filename']}_{chunk['chunk_index']}"
                if chunk_id not in seen_chunks:
                    seen_chunks.add(chunk_id)
                    all_chunks.append(chunk)
    
    # Sort by similarity
    all_chunks.sort(key=lambda x: x['similarity'], reverse=True)
    
    # Build combined context
    context_text = "\n\n---\n\n".join([
        f"[Source: {chunk['filename']}, Chunk {chunk['chunk_index']}, Similarity: {chunk['similarity']}]\n{chunk['text']}"
        for chunk in all_chunks
    ])
    
    return {
        "success": True,
        "questions": questions,
        "context": all_chunks,
        "context_text": context_text,
        "num_chunks": len(all_chunks),
        "answer_ready": len(all_chunks) > 0
    }


def get_document_summary() -> Dict[str, Any]:
    """
    Get a summary of all uploaded documents for context.
    Useful for the agent to know what documents are available.
    
    Returns:
        Dictionary with document metadata
    """
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=env["WEAVIATE_URL"],
        auth_credentials=Auth.api_key(env["WEAVIATE_API_KEY"]),
    )
    
    try:
        if not client.collections.exists("ResearchPaper"):
            return {
                "has_documents": False,
                "documents": []
            }
        
        collection = client.collections.get("ResearchPaper")
        response = collection.query.fetch_objects(limit=100)
        
        # Group by filename
        documents = {}
        for obj in response.objects:
            filename = obj.properties.get("filename", "unknown")
            if filename not in documents:
                documents[filename] = {
                    "filename": filename,
                    "chunk_count": 0,
                    "parsed_at": obj.properties.get("parsed_at")
                }
            documents[filename]["chunk_count"] += 1
        
        client.close()
        
        return {
            "has_documents": True,
            "document_count": len(documents),
            "documents": list(documents.values()),
            "total_chunks": sum(d["chunk_count"] for d in documents.values())
        }
        
    except Exception as e:
        print(f"❌ Error getting document summary: {e}")
        client.close()
        return {
            "has_documents": False,
            "documents": []
        }


def semantic_search_with_filters(
    question: str,
    filename: Optional[str] = None,
    limit: int = 5
) -> Dict[str, Any]:
    """
    Semantic search with optional filename filter.
    Useful when the agent wants to search within a specific document.
    
    Args:
        question: Natural language question
        filename: Optional filename to filter by
        limit: Maximum results
    
    Returns:
        Filtered semantic search results
    """
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=env["WEAVIATE_URL"],
        auth_credentials=Auth.api_key(env["WEAVIATE_API_KEY"]),
    )
    
    try:
        if not client.collections.exists("ResearchPaper"):
            return {"success": False, "context": []}
        
        collection = client.collections.get("ResearchPaper")
        
        # Build query with optional filter
        if filename:
            from weaviate.classes.query import Filter
            response = collection.query.near_text(
                query=question,
                limit=limit,
                where=Filter.by_property("filename").equal(filename),
                return_metadata=['distance']
            )
        else:
            response = collection.query.near_text(
                query=question,
                limit=limit,
                return_metadata=['distance']
            )
        
        results = []
        for obj in response.objects:
            similarity = 1 - obj.metadata.distance if obj.metadata.distance else 0
            results.append({
                "text": obj.properties.get("chunk_text", ""),
                "filename": obj.properties.get("filename", ""),
                "chunk_index": obj.properties.get("chunk_index", 0),
                "similarity": round(similarity, 3)
            })
        
        context_text = "\n\n---\n\n".join([
            f"[Source: {r['filename']}, Chunk {r['chunk_index']}]\n{r['text']}"
            for r in results
        ])
        
        client.close()
        
        return {
            "success": True,
            "context": results,
            "context_text": context_text,
            "filtered_by": filename
        }
        
    except Exception as e:
        print(f"❌ Filtered search error: {e}")
        client.close()
        return {"success": False, "context": []}


if __name__ == "__main__":
    # Test semantic RAG
    print("\n" + "="*80)
    print("SEMANTIC RAG TEST")
    print("="*80)
    
    # Test 1: Basic query
    result = semantic_rag_query("What machine learning frameworks are mentioned?", limit=3)
    print(f"\nQuery: {result.get('question')}")
    print(f"Found: {result.get('num_chunks')} relevant chunks")
    
    if result["answer_ready"]:
        print("\nTop result:")
        print(result["context"][0]["text"][:200] + "...")
    
    # Test 2: Document summary
    summary = get_document_summary()
    print(f"\n\nDocuments uploaded: {summary['document_count']}")
    for doc in summary.get('documents', []):
        print(f"  - {doc['filename']}: {doc['chunk_count']} chunks")
