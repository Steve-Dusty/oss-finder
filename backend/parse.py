import os
from pathlib import Path
from landingai_ade import LandingAIADE
import json
from datetime import datetime

def parse_pdf(pdf_filename: str) -> dict:
    """
    Parse a PDF from the files folder using LandingAI.
    
    Args:
        pdf_filename: Name of the PDF file in the files/ folder
        
    Returns:
        dict: Parsed content with markdown, chunks, and metadata
    """
    files_dir = Path(__file__).parent / "files"
    pdf_path = files_dir / pdf_filename
    
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    
    print(f"Parsing PDF: {pdf_filename}")
    
    # Parse the document using LandingAI
    response = LandingAIADE().parse(document_url=str(pdf_path))
    
    # Extract the content
    chunks = response.chunks if hasattr(response, 'chunks') else []
    # Convert Chunk objects to strings
    chunk_strings = [str(chunk) for chunk in chunks]
    
    result = {
        "filename": pdf_filename,
        "markdown": response.markdown if hasattr(response, 'markdown') else None,
        "chunks": chunk_strings,
        "parsed_at": datetime.utcnow().isoformat(),
        "raw_response": str(response)
    }
    
    # Print results
    print("\n" + "="*80)
    print("EXTRACTION RESULTS")
    print("="*80)
    
    if result["markdown"]:
        print("\nExtracted Markdown (first 500 chars):")
        print(result["markdown"][:500])
        print("..." if len(result["markdown"]) > 500 else "")
    
    if result["chunks"]:
        print(f"\nExtracted {len(result['chunks'])} chunks")
        print("First chunk:", result["chunks"][0][:100] if result["chunks"] else "None")
    
    print("="*80 + "\n")
    
    return result

def list_uploaded_pdfs() -> list[str]:
    """List all PDF files in the files folder."""
    files_dir = Path(__file__).parent / "files"
    return [f.name for f in files_dir.glob("*.pdf")]

if __name__ == "__main__":
    # Check for uploaded PDFs
    pdfs = list_uploaded_pdfs()
    
    if not pdfs:
        print("No PDF files found in the files/ folder.")
        print("Please upload a PDF to backend/files/")
        exit(1)
    
    print(f"Found {len(pdfs)} PDF(s):")
    for i, pdf in enumerate(pdfs, 1):
        print(f"  {i}. {pdf}")
    
    # Parse the first PDF (or you can add selection logic)
    print(f"\nParsing: {pdfs[0]}")
    result = parse_pdf(pdfs[0])
    
    print("\n✓ Parsing complete!")
    print(f"✓ Extracted {len(result.get('chunks', []))} chunks")
    print(f"✓ Markdown length: {len(result.get('markdown', ''))} characters")