"""
Query Weaviate to get stored PDF content and extract search keywords.
"""

from pathlib import Path
from dotenv import dotenv_values
import weaviate
from weaviate.classes.init import Auth
from typing import List, Dict, Any

# Load backend/.env (go up one directory from rag/)
env = dotenv_values(Path(__file__).resolve().parent.parent / ".env")


def query_all_documents() -> List[Dict[str, Any]]:
    """
    Query Weaviate to get all stored document chunks.
    
    Returns:
        List of document chunks with content
    """
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=env["WEAVIATE_URL"],
        auth_credentials=Auth.api_key(env["WEAVIATE_API_KEY"]),
    )
    
    try:
        if not client.collections.exists("ResearchPaper"):
            print("⚠️  No ResearchPaper collection found in Weaviate")
            client.close()
            return []
        
        collection = client.collections.get("ResearchPaper")
        
        # Query all objects
        response = collection.query.fetch_objects(limit=100)
        
        documents = []
        for obj in response.objects:
            documents.append({
                "filename": obj.properties.get("filename"),
                "chunk_text": obj.properties.get("chunk_text"),
                "chunk_index": obj.properties.get("chunk_index"),
                "markdown_content": obj.properties.get("markdown_content"),
                "parsed_at": obj.properties.get("parsed_at")
            })
        
        print(f"✓ Retrieved {len(documents)} document chunks from Weaviate")
        client.close()
        return documents
        
    except Exception as e:
        print(f"❌ Error querying Weaviate: {e}")
        client.close()
        return []


