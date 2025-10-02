"""
Test the AI query generation system
"""

from ai_query_generator import generate_search_queries

# Test document
test_doc = """
Project Overview:
We are building a real-time collaborative document editor similar to Google Docs.
The system needs to support multiple users editing the same document simultaneously
with live cursor positions and change tracking.

Requirements:
- WebSocket-based real-time synchronization
- Conflict resolution using Operational Transformation or CRDT
- User authentication and permissions
- Rich text editing capabilities
- Version history and document snapshots

Technical Stack:
- Frontend: React with TypeScript
- Backend: Node.js with Express
- Database: MongoDB for document storage
- Real-time: Socket.io for WebSocket connections
"""

print("\n" + "="*80)
print("AI QUERY GENERATION TEST")
print("="*80)

result = generate_search_queries(test_doc)

if result['success']:
    print(f"\n✅ SUCCESS")
    print(f"\nProject Summary:")
    print(f"  {result['summary']}")
    print(f"\nProject Domain:")
    print(f"  {result['domain']}")
    print(f"\nGenerated Queries:")
    for i, query in enumerate(result['queries'], 1):
        print(f"  {i}. {query}")
else:
    print(f"\n❌ FAILED: {result.get('error')}")

print("\n" + "="*80)
