"""
Prompt templates for RAG system.
Ensures grounded, citation-based responses.
"""
from typing import List, Tuple
from ingest import Chunk


def build_rag_prompt(query: str, retrieved_chunks: List[Tuple[Chunk, float]], conversation_history: List[dict] = None) -> str:
    """
    Build the RAG prompt for Gemini.
    
    Args:
        query: User's question
        retrieved_chunks: List of (Chunk, score) tuples
        conversation_history: Previous conversation turns
        
    Returns:
        Formatted prompt string
    """
    # Build context from retrieved chunks
    context_parts = []
    for i, (chunk, score) in enumerate(retrieved_chunks, 1):
        context_parts.append(
            f"[Chunk {i} - Page {chunk.page_number}, ID: {chunk.chunk_id}]\n{chunk.text}\n"
        )
    
    context = "\n".join(context_parts)
    
    # Build conversation context if exists
    history_text = ""
    if conversation_history and len(conversation_history) > 0:
        history_text = "\nPrevious conversation:\n"
        for turn in conversation_history[-3:]:  # Last 3 turns max
            history_text += f"User: {turn.get('user', '')}\n"
            if 'assistant' in turn:
                history_text += f"Assistant: {turn.get('assistant', '')}\n"
        history_text += "\n"
    
    prompt = f"""You are a STRICT document analysis assistant. Your ONLY task is to answer questions using EXCLUSIVELY the provided document context.

{history_text}DOCUMENT CONTEXT:
{context}

USER QUESTION: {query}

CRITICAL RULES (MUST FOLLOW):
1. Answer ONLY from the document context above - NO external knowledge
2. For numeric questions: Quote EXACT numbers as written - NEVER calculate or estimate
3. If answer is NOT explicitly in the context: Respond EXACTLY "Not found in the document."
4. DO NOT infer, assume, or extrapolate beyond what is explicitly stated
5. ALWAYS cite sources using format [pN:cID] (page:chunk)

MANDATORY RESPONSE FORMAT:

Answer:
[Direct, concise answer with inline citations [pN:cID]]

Citations:
[p5:c12], [p7:c18]

Evidence:
[p5:c12] "exact quote from document"
[p7:c18] "exact quote from document"

If the answer is not in the document, respond ONLY:
"Not found in the document."

Do NOT add explanations, apologies, or external information.
"""
    
    return prompt


def build_query_rewrite_prompt(original_query: str, conversation_history: List[dict]) -> str:
    """
    Build prompt to rewrite a follow-up question with conversation context.
    
    Args:
        original_query: User's current question
        conversation_history: Previous conversation turns
        
    Returns:
        Rewritten standalone question
    """
    if not conversation_history or len(conversation_history) == 0:
        return original_query
    
    # Build recent history
    history_text = ""
    for turn in conversation_history[-3:]:  # Last 3 turns
        history_text += f"User: {turn.get('user', '')}\n"
        if 'assistant' in turn:
            # Only include short version of assistant response
            assistant_text = turn.get('assistant', '')
            if len(assistant_text) > 200:
                assistant_text = assistant_text[:200] + "..."
            history_text += f"Assistant: {assistant_text}\n"
    
    prompt = f"""Given the conversation history, rewrite the follow-up question to be a standalone question that captures the full context.

CONVERSATION HISTORY:
{history_text}

FOLLOW-UP QUESTION: {original_query}

Rewrite this as a clear, standalone question that can be understood without the conversation history. Keep it concise and focused.

STANDALONE QUESTION:"""
    
    return prompt


def extract_answer_only(response: str) -> str:
    """
    Extract just the answer portion from a formatted response.
    
    Args:
        response: Full formatted response
        
    Returns:
        Answer portion only
    """
    if "ANSWER:" in response:
        answer_part = response.split("ANSWER:")[1]
        if "EVIDENCE:" in answer_part:
            answer_part = answer_part.split("EVIDENCE:")[0]
        return answer_part.strip()
    return response.strip()


# System prompt for conversation context
SYSTEM_PROMPT = """You are a helpful document analysis assistant. You answer questions based strictly on provided document context. You never make up information or use external knowledge. When information is not in the document, you clearly state "Not found in the document." You always provide citations to support your answers."""
