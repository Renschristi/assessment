"""
Vector retrieval module using FAISS and sentence transformers.
Provides semantic search over document chunks.
"""
import os
import pickle
from typing import List, Tuple, Optional
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from ingest import Chunk


class VectorRetriever:
    """Handles vector indexing and semantic retrieval."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize retriever with embedding model.
        
        Args:
            model_name: Name of the sentence-transformers model
        """
        print(f"🔧 Loading embedding model: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        self.dimension = self.embedding_model.get_sentence_embedding_dimension()
        self.index = None
        self.chunks = []
    
    def build_index(self, chunks: List[Chunk]) -> None:
        """
        Build FAISS index from chunks.
        
        Args:
            chunks: List of Chunk objects to index
        """
        if not chunks:
            raise ValueError("Cannot build index from empty chunks list")
        
        self.chunks = chunks
        
        print(f"🔨 Building vector index for {len(chunks)} chunks...")
        
        # Extract texts and generate embeddings
        texts = [chunk.text for chunk in chunks]
        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Create FAISS index
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner Product (cosine similarity)
        self.index.add(embeddings.astype('float32'))
        
        print(f"✅ Index built with {self.index.ntotal} vectors")
    
    def retrieve(self, query: str, top_k: int = 5, debug: bool = True) -> List[Tuple[Chunk, float]]:
        """
        Retrieve most relevant chunks for a query.
        
        Args:
            query: Search query
            top_k: Number of results to return
            debug: Whether to print debug information
            
        Returns:
            List of (Chunk, score) tuples
        """
        if self.index is None:
            raise ValueError("Index not built. Call build_index() first.")
        
        # Encode query
        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_numpy=True
        )
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        # Collect results
        results = []
        for idx, score in zip(indices[0], scores[0]):
            if idx < len(self.chunks):
                results.append((self.chunks[idx], float(score)))
        
        # Debug output
        if debug:
            self._print_retrieval_debug(query, results)
        
        return results
    
    def _print_retrieval_debug(self, query: str, results: List[Tuple[Chunk, float]]) -> None:
        """Print debug information about retrieval."""
        print("\n" + "="*80)
        print(f"🔍 RETRIEVAL DEBUG")
        print("="*80)
        print(f"Query: {query}")
        print(f"Retrieved {len(results)} chunks:\n")
        
        for i, (chunk, score) in enumerate(results, 1):
            print(f"[{i}] Score: {score:.4f} | Page: {chunk.page_number} | ID: {chunk.chunk_id}")
            # Show snippet of text (first 200 chars)
            snippet = chunk.text[:200].replace('\n', ' ')
            if len(chunk.text) > 200:
                snippet += "..."
            print(f"    Text: {snippet}")
            print()
        print("="*80 + "\n")
    
    def save_index(self, index_path: str, chunks_path: str) -> None:
        """
        Save index and chunks to disk.
        
        Args:
            index_path: Path to save FAISS index
            chunks_path: Path to save chunks
        """
        if self.index is None:
            raise ValueError("No index to save")
        
        faiss.write_index(self.index, index_path)
        with open(chunks_path, 'wb') as f:
            pickle.dump(self.chunks, f)
        
        print(f"💾 Index saved to {index_path}")
        print(f"💾 Chunks saved to {chunks_path}")
    
    def load_index(self, index_path: str, chunks_path: str) -> None:
        """
        Load index and chunks from disk.
        
        Args:
            index_path: Path to FAISS index
            chunks_path: Path to chunks file
        """
        if not os.path.exists(index_path):
            raise FileNotFoundError(f"Index file not found: {index_path}")
        if not os.path.exists(chunks_path):
            raise FileNotFoundError(f"Chunks file not found: {chunks_path}")
        
        self.index = faiss.read_index(index_path)
        with open(chunks_path, 'rb') as f:
            self.chunks = pickle.load(f)
        
        print(f"📂 Loaded index with {self.index.ntotal} vectors")
        print(f"📂 Loaded {len(self.chunks)} chunks")


def create_retriever(chunks: List[Chunk], model_name: str = "all-mpnet-base-v2") -> VectorRetriever:
    """
    Convenience function to create and build a retriever.
    
    Args:
        chunks: List of chunks to index
        model_name: Embedding model name
        
    Returns:
        Initialized VectorRetriever
    """
    retriever = VectorRetriever(model_name=model_name)
    retriever.build_index(chunks)
    return retriever
