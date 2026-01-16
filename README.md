# RAG PDF Conversational Agent

A production-grade Retrieval-Augmented Generation (RAG) system for conversational Q&A **strictly grounded** in PDF documents using Google Gemini API.

## Core Capabilities

✅ **ZERO HALLUCINATION** - Answers only from retrieved document context  
✅ **Mandatory Citations** - Every answer includes [p5:c12] format citations  
✅ **Evidence Quotes** - Direct quotes from source chunks  
✅ **Numeric Safety** - Never calculates or estimates; quotes exact values  
✅ **Refusal Behavior** - Says "Not found in the document" when uncertain  
✅ **Multi-Turn Conversations** - Context-aware follow-up questions  
✅ **Debug Mode** - Shows all retrieved chunks, scores, and sources  

## Quick Start

### 1. Install Dependencies

```bash
cd rag_pdf_agent
pip install -r requirements.txt
```

### 2. Set Gemini API Key

Get your key from https://makersuite.google.com/app/apikey

```powershell
# Windows PowerShell
$env:GEMINI_API_KEY='your-api-key'

# Linux/Mac
export GEMINI_API_KEY='your-api-key'
```

### 3. Run

```bash
python main.py document.pdf
```

## Answer Format

Every answer uses this EXACT format:

```
Answer:
Q3 2024 revenue was $125.3 million [p13:c42], up 23% YoY.

Citations:
[p13:c42], [p14:c45]

Evidence:
[p13:c42] "Total revenue reached $125.3 million, representing a 23% increase"
[p14:c45] "Revenue breakdown by segment: Enterprise: $78.2M, Consumer: $47.1M"
```

## Command-Line Options

```bash
python main.py document.pdf [OPTIONS]

--chunk-size INT      Chunk size in characters (default: 500)
--chunk-overlap INT   Overlap between chunks (default: 100)
--top-k INT          Chunks to retrieve (default: 5)
--model TEXT         gemini-1.5-flash or gemini-1.5-pro
--embedding-model    Embeddings model (default: all-mpnet-base-v2)
```

## Project Structure

```
rag_pdf_agent/
├── main.py          # Entry point
├── ingest.py        # PDF extraction & chunking
├── retriever.py     # FAISS vector search
├── chat.py          # Conversation management
├── prompt.py        # Strict grounding prompts
├── requirements.txt
└── data/           # Vector index storage
```

## Validation Tests

The system correctly handles:

1. **Grounded Questions**: "What was Q3 revenue?" → Cites [p13:c42]
2. **Numeric Questions**: Quotes exact numbers, never estimates
3. **Cross-Page Synthesis**: Combines info from multiple pages with citations
4. **Negative Control**: "What is the weather?" → "Not found in the document."
5. **Follow-ups**: "What about Q4?" → Understands context, retrieves fresh data

## Technical Details

- **Embeddings**: sentence-transformers/all-mpnet-base-v2
- **Vector DB**: FAISS (cosine similarity)
- **LLM**: Google Gemini (temperature ≤ 0.2)
- **Chunking**: Overlapping chunks with sentence boundary detection
- **Citations**: Page number + chunk ID tracking

## License

MIT
