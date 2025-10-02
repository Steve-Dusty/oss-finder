from pathlib import Path
from dotenv import dotenv_values
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Configure
import weaviate.classes.config as wvc
from datetime import datetime

# Load backend/.env
env = dotenv_values(Path(__file__).resolve().parents[1] / ".env")

def clear_collection():
    """Delete and recreate the ResearchPaper collection to start fresh."""
    try:
        client = weaviate.connect_to_weaviate_cloud(
            cluster_url=env["WEAVIATE_URL"],
            auth_credentials=Auth.api_key(env["WEAVIATE_API_KEY"]),
        )
        
        # Delete collection if it exists
        if client.collections.exists("ResearchPaper"):
            client.collections.delete("ResearchPaper")
            print("🗑️  Deleted existing ResearchPaper collection")
        
        # Recreate collection
        client.collections.create(
            name="ResearchPaper",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                wvc.Property(name="filename", data_type=wvc.DataType.TEXT),
                wvc.Property(name="chunk_text", data_type=wvc.DataType.TEXT),
                wvc.Property(name="chunk_index", data_type=wvc.DataType.INT),
                wvc.Property(name="markdown_content", data_type=wvc.DataType.TEXT),
                wvc.Property(name="parsed_at", data_type=wvc.DataType.DATE),
            ]
        )
        print("✅ Created fresh ResearchPaper collection")
        
        client.close()
        return {"success": True, "message": "Collection reset successfully"}
        
    except Exception as e:
        print(f"❌ Error clearing collection: {e}")
        return {"success": False, "error": str(e)}

def store_parsed_content(parsed_data: dict, clear_existing: bool = False):
    """Store parsed PDF content into Weaviate."""
    
    # Clear collection if requested (for fresh uploads)
    if clear_existing:
        clear_collection()
    
    client = weaviate.connect_to_weaviate_cloud(
        cluster_url=env["WEAVIATE_URL"],
        auth_credentials=Auth.api_key(env["WEAVIATE_API_KEY"]),
    )
    
    # Get or create collection
    if not client.collections.exists("ResearchPaper"):
        client.collections.create(
            name="ResearchPaper",
            vectorizer_config=Configure.Vectorizer.text2vec_weaviate(),
            properties=[
                wvc.Property(name="filename", data_type=wvc.DataType.TEXT),
                wvc.Property(name="chunk_text", data_type=wvc.DataType.TEXT),
                wvc.Property(name="chunk_index", data_type=wvc.DataType.INT),
                wvc.Property(name="markdown_content", data_type=wvc.DataType.TEXT),
                wvc.Property(name="parsed_at", data_type=wvc.DataType.DATE),
            ]
        )
    
    collection = client.collections.get("ResearchPaper")
    
    # Prepare objects
    filename = parsed_data["filename"]
    chunks = parsed_data.get("chunks", [])
    markdown = parsed_data.get("markdown", "")
    
    objects_to_insert = []
    if chunks:
        for i, chunk in enumerate(chunks):
            objects_to_insert.append({
                "filename": filename,
                "chunk_text": str(chunk),
                "chunk_index": i,
                "markdown_content": markdown if i == 0 else "",
                "parsed_at": datetime.utcnow().isoformat() + "Z",
            })
    else:
        objects_to_insert.append({
            "filename": filename,
            "chunk_text": markdown,
            "chunk_index": 0,
            "markdown_content": markdown,
            "parsed_at": datetime.utcnow().isoformat() + "Z",
        })
    
    # Batch insert
    with collection.batch.fixed_size(batch_size=100) as batch:
        for obj in objects_to_insert:
            batch.add_object(properties=obj)
    
    client.close()
    
    return {
        "success": True,
        "objects_stored": len(objects_to_insert),
        "filename": filename
    }