def semantic_search_documents(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Perform semantic search on stored documents using Weaviate's vector search.
    
    Args:
        query: Natural language search query
        limit: Maximum number of results
    
    Returns:
        List of semantically similar document chunks with similarity scores
    """
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=env["WEAVIATE_URL"],
        auth_credentials=Auth.api_key(env["WEAVIATE_API_KEY"]),
    )
    
    try:
        if not client.collections.exists("ResearchPaper"):
            print("⚠️  No ResearchPaper collection found in Weaviate")
            client.close()
            return []
        
        collection = client.collections.get("ResearchPaper")
        
        # Perform semantic search using near_text
        response = collection.query.near_text(
            query=query,
            limit=limit,
            return_metadata=['distance']
        )
        
        results = []
        for obj in response.objects:
            # Distance is converted to similarity (lower distance = higher similarity)
            similarity = 1 - obj.metadata.distance if obj.metadata.distance else 0
            
            results.append({
                "filename": obj.properties.get("filename"),
                "chunk_text": obj.properties.get("chunk_text"),
                "chunk_index": obj.properties.get("chunk_index"),
                "markdown_content": obj.properties.get("markdown_content"),
                "similarity_score": round(similarity, 3),
                "distance": obj.metadata.distance
            })
        
        print(f"✓ Semantic search found {len(results)} relevant chunks for: '{query}'")
        client.close()
        return results
        
    except Exception as e:
        print(f"❌ Error in semantic search: {e}")
        import traceback
        traceback.print_exc()
        client.close()
        return []


def multi_query_semantic_search(queries: List[str], limit_per_query: int = 5) -> List[Dict[str, Any]]:
    """
    Perform semantic search with multiple queries and combine results.
    
    Args:
        queries: List of search queries
        limit_per_query: Results per query
    
    Returns:
        Combined and deduplicated results
    """
    all_results = []
    seen_chunks = set()
    
    for query in queries:
        results = semantic_search_documents(query, limit=limit_per_query)
        
        for result in results:
            # Create unique identifier for deduplication
            chunk_id = f"{result['filename']}_{result['chunk_index']}"
            
            if chunk_id not in seen_chunks:
                seen_chunks.add(chunk_id)
                all_results.append(result)
    
    # Sort by similarity score
    all_results.sort(key=lambda x: x['similarity_score'], reverse=True)
    
    return all_results


def extract_technologies_from_documents(documents: List[Dict[str, Any]]) -> List[str]:
    """
    Extract technology keywords from document content.
    
    Args:
        documents: List of document chunks from Weaviate
    
    Returns:
        List of extracted technology keywords
    """
    # Combine all text
    all_text = " ".join([
        doc.get("chunk_text", "") + " " + doc.get("markdown_content", "")
        for doc in documents
    ]).lower()
    
    # Technology keywords to look for
    tech_terms = {
        # ML/AI Frameworks
        "tensorflow", "pytorch", "keras", "scikit-learn", "xgboost", "lightgbm",
        "huggingface", "transformers", "bert", "gpt", "llama", "stable-diffusion",
        
        # Web Frameworks
        "react", "vue", "angular", "nextjs", "django", "flask", "fastapi",
        "express", "spring-boot", "ruby-on-rails",
        
        # Languages
        "python", "javascript", "typescript", "java", "go", "rust", "c++", "cpp",
        "kotlin", "swift", "scala",
        
        # Cloud/DevOps
        "kubernetes", "docker", "aws", "azure", "gcp", "terraform", "ansible",
        
        # Databases
        "postgresql", "mongodb", "mysql", "redis", "elasticsearch", "cassandra",
        
        # Data Science
        "pandas", "numpy", "matplotlib", "jupyter", "spark", "hadoop",
        
        # Topics
        "machine-learning", "deep-learning", "nlp", "computer-vision",
        "data-science", "neural-networks", "reinforcement-learning",
        "natural-language-processing", "image-processing", "computer vision",
        "artificial intelligence", "data analysis", "big data"
    }
    
    found_terms = []
    for term in tech_terms:
        if term in all_text:
            found_terms.append(term)
    
    # Remove duplicates and return
    return list(set(found_terms))


def get_search_context(use_semantic: bool = True) -> Dict[str, Any]:
    """
    Get comprehensive search context from Weaviate documents.
    
    Args:
        use_semantic: Whether to use semantic search for better keyword extraction
    
    Returns:
        Dictionary with extracted keywords, technologies, and full text
    """
    documents = query_all_documents()
    
    if not documents:
        return {
            "has_documents": False,
            "technologies": [],
            "document_count": 0,
            "full_text": "",
            "semantic_concepts": []
        }
    
    technologies = extract_technologies_from_documents(documents)
    
    # Get full text (limited)
    full_text = " ".join([
        doc.get("chunk_text", "")[:500]  # First 500 chars per chunk
        for doc in documents[:10]  # First 10 chunks
    ])
    
    # Use semantic search to find relevant concepts
    semantic_concepts = []
    if use_semantic and technologies:
        print("🔍 Using semantic search to find related concepts...")
        
        # Search for semantically similar content using discovered technologies
        search_queries = [
            f"open source {tech} projects" for tech in technologies[:3]
        ]
        
        semantic_results = multi_query_semantic_search(search_queries, limit_per_query=3)
        
        # Extract additional concepts from semantic results
        for result in semantic_results:
            if result['similarity_score'] > 0.7:  # High similarity threshold
                semantic_concepts.append({
                    "text": result['chunk_text'][:200],
                    "similarity": result['similarity_score']
                })
        
        print(f"✓ Found {len(semantic_concepts)} semantically relevant concepts")
    
    return {
        "has_documents": True,
        "technologies": technologies,
        "document_count": len(documents),
        "documents": documents,
        "full_text": full_text[:2000],  # Limit to 2000 chars
        "semantic_concepts": semantic_concepts
    }


if __name__ == "__main__":
    # Test
    context = get_search_context()
    print("\n" + "="*80)
    print("WEAVIATE QUERY TEST")
    print("="*80)
    print(f"Documents found: {context['document_count']}")
    print(f"Technologies extracted: {context['technologies']}")
    print(f"\nSample text:\n{context['full_text'][:200]}...")
