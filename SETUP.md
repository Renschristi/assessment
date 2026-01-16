# Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Google Gemini API key

## Installation Steps

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `google-generativeai` - Gemini API client
- `sentence-transformers` - Embedding models
- `faiss-cpu` - Vector database
- `PyPDF2` - PDF text extraction
- `numpy` - Numerical operations
- `tqdm` - Progress bars

### 2. Get Gemini API Key

1. Visit https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Create a new API key
4. Copy the key

### 3. Set Environment Variable

**Windows PowerShell:**
```powershell
$env:GEMINI_API_KEY='your-api-key-here'
```

**Windows Command Prompt:**
```cmd
set GEMINI_API_KEY=your-api-key-here
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY='your-api-key-here'
```

**Permanent (Linux/Mac):**
Add to `~/.bashrc` or `~/.zshrc`:
```bash
echo 'export GEMINI_API_KEY="your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

## Usage

### Basic Usage

```bash
python main.py document.pdf
```

### Interactive Chat

Once running, type your questions:

```
You: What is the revenue for Q3?
```

Type `quit` or `exit` to stop.

Type `clear` to reset conversation history.

### Test Script

```bash
python test_example.py document.pdf
```

## Troubleshooting

### API Key Not Found

**Error:** `GEMINI_API_KEY environment variable not set`

**Solution:** Set the environment variable as shown above.

### PDF Not Found

**Error:** `PDF file not found: document.pdf`

**Solution:** Provide the full path to your PDF:
```bash
python main.py C:\path\to\document.pdf
```

### Import Errors

**Error:** `ModuleNotFoundError: No module named 'google.generativeai'`

**Solution:** Install dependencies:
```bash
pip install -r requirements.txt
```

### Out of Memory

**Error:** Memory error during indexing

**Solution:** Use smaller chunks or process fewer documents:
```bash
python main.py document.pdf --chunk-size 300
```

## Performance Tips

1. **Use Gemini Flash** for faster responses:
   ```bash
   python main.py doc.pdf --model gemini-1.5-flash
   ```

2. **Increase Top-K** for better accuracy:
   ```bash
   python main.py doc.pdf --top-k 10
   ```

3. **Adjust Chunk Size** based on document:
   - Technical docs: 300-500 chars
   - Financial reports: 500-800 chars
   - Legal contracts: 400-600 chars

## Best Practices

1. **Start with smaller PDFs** to test (< 50 pages)
2. **Use specific questions** rather than vague queries
3. **Review debug output** to understand retrieval quality
4. **Clear history** (`clear` command) when switching topics
5. **Verify citations** by checking page numbers

## Support

For issues or questions:
- Check the README.md
- Review error messages in debug output
- Verify API key is valid and has quota
