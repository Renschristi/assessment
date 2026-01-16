"""
Example test script showing how to use the RAG system programmatically.
"""
import os
from ingest import ingest_pdf
from retriever import create_retriever
from chat import create_chat_agent


def test_rag_system(pdf_path: str, api_key: str):
    """
    Test the RAG system with a PDF document.
    
    Args:
        pdf_path: Path to PDF file
        api_key: Gemini API key
    """
    print("=" * 80)
    print("RAG SYSTEM TEST")
    print("=" * 80)
    
    # Step 1: Ingest PDF
    print("\n1. Ingesting PDF...")
    chunks = ingest_pdf(pdf_path, chunk_size=500, chunk_overlap=100)
    print(f"   ✓ Created {len(chunks)} chunks")
    
    # Step 2: Build retriever
    print("\n2. Building vector index...")
    retriever = create_retriever(chunks, model_name="all-mpnet-base-v2")
    print(f"   ✓ Index built")
    
    # Step 3: Create chat agent
    print("\n3. Initializing chat agent...")
    agent = create_chat_agent(
        retriever=retriever,
        api_key=api_key,
        model_name="gemini-1.5-flash",
        top_k=5
    )
    print(f"   ✓ Agent ready")
    
    # Step 4: Test queries
    print("\n4. Testing queries...")
    print("=" * 80)
    
    test_questions = [
        "What is the main topic of this document?",
        "What are the key findings?",
        "What is the weather like today?"  # Should refuse
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\nTest {i}: {question}")
        print("-" * 80)
        answer = agent.answer_question(question, debug=True)
        print(f"\nAnswer:\n{answer}")
        print("=" * 80)
    
    print("\n✓ Test complete!")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python test_example.py <pdf_path>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    api_key = os.environ.get("GEMINI_API_KEY")
    
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not set!")
        sys.exit(1)
    
    test_rag_system(pdf_path, api_key)
