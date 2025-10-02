# Backend API

FastAPI backend for OSS Finder that handles PDF uploads, parsing, and RAG storage.

## Setup

1. Install dependencies:
```bash
pip install fastapi uvicorn python-multipart landingai-ade weaviate-client python-dotenv
```

2. Make sure `.env` file has required variables:
```
GOOGLE_API_KEY=your_google_api_key
WEAVIATE_URL=your_weaviate_url
WEAVIATE_API_KEY=your_weaviate_key
VISION_AGENT_API_KEY=your_landing_ai_key
```

3. Create the Weaviate collection:
```bash
cd rag
python3 create_collection.py
cd ..
```

## Running the API

Start the server:
```bash
python3 api.py
```

Server will run on `http://localhost:8000`

## API Endpoints

### Health Check
```
GET /api/health
```
Returns server status and configuration.

### Upload PDF
```
POST /api/upload-pdf
```
Upload a PDF file (max 50MB).

**Body:** Form-data with `file` field containing PDF

**Response:**
```json
{
  "success": true,
  "filename": "20241001_123456_paper.pdf",
  "original_filename": "paper.pdf",
  "size": 1234567,
  "uploaded_at": "2024-10-01T12:34:56"
}
```

### Process PDF
```
POST /api/process-pdf/{filename}
```
Parse PDF with LandingAI and store in Weaviate RAG.

**Response:**
```json
{
  "success": true,
  "filename": "20241001_123456_paper.pdf",
  "parsed": {
    "chunks": 45,
    "markdown_length": 12345,
    "markdown_file": "parsed_20241001_123456_paper.md",
    "json_file": "parsed_20241001_123456_paper.json"
  },
  "storage": {
    "success": true,
    "objects_stored": 45
  }
}
```

### List Files
```
GET /api/files
```
List all uploaded PDFs.

### Delete File
```
DELETE /api/files/{filename}
```
Delete a PDF and its associated files.

## Testing

Run the test suite:
```bash
python3 test_api.py
```

## Workflow

1. **Upload**: Frontend uploads PDF → saved to `files/` folder
2. **Parse**: LandingAI extracts text → saves `.md` and `.json` files
3. **Store**: Chunks stored in Weaviate with vector embeddings
4. **Query**: (TODO) Use RAG context for GitHub repo search

## File Structure

```
backend/
├── api.py                  # FastAPI server
├── parse.py                # LandingAI PDF parser
├── criteria.py             # Search criteria definitions
├── test_api.py            # API test suite
├── files/                 # Uploaded PDFs and parsed files
└── rag/
    ├── create_collection.py  # Create Weaviate collection
    └── store_content.py      # Store parsed content in RAG
```

## Next Steps

- [ ] Integrate GitHub MCP for repository search
- [ ] Query RAG context when searching repos
- [ ] Apply criteria.py filters to search results
- [ ] Return ranked repositories to frontend
