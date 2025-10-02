from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
from datetime import datetime
import json
from typing import Optional
import sys
import importlib.util
from dotenv import load_dotenv
from pydantic import BaseModel

# Import PydanticAI components for CopilotKit
from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel

# Load environment variables
load_dotenv()

# Import parse_pdf function
parse_module_path = Path(__file__).parent / "parse.py"
spec = importlib.util.spec_from_file_location("parse", parse_module_path)
parse_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parse_module)
parse_pdf = parse_module.parse_pdf

# Import store_parsed_content function
store_module_path = Path(__file__).parent / "rag" / "store_content.py"
spec = importlib.util.spec_from_file_location("store_content", store_module_path)
store_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(store_module)
store_parsed_content = store_module.store_parsed_content

# Import GitHub search functions
github_module_path = Path(__file__).parent / "github_search.py"
spec = importlib.util.spec_from_file_location("github_search", github_module_path)
github_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(github_module)
search_github_repositories = github_module.search_github_repositories
search_multiple_queries = github_module.search_multiple_queries

# Import Weaviate query functions
query_module_path = Path(__file__).parent / "rag" / "query_documents.py"
spec = importlib.util.spec_from_file_location("query_documents", query_module_path)
query_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(query_module)
get_search_context = query_module.get_search_context
semantic_search_documents = query_module.semantic_search_documents

# Import AI query generator
ai_query_module_path = Path(__file__).parent / "ai_query_generator.py"
spec = importlib.util.spec_from_file_location("ai_query_generator", ai_query_module_path)
ai_query_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ai_query_module)
generate_search_queries = ai_query_module.generate_search_queries
fallback_query_generation = ai_query_module.fallback_query_generation

# Import PydanticAI RAG tools
from pydantic_rag_tools import RAG_TOOLS

# Initialize PydanticAI agent with RAG capabilities
model = GoogleModel('gemini-2.5-flash')
agent = Agent(
    model,
    instructions='''You are an intelligent research assistant with access to uploaded PDF documents through semantic search.

Your capabilities:
1. Answer questions about uploaded PDFs using semantic RAG
2. Find relevant open source repositories based on project documentation
3. Provide insights and recommendations

When users ask about their PDFs:
- Use the search_pdf_content tool to find relevant information
- Use list_uploaded_documents to see what's available
- Use search_specific_document when they ask about a particular file
- Use answer_complex_question for multi-faceted queries

Be helpful, accurate, and cite your sources (filename and chunk number).''',
    tools=RAG_TOOLS
)
ag_ui_app = agent.to_ag_ui()

