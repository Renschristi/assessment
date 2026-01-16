# Quick Reference Guide

## Installation (30 seconds)

```bash
cd rag_pdf_agent
pip install -r requirements.txt
$env:GEMINI_API_KEY='your-key'  # Windows
python main.py document.pdf
```

## Common Commands

```bash
# Basic usage
python main.py document.pdf

# With options
python main.py doc.pdf --top-k 10 --model gemini-1.5-pro

# Test mode
python test_example.py document.pdf
```

## Interactive Commands

| Command | Action |
|---------|--------|
| `quit` or `exit` | Exit the chat |
| `clear` | Clear conversation history |
| Any question | Ask about the document |

## File Descriptions

| File | Purpose |
|------|---------|
| `main.py` | CLI entry point |
| `ingest.py` | PDF extraction & chunking |
| `retriever.py` | Vector search with FAISS |
| `chat.py` | Conversation management |
| `prompt.py` | Strict grounding prompts |
| `test_example.py` | Programmatic testing |

## Key Parameters

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `chunk-size` | 500 | 200-1000 | Chars per chunk |
| `chunk-overlap` | 100 | 50-200 | Overlap between chunks |
| `top-k` | 5 | 3-15 | Chunks to retrieve |
| `temperature` | 0.2 | 0.0-0.2 | LLM randomness (lower = more factual) |

## Expected Output Format

```
Answer:
<Direct answer with [p5:c12] citations>

Citations:
[p5:c12], [p7:c18]

Evidence:
[p5:c12] "exact quote from chunk 12 on page 5"
[p7:c18] "exact quote from chunk 18 on page 7"
```

## Refusal Cases

The system says "Not found in the document." when:
- Answer not in retrieved chunks
- Numbers are unclear or missing
- Question requires external knowledge
- Question is ambiguous

## Debug Output

Every query shows:
```
🔍 RETRIEVAL DEBUG
[1] Score: 0.8234 | Page: 13 | ID: c42
    Text: Q3 2024 Financial Results: Total revenue reached...
```

## Tips for Best Results

1. **Be specific**: "Q3 2024 revenue" vs "revenue"
2. **Use domain terms**: Match vocabulary in the document
3. **Check citations**: Verify page numbers make sense
4. **Review debug**: See what was actually retrieved
5. **Adjust top-k**: Increase for complex questions

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No API key | `$env:GEMINI_API_KEY='key'` |
| PDF not found | Use full path or `cd` to directory |
| Import errors | `pip install -r requirements.txt` |
| Poor answers | Increase `--top-k` to 10 |
| Too slow | Use `--model gemini-1.5-flash` |

## Architecture

```
User Question
    ↓
Query Rewrite (if follow-up)
    ↓
Embed Query → Search FAISS → Top-K Chunks
    ↓
Build Prompt with Context
    ↓
Gemini (temp ≤ 0.2)
    ↓
Parse Response → Validate Format
    ↓
Display: Answer + Citations + Evidence
```

## API Costs (Approximate)

- **Embeddings**: Free (local model)
- **Gemini Flash**: ~$0.00001 per query
- **Gemini Pro**: ~$0.0001 per query

For 1000 queries:
- Flash: ~$0.01
- Pro: ~$0.10

## Performance

- **Indexing**: ~10 pages/second
- **Retrieval**: ~50ms per query
- **Generation**: 1-3 seconds (depends on model)

## License

MIT - Use freely in commercial projects
