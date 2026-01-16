"""
PDF ingestion and chunking module.
Extracts text from PDF, creates overlapping chunks with metadata.
"""
import os
import re
from typing import List, Dict, Any
from PyPDF2 import PdfReader
from tqdm import tqdm


class Chunk:
    """Represents a text chunk with metadata."""
    
    def __init__(self, text: str, page_number: int, chunk_id: str):
        self.text = text
        self.page_number = page_number
        self.chunk_id = chunk_id
        self.metadata = {
            "page_number": page_number,
            "chunk_id": chunk_id
        }
    
    def __repr__(self):
        return f"Chunk(page={self.page_number}, id={self.chunk_id}, text_len={len(self.text)})"


class PDFIngestor:
    """Handles PDF text extraction and chunking."""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100):
        """
        Initialize PDF ingestor.
        
        Args:
            chunk_size: Target size of each chunk in characters
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Noise patterns to filter out
        self.noise_patterns = [
            r'Hamburger Menu Icon.*?fill',
            r'Home outline',
            r'solid fill',
            r'STRICTLY CONFIDENTIAL',
            r'^\d+$',  # Single numbers on their own line
            r'^[^\w\s]{1,5}$',  # Lines with only symbols
        ]
    
    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text by removing noise patterns.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        # Remove noise patterns
        for pattern in self.noise_patterns:
            text = re.sub(pattern, '', text, flags=re.MULTILINE | re.IGNORECASE)
        
        # Remove excessive whitespace
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)  # Multiple blank lines to double
        text = re.sub(r'  +', ' ', text)  # Multiple spaces to single space
        
        # Remove very short isolated words (likely noise)
        lines = text.split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            # Keep line if it has at least 3 words or is part of a list
            if len(line.split()) >= 3 or (line and any(c.isdigit() for c in line[:5])):
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def extract_text_from_pdf(self, pdf_path: str) -> Dict[int, str]:
        """
        Extract text from PDF page by page.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary mapping page numbers to text content
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        print(f"📄 Extracting text from: {pdf_path}")
        
        reader = PdfReader(pdf_path)
        pages_text = {}
        
        for page_num, page in enumerate(tqdm(reader.pages, desc="Extracting pages"), start=1):
            text = page.extract_text()
            if text.strip():
                # Clean the text before storing
                cleaned_text = self._clean_text(text)
                if cleaned_text.strip():
                    pages_text[page_num] = cleaned_text
        
        print(f"✅ Extracted {len(pages_text)} pages")
        return pages_text
    
    def create_chunks(self, pages_text: Dict[int, str]) -> List[Chunk]:
        """
        Create overlapping chunks from page text.
        
        Args:
            pages_text: Dictionary of page numbers to text
            
        Returns:
            List of Chunk objects with metadata
        """
        chunks = []
        global_chunk_counter = 0
        
        print(f"🔪 Creating chunks (size={self.chunk_size}, overlap={self.chunk_overlap})")
        
        for page_num, text in tqdm(pages_text.items(), desc="Chunking pages"):
            # Split text into overlapping chunks
            page_chunks = self._split_text_with_overlap(text, page_num, global_chunk_counter)
            chunks.extend(page_chunks)
            global_chunk_counter += len(page_chunks)
        
        print(f"✅ Created {len(chunks)} chunks")
        return chunks
    
    def _split_text_with_overlap(self, text: str, page_num: int, start_chunk_id: int) -> List[Chunk]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to split
            page_num: Page number for metadata
            start_chunk_id: Starting ID for chunks
            
        Returns:
            List of Chunk objects
        """
        chunks = []
        text_length = len(text)
        start = 0
        chunk_counter = start_chunk_id
        
        while start < text_length:
            end = start + self.chunk_size
            
            # Extract chunk
            chunk_text = text[start:end]
            
            # Try to break at sentence or word boundary if not at end
            if end < text_length:
                # Look for sentence end
                last_period = chunk_text.rfind('. ')
                last_newline = chunk_text.rfind('\n')
                last_space = chunk_text.rfind(' ')
                
                # Prefer sentence boundary, then newline, then word boundary
                break_point = max(last_period, last_newline, last_space)
                if break_point > self.chunk_size * 0.5:  # Don't break too early
                    chunk_text = chunk_text[:break_point + 1]
                    end = start + len(chunk_text)
            
            # Create chunk with metadata
            if chunk_text.strip():
                chunk_id = f"c{chunk_counter}"
                chunks.append(Chunk(
                    text=chunk_text.strip(),
                    page_number=page_num,
                    chunk_id=chunk_id
                ))
                chunk_counter += 1
            
            # Move to next chunk with overlap
            start = end - self.chunk_overlap
            
            # Avoid infinite loop
            if start >= text_length or (end >= text_length and start < text_length):
                break
        
        return chunks
    
    def ingest(self, pdf_path: str) -> List[Chunk]:
        """
        Main ingestion pipeline.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of processed chunks
        """
        pages_text = self.extract_text_from_pdf(pdf_path)
        chunks = self.create_chunks(pages_text)
        return chunks


def ingest_pdf(pdf_path: str, chunk_size: int = 500, chunk_overlap: int = 100) -> List[Chunk]:
    """
    Convenience function to ingest a PDF file.
    
    Args:
        pdf_path: Path to PDF file
        chunk_size: Size of each chunk
        chunk_overlap: Overlap between chunks
        
    Returns:
        List of Chunk objects
    """
    ingestor = PDFIngestor(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return ingestor.ingest(pdf_path)