# Create main FastAPI app
app = FastAPI(title="OSS Finder API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the AG-UI app for CopilotKit
app.mount("/api/copilotkit", ag_ui_app)

FILES_DIR = Path(__file__).parent / "files"
FILES_DIR.mkdir(exist_ok=True)

@app.get("/")
async def root():
    return {"message": "OSS Finder API", "status": "running"}

@app.post("/api/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file to the server.
    Saves to backend/files/ folder.
    """
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Validate file size (50MB max)
    file_size = 0
    chunk_size = 1024 * 1024  # 1MB chunks
    max_size = 50 * 1024 * 1024  # 50MB
    
    try:
        # Generate unique filename with timestamp
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{timestamp}_{file.filename}"
        file_path = FILES_DIR / safe_filename
        
        # Save file
        with open(file_path, "wb") as buffer:
            while chunk := await file.read(chunk_size):
                file_size += len(chunk)
                if file_size > max_size:
                    # Clean up partial file
                    file_path.unlink()
                    raise HTTPException(status_code=400, detail="File too large (max 50MB)")
                buffer.write(chunk)
        
        return {
            "success": True,
            "filename": safe_filename,
            "original_filename": file.filename,
            "size": file_size,
            "path": str(file_path),
            "uploaded_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading file: {str(e)}")

class ProcessRequest(BaseModel):
    filename: str

@app.post("/api/process-pdf")
async def process_pdf(request: ProcessRequest):
    """
    Process an uploaded PDF:
    1. Parse with LandingAI
    2. Store in Weaviate RAG
    """
    filename = request.filename
    file_path = FILES_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {filename}")
    
    try:
        # Step 1: Parse the PDF
        print(f"\n{'='*80}")
        print(f"Processing: {filename}")
        print(f"File path: {file_path}")
        print(f"File exists: {file_path.exists()}")
        print(f"{'='*80}\n")
        
        parsed_data = parse_pdf(filename)
        print(f"✓ Parsing completed")
        
        # Step 2: Store in Weaviate (clear existing data for fresh upload)
        print(f"Storing in Weaviate (clearing old data)...")
        storage_result = store_parsed_content(parsed_data, clear_existing=True)
        print(f"✓ Storage completed with fresh collection")
        
        return {
            "success": True,
            "filename": filename,
            "parsed": {
                "chunks": len(parsed_data.get("chunks", [])),
                "markdown_length": len(parsed_data.get("markdown", "")),
                "markdown_file": parsed_data.get("markdown_file"),
                "json_file": parsed_data.get("json_file")
            },
            "storage": storage_result,
            "processed_at": datetime.utcnow().isoformat()
        }
        
    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"❌ Error processing file: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.get("/api/files")
async def list_files():
    """List all uploaded PDF files."""
    try:
        pdf_files = []
        for pdf_path in FILES_DIR.glob("*.pdf"):
            stat = pdf_path.stat()
            pdf_files.append({
                "filename": pdf_path.name,
                "size": stat.st_size,
                "uploaded_at": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
        
        # Sort by upload time, newest first
        pdf_files.sort(key=lambda x: x["uploaded_at"], reverse=True)
        
        return {
            "success": True,
            "files": pdf_files,
            "count": len(pdf_files)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")

@app.delete("/api/files/{filename}")
async def delete_file(filename: str):
    """Delete an uploaded file and its processed files."""
    try:
        # Delete PDF
        pdf_path = FILES_DIR / filename
        if pdf_path.exists():
            pdf_path.unlink()
        
        # Delete associated files
        base_name = filename.replace('.pdf', '')
        for ext in ['.md', '.json']:
            associated_file = FILES_DIR / f"parsed_{base_name}{ext}"
            if associated_file.exists():
                associated_file.unlink()
        
        return {
            "success": True,
            "deleted": filename
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "files_directory": str(FILES_DIR),
        "files_directory_exists": FILES_DIR.exists()
    }

@app.get("/api/repositories")
async def get_repositories():
    """
    Get matching repositories based on all processed PDFs.
    This uses Weaviate RAG to find relevant content and searches for repos.
    """
    try:
        print("\n" + "="*80)
        print("REPOSITORY SEARCH START")
        print("="*80)
        
        # Step 1: Query Weaviate with SEMANTIC SEARCH enabled
        context = get_search_context(use_semantic=True)
        
        if not context["has_documents"]:
            print("⚠️  No documents found in Weaviate")
            # Return empty list
            return {
                "success": True,
                "repositories": [],
                "count": 0,
                "query_timestamp": datetime.utcnow().isoformat(),
                "message": "No documents uploaded yet. Please upload PDFs first."
            }
        
        print(f"✓ Found {context['document_count']} documents")
        print(f"✓ Extracted {len(context['technologies'])} technologies: {context['technologies'][:5]}...")
        
        # Step 2: Use AI to generate descriptive search queries
        print("\n🤖 Generating AI-powered search queries...")
        
        # Get document content for AI analysis
        document_content = context.get('full_text', '')
        
        # Generate AI queries
        ai_result = generate_search_queries(document_content)
        
        search_queries = []
        if ai_result['success'] and ai_result['queries']:
            search_queries = ai_result['queries']
            print(f"✓ AI generated {len(search_queries)} descriptive queries")
            project_summary = ai_result.get('summary', '')
            project_domain = ai_result.get('domain', '')
        else:
            # Fallback: Use technology-based queries
            print("⚠️  AI query generation failed, using fallback")
            search_queries = fallback_query_generation(context['technologies'])
            project_summary = "Technology-based search"
            project_domain = "General"
        
        # Step 3: Search GitHub with AI-generated descriptive queries
        repositories = []
        
        if search_queries:
            print(f"\n🔍 Searching GitHub with queries:")
            for i, q in enumerate(search_queries, 1):
                print(f"  {i}. {q}")
            
            repos = search_multiple_queries(
                queries=search_queries,
                min_stars=10,
                max_per_query=3  # 3 per query to get variety
            )
            
            # Format repositories with match reasons based on description/content
            for repo in repos[:15]:  # Get more results to rank
                match_reasons = []
                
                # Check description and topic matches (primary criteria)
                desc_lower = repo['description'].lower()
                topics_str = " ".join(repo['topics']).lower()
                
                matching_techs = [
                    tech for tech in context['technologies']
                    if tech.lower() in desc_lower or tech.lower() in topics_str
                ]
                
                # Calculate relevance score based on description/topic matches
                description_matches = sum(1 for tech in context['technologies'] 
                                        if tech.lower() in desc_lower)
                topic_matches = sum(1 for tech in context['technologies'] 
                                  if tech.lower() in topics_str)
                
                # Score: 0.5 base + 0.15 per description match + 0.1 per topic match
                relevance_score = min(1.0, 0.5 + (description_matches * 0.15) + (topic_matches * 0.1))
                
                # Build match reasons based on actual content matches
                if matching_techs:
                    match_reasons.append(f"Description mentions: {', '.join(matching_techs[:3])}")
                
                if len(repo['topics']) > 0 and topic_matches > 0:
                    relevant_topics = [t for t in repo['topics'] if any(tech.lower() in t.lower() for tech in context['technologies'])]
                    if relevant_topics:
                        match_reasons.append(f"Relevant topics: {', '.join(relevant_topics[:3])}")
                
                if repo['language'] and any(tech.lower() == repo['language'].lower() for tech in context['technologies']):
                    match_reasons.append(f"Uses {repo['language']} as mentioned in your documentation")
                
                repositories.append({
                    "name": repo['name'],
                    "url": repo['url'],
                    "description": repo['description'],
                    "stars": repo['stars'],
                    "forks": repo['forks'],
                    "language": repo['language'],
                    "topics": repo['topics'],
                    "relevance_score": round(relevance_score, 2),
                    "match_reasons": match_reasons if match_reasons else ["Related to your project domain"]
                })
            
            # Sort by relevance score (highest first) instead of stars
            repositories.sort(key=lambda x: x['relevance_score'], reverse=True)
            repositories = repositories[:10]  # Top 10 by relevance
        
        else:
            # No queries generated
            print("⚠️  No search queries generated")
            repositories = []
            project_summary = "No content to analyze"
            project_domain = "Unknown"
        
        print(f"✓ Found {len(repositories)} matching repositories")
        print("="*80 + "\n")
        
        return {
            "success": True,
            "repositories": repositories,
            "count": len(repositories),
            "project_summary": project_summary if 'project_summary' in locals() else "",
            "project_domain": project_domain if 'project_domain' in locals() else "",
            "search_queries": search_queries if 'search_queries' in locals() else [],
            "technologies_found": context.get('technologies', []),
            "query_timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        print(f"❌ Error fetching repositories: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error fetching repositories: {str(e)}")

@app.post("/api/clear-collection")
async def clear_weaviate_collection():
    """Clear all data from Weaviate collection to start fresh."""
    try:
        from rag.store_content import clear_collection
        result = clear_collection()
        
        if result["success"]:
            return {
                "success": True,
                "message": "Collection cleared successfully. Ready for new uploads."
            }
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Unknown error"))
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing collection: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    print("Starting OSS Finder API on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)