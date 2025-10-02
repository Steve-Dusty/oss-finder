"""
GitHub search functionality using PyGithub.
This module provides tools for PydanticAI agent to search GitHub repositories.
"""

import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# GitHub API - will use PyGithub or requests
# For now, let's use the REST API directly with requests (no extra dependencies)
import requests

GITHUB_API_BASE = "https://api.github.com"


def search_github_repositories(
    query: str,
    min_stars: int = 10,
    min_forks: int = 0,
    language: Optional[str] = None,
    max_results: int = 10
) -> List[Dict[str, Any]]:
    """
    Search GitHub repositories using the GitHub REST API.
    Focus on description/content match rather than popularity.
    
    Args:
        query: Search query (keywords, topics, etc.)
        min_stars: Minimum number of stars (lowered to prioritize relevance)
        min_forks: Minimum number of forks
        language: Programming language filter
        max_results: Maximum number of results to return
    
    Returns:
        List of repository dictionaries with details
    """
    # Build search query - focus on description and content
    search_parts = [f"{query} in:description,readme"]
    
    # Lower bar for stars/forks to get more relevant matches
    if min_stars > 0:
        search_parts.append(f"stars:>={min_stars}")
    if min_forks > 0:
        search_parts.append(f"forks:>={min_forks}")
    
    if language:
        search_parts.append(f"language:{language}")
    
    # Add quality filters
    search_parts.append("archived:false")  # Exclude archived repos
    
    search_query = " ".join(search_parts)
    
    # GitHub API endpoint
    url = f"{GITHUB_API_BASE}/search/repositories"
    
    # Headers (add token if available for higher rate limits)
    headers = {
        "Accept": "application/vnd.github.v3+json"
    }
    
    github_token = os.getenv("GITHUB_TOKEN")
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    # Parameters - sort by relevance (best match) instead of stars
    params = {
        "q": search_query,
        "sort": "best-match",  # Changed from "stars" to "best-match" for description relevance
        "order": "desc",
        "per_page": max_results
    }
    
    try:
        print(f"🔍 Searching GitHub: {search_query}")
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        repositories = []
        
        for item in data.get("items", [])[:max_results]:
            repo = {
                "name": item["full_name"],
                "url": item["html_url"],
                "description": item["description"] or "No description",
                "stars": item["stargazers_count"],
                "forks": item["forks_count"],
                "language": item["language"] or "Unknown",
                "topics": item.get("topics", []),
                "created_at": item["created_at"],
                "updated_at": item["updated_at"],
                "license": item["license"]["name"] if item.get("license") else None,
                "homepage": item.get("homepage"),
                "open_issues": item["open_issues_count"],
                "watchers": item["watchers_count"]
            }
            repositories.append(repo)
        
        print(f"✓ Found {len(repositories)} repositories")
        return repositories
        
    except requests.exceptions.RequestException as e:
        print(f"❌ GitHub API error: {e}")
        return []


def search_multiple_queries(
    queries: List[str],
    min_stars: int = 10,
    language: Optional[str] = None,
    max_per_query: int = 5
) -> List[Dict[str, Any]]:
    """
    Search GitHub with multiple queries and combine results.
    Prioritizes description relevance over popularity.
    
    Args:
        queries: List of search queries
        min_stars: Minimum stars filter (lowered to prioritize relevance)
        language: Programming language filter
        max_per_query: Max results per query
    
    Returns:
        Combined and deduplicated list of repositories
    """
    all_repos = []
    seen_names = set()
    
    for query in queries:
        repos = search_github_repositories(
            query=query,
            min_stars=min_stars,
            language=language,
            max_results=max_per_query
        )
        
        # Deduplicate
        for repo in repos:
            if repo["name"] not in seen_names:
                seen_names.add(repo["name"])
                all_repos.append(repo)
    
    # Don't sort - return in relevance order from GitHub's best-match
    # Sorting will be done later based on description matching score
    return all_repos


def get_repository_readme(owner: str, repo: str) -> Optional[str]:
    """
    Fetch the README content of a repository.
    
    Args:
        owner: Repository owner
        repo: Repository name
    
    Returns:
        README content as string, or None if not found
    """
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/readme"
    
    headers = {
        "Accept": "application/vnd.github.v3.raw"
    }
    
    github_token = os.getenv("GITHUB_TOKEN")
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException:
        return None


def extract_keywords_from_text(text: str, max_keywords: int = 10) -> List[str]:
    """
    Extract relevant keywords from text for GitHub search.
    Simple implementation - can be enhanced with NLP.
    
    Args:
        text: Input text (from PDFs)
        max_keywords: Maximum number of keywords to extract
    
    Returns:
        List of keywords
    """
    # Common technical terms and frameworks
    tech_keywords = [
        "tensorflow", "pytorch", "react", "vue", "angular", "django", "flask",
        "fastapi", "express", "spring", "kubernetes", "docker", "aws", "azure",
        "machine-learning", "deep-learning", "nlp", "computer-vision", "data-science",
        "neural-networks", "transformers", "bert", "gpt", "llm", "ai", "ml",
        "python", "javascript", "typescript", "java", "go", "rust", "c++",
        "api", "rest", "graphql", "database", "sql", "nosql", "mongodb", "postgres"
    ]
    
    text_lower = text.lower()
    found_keywords = []
    
    for keyword in tech_keywords:
        if keyword in text_lower:
            found_keywords.append(keyword)
            if len(found_keywords) >= max_keywords:
                break
    
    return found_keywords


if __name__ == "__main__":
    # Test the search
    results = search_github_repositories(
        query="machine learning python",
        min_stars=1000,
        language="Python",
        max_results=5
    )
    
    print("\n" + "="*80)
    print("TEST RESULTS")
    print("="*80)
    for repo in results:
        print(f"\n{repo['name']}")
        print(f"  ⭐ {repo['stars']:,} stars | 🍴 {repo['forks']:,} forks")
        print(f"  📝 {repo['description'][:80]}...")
        print(f"  🔗 {repo['url']}")
