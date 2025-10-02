"""
AI-powered query generation for GitHub repository search.
Uses PydanticAI to analyze project documentation and generate descriptive queries.
"""

from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel
from typing import List, Dict, Any
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

# Initialize Gemini model for query generation
model = GoogleModel('gemini-2.5-flash')

# Agent for analyzing project documentation
query_agent = Agent(
    model,
    system_prompt="""You are an expert at analyzing project documentation and generating GitHub search queries.

Your task is to:
1. Understand what the user is trying to BUILD (not just technologies used)
2. Identify the project's purpose, domain, and key features
3. Generate descriptive GitHub search queries that find SOLUTIONS, not just tools

Focus on:
- Application type (e.g., "chatbot application", "web scraper", "e-commerce platform")
- Problem domain (e.g., "customer support", "data extraction", "payment processing")
- Key features (e.g., "real-time messaging", "API integration", "authentication")

Generate queries that would find repositories that DO what the user wants, not just libraries.

Example:
Input: "We need to build a chatbot that answers customer questions using NLP and machine learning"
Output: 
- "customer support chatbot with natural language processing"
- "AI-powered question answering system"
- "conversational agent for automated support"

NOT:
- "python nlp" (too generic, finds libraries)
- "tensorflow chatbot" (finds ML tools, not chatbot solutions)
"""
)


def generate_search_queries(document_content: str) -> Dict[str, Any]:
    """
    Analyze project documentation and generate descriptive search queries.
    
    Args:
        document_content: The full or summarized project documentation
    
    Returns:
        Dictionary with generated queries and analysis
    """
    
    prompt = f"""
Analyze this project documentation and generate GitHub search queries.

Documentation:
{document_content[:3000]}  # First 3000 chars

Please provide:
1. A brief summary of what the user is trying to build (1-2 sentences)
2. The project domain/category (e.g., "web application", "data processing tool", "mobile app")
3. 5 descriptive GitHub search queries that would find repositories that solve similar problems

Format your response as:
SUMMARY: [brief summary]
DOMAIN: [project category]
QUERIES:
1. [query 1]
2. [query 2]
3. [query 3]
4. [query 4]
5. [query 5]

Make queries specific and solution-oriented, not just technology keywords.
"""
    
    try:
        print("🤖 Analyzing project with AI...")
        result = query_agent.run_sync(prompt)
        response_text = result.data
        
        # Parse the response
        lines = response_text.strip().split('\n')
        summary = ""
        domain = ""
        queries = []
        
        current_section = None
        for line in lines:
            line = line.strip()
            if line.startswith("SUMMARY:"):
                summary = line.replace("SUMMARY:", "").strip()
                current_section = "summary"
            elif line.startswith("DOMAIN:"):
                domain = line.replace("DOMAIN:", "").strip()
                current_section = "domain"
            elif line.startswith("QUERIES:"):
                current_section = "queries"
            elif current_section == "queries" and line:
                # Remove numbering like "1. " or "- "
                query = line.lstrip("0123456789.-) ").strip()
                if query:
                    queries.append(query)
        
        print(f"✓ Generated {len(queries)} search queries")
        print(f"  Summary: {summary}")
        print(f"  Domain: {domain}")
        for i, q in enumerate(queries, 1):
            print(f"  {i}. {q}")
        
        return {
            "success": True,
            "summary": summary,
            "domain": domain,
            "queries": queries,
            "raw_response": response_text
        }
        
    except Exception as e:
        print(f"❌ Error generating queries: {e}")
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e),
            "queries": []
        }


def generate_simple_queries(document_content: str) -> List[str]:
    """
    Simplified version that just returns the queries.
    
    Args:
        document_content: Project documentation
    
    Returns:
        List of search query strings
    """
    result = generate_search_queries(document_content)
    return result.get("queries", [])


def fallback_query_generation(technologies: List[str]) -> List[str]:
    """
    Fallback query generation if AI fails.
    Converts technology keywords into more descriptive queries.
    
    Args:
        technologies: List of extracted technology keywords
    
    Returns:
        List of descriptive queries
    """
    if not technologies:
        return []
    
    queries = []
    
    # Generate descriptive queries from technologies
    for tech in technologies[:3]:  # Top 3 technologies
        # Try to make it more descriptive
        queries.append(f"open source {tech} application")
        queries.append(f"{tech} project framework")
    
    # Combine technologies
    if len(technologies) >= 2:
        combo = " ".join(technologies[:2])
        queries.append(f"{combo} system")
    
    return list(set(queries))[:5]  # Dedupe and limit


if __name__ == "__main__":
    # Test
    test_doc = """
    This project aims to build a real-time collaborative document editor 
    similar to Google Docs. Users should be able to edit documents simultaneously 
    with live updates. The system needs WebSocket support for real-time sync, 
    user authentication, and conflict resolution. We plan to use React for the 
    frontend and Node.js for the backend.
    """
    
    result = generate_search_queries(test_doc)
    print("\n" + "="*80)
    print("TEST RESULT")
    print("="*80)
    print(f"Summary: {result['summary']}")
    print(f"Domain: {result['domain']}")
    print(f"Queries: {result['queries']}")
