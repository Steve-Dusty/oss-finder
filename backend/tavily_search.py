"""
Tavily AI-powered semantic search integration.
Tavily provides intelligent web search with better context understanding.
"""

import os
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import requests

load_dotenv()

TAVILY_API_BASE = "https://api.tavily.com"


def search_repositories_with_tavily(
    query: str,
    max_results: int = 5,
    include_domains: List[str] = None
) -> List[Dict[str, Any]]:
    """
    Search for repositories using Tavily's AI-powered search.
    
    Args:
        query: Natural language search query
        max_results: Maximum number of results
        include_domains: Domains to focus on (e.g., ["github.com"])
    
    Returns:
        List of search results with context
    """
    api_key = os.getenv("TAVILY_API_KEY")
    
    if not api_key:
        print("⚠️  TAVILY_API_KEY not found, skipping Tavily search")
        return []
    
    url = f"{TAVILY_API_BASE}/search"
    
    payload = {
        "api_key": api_key,
        "query": f"{query} site:github.com",
        "search_depth": "advanced",
        "include_answer": True,
        "include_raw_content": False,
        "max_results": max_results,
        "include_domains": include_domains or ["github.com"]
    }
    
    try:
        print(f"🔍 Tavily searching: {query}")
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for item in data.get("results", []):
            # Extract repo name from GitHub URL
            url = item.get("url", "")
            repo_name = None
            
            if "github.com" in url:
                parts = url.split("github.com/")
                if len(parts) > 1:
                    repo_path = parts[1].rstrip("/").split("/")
                    if len(repo_path) >= 2:
                        repo_name = f"{repo_path[0]}/{repo_path[1]}"
            
            if repo_name:
                results.append({
                    "name": repo_name,
                    "url": url,
                    "title": item.get("title", ""),
                    "content": item.get("content", ""),
                    "score": item.get("score", 0),
                    "source": "tavily"
                })
        
        print(f"✓ Tavily found {len(results)} repositories")
        return results
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Tavily API error: {e}")
        return []
    except Exception as e:
        print(f"❌ Tavily error: {e}")
        return []


def hybrid_search(
    query: str,
    technologies: List[str],
    max_results: int = 10
) -> Dict[str, Any]:
    """
    Hybrid search combining Tavily semantic search with technology keywords.
    
    Args:
        query: Main search query
        technologies: List of extracted technologies
        max_results: Maximum results to return
    
    Returns:
        Dictionary with Tavily results and metadata
    """
    # Build enriched query
    tech_string = " ".join(technologies[:5])
    enriched_query = f"{query} {tech_string} repository"
    
    results = search_repositories_with_tavily(
        query=enriched_query,
        max_results=max_results
    )
    
    return {
        "results": results,
        "query_used": enriched_query,
        "source": "tavily_hybrid",
        "count": len(results)
    }


if __name__ == "__main__":
    # Test
    results = search_repositories_with_tavily(
        query="machine learning python pytorch",
        max_results=3
    )
    
    print("\n" + "="*80)
    print("TAVILY TEST RESULTS")
    print("="*80)
    for result in results:
        print(f"\n{result['name']}")
        print(f"  🎯 Score: {result['score']}")
        print(f"  📝 {result['content'][:100]}...")
        print(f"  🔗 {result['url']}")
