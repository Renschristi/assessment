"""
Main entry point for RAG PDF Conversational Agent.
Usage: python main.py <path_to_pdf>
"""
import os
import sys
import argparse
from pathlib import Path
from ingest import ingest_pdf
from retriever import create_retriever
from chat import create_chat_agent


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="RAG PDF Conversational Agent with Gemini",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py document.pdf
  python main.py ./data/report.pdf
  python main.py document.pdf --top-k 10
  python main.py document.pdf --model gemini-1.5-pro

Environment Variables:
  GEMINI_API_KEY: Your Google Gemini API key (required)
        """
    )
    
    parser.add_argument(
        "pdf_path",
        type=str,
        help="Path to the PDF document to analyze"
    )
    
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
        help="Size of text chunks in characters (default: 500)"
    )
    
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=100,
        help="Overlap between chunks in characters (default: 100)"
    )
    
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of chunks to retrieve for each query (default: 5)"
    )
    
    parser.add_argument(
        "--model",
        type=str,
        default="gemini-2.0-flash-exp",
        choices=["gemini-pro", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash-exp"],
        help="Gemini model to use (default: gemini-2.0-flash-exp)"
    )
    
    parser.add_argument(
        "--embedding-model",
        type=str,
        default="all-MiniLM-L6-v2",
        help="Sentence transformer model for embeddings (default: all-MiniLM-L6-v2)"
    )
    
    return parser.parse_args()


def get_api_key():
    """Get Gemini API key from environment."""
    api_key = os.environ.get("GEMINI_API_KEY")
    
    if not api_key:
        print("\n❌ ERROR: GEMINI_API_KEY environment variable not set!")
        print("\nPlease set your API key:")
        print("  Windows (PowerShell): $env:GEMINI_API_KEY='your-api-key'")
        print("  Windows (CMD):        set GEMINI_API_KEY=your-api-key")
        print("  Linux/Mac:            export GEMINI_API_KEY='your-api-key'")
        print("\nGet your API key from: https://makersuite.google.com/app/apikey\n")
        sys.exit(1)
    
    return api_key


def main():
    """Main execution function."""
    # Parse arguments
    args = parse_arguments()
    
    # Validate PDF path
    pdf_path = Path(args.pdf_path)
    if not pdf_path.exists():
        print(f"\n❌ ERROR: PDF file not found: {pdf_path}\n")
        sys.exit(1)
    
    # Get API key
    api_key = get_api_key()
    
    # Display configuration
    print("\n" + "="*80)
    print("🚀 RAG PDF CONVERSATIONAL AGENT")
    print("="*80)
    print(f"PDF Document:     {pdf_path}")
    print(f"Chunk Size:       {args.chunk_size} characters")
    print(f"Chunk Overlap:    {args.chunk_overlap} characters")
    print(f"Top-K Retrieval:  {args.top_k}")
    print(f"Gemini Model:     {args.model}")
    print(f"Embedding Model:  {args.embedding_model}")
    print("="*80 + "\n")
    
    try:
        # Step 1: Ingest PDF
        print("STEP 1: PDF INGESTION")
        print("-" * 80)
        chunks = ingest_pdf(
            pdf_path=str(pdf_path),
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap
        )
        
        if not chunks:
            print("\n❌ ERROR: No text extracted from PDF. The document may be empty or image-based.\n")
            sys.exit(1)
        
        print()
        
        # Step 2: Build vector index
        print("STEP 2: VECTOR INDEX CREATION")
        print("-" * 80)
        retriever = create_retriever(
            chunks=chunks,
            model_name=args.embedding_model
        )
        print()
        
        # Step 3: Initialize chat agent
        print("STEP 3: CHAT AGENT INITIALIZATION")
        print("-" * 80)
        chat_agent = create_chat_agent(
            retriever=retriever,
            api_key=api_key,
            model_name=args.model,
            top_k=args.top_k
        )
        print()
        
        # Step 4: Start chat loop
        chat_agent.chat_loop()
        
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
