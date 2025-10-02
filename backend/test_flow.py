"""
Test the complete OSS Finder flow:
1. Check if documents exist in Weaviate
2. Test semantic search
3. Test repository search
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from rag.query_documents import get_search_context, semantic_search_documents
from github_search import search_github_repositories

print("\n" + "="*80)
print("OSS FINDER FLOW TEST")
print("="*80)

# Step 1: Check Weaviate documents
print("\n[1/3] Checking Weaviate for stored documents...")
context = get_search_context(use_semantic=True)

if context['has_documents']:
    print(f"✅ Found {context['document_count']} documents")
    print(f"✅ Extracted {len(context['technologies'])} technologies:")
    for tech in context['technologies'][:5]:
        print(f"    - {tech}")
else:
    print("❌ No documents found. Upload a PDF first!")
    print("   Run: curl -F 'file=@yourfile.pdf' http://localhost:8000/api/upload-pdf")
    sys.exit(1)

# Step 2: Test semantic search
if context['technologies']:
    print(f"\n[2/3] Testing semantic search with: '{context['technologies'][0]}'...")
    semantic_results = semantic_search_documents(
        query=f"open source {context['technologies'][0]} projects",
        limit=3
    )
    print(f"✅ Found {len(semantic_results)} semantically similar chunks")
    for result in semantic_results[:2]:
        print(f"    - Similarity: {result['similarity_score']:.2f}")
        print(f"      Text: {result['chunk_text'][:80]}...")

# Step 3: Test GitHub search
print(f"\n[3/3] Testing GitHub search...")
if context['technologies']:
    repos = search_github_repositories(
        query=context['technologies'][0],
        min_stars=100,
        max_results=3
    )
    print(f"✅ Found {len(repos)} repositories")
    for repo in repos:
        print(f"    - {repo['name']} ({repo['stars']:,} ⭐)")
else:
    print("❌ No technologies to search for")

print("\n" + "="*80)
print("TEST COMPLETE")
print("="*80)
print("\nNext steps:")
print("1. Start backend: cd backend && uvicorn api:app --reload")
print("2. Start frontend: cd frontend && npm run dev")
print("3. Visit: http://localhost:3000")
print("4. Upload PDF and click 'View Analysis'")
print("="*80 + "\n")
