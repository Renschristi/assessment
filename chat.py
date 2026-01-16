"""
Conversational chat module with Gemini integration.
Manages multi-turn conversations with document grounding.
"""
import os
from typing import List, Dict, Optional
import google.generativeai as genai
from retriever import VectorRetriever
from prompt import build_rag_prompt, build_query_rewrite_prompt, SYSTEM_PROMPT


class ConversationalRAG:
    """Manages multi-turn RAG conversations."""
    
    def __init__(
        self,
        retriever: VectorRetriever,
        api_key: str,
        model_name: str = "gemini-1.5-flash",
        top_k: int = 5,
        temperature: float = 0.1
    ):
        """
        Initialize conversational RAG system.
        
        Args:
            retriever: Initialized VectorRetriever
            api_key: Google Gemini API key
            model_name: Gemini model to use
            top_k: Number of chunks to retrieve
            temperature: Generation temperature (low for factual responses)
        """
        self.retriever = retriever
        self.top_k = top_k
        self.conversation_history = []
        
        # Configure Gemini with strict temperature
        genai.configure(api_key=api_key)
        # Try different model name formats for compatibility
        try:
            self.model = genai.GenerativeModel(model_name)
        except:
            # Try without version prefix if it fails
            model_name_alt = model_name.replace('models/', '')
            self.model = genai.GenerativeModel(model_name_alt)
        self.temperature = min(temperature, 0.2)  # Enforce max 0.2 for factual accuracy
        
        print(f"🤖 Initialized chat with model: {model_name}")
    
    def _rewrite_query(self, query: str) -> str:
        """
        Rewrite follow-up questions to be standalone using conversation history.
        
        Args:
            query: Original user query
            
        Returns:
            Rewritten standalone query
        """
        if not self.conversation_history:
            return query
        
        # Build rewrite prompt
        rewrite_prompt = build_query_rewrite_prompt(query, self.conversation_history)
        
        try:
            response = self.model.generate_content(
                rewrite_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=200
                )
            )
            rewritten = response.text.strip()
            
            # Clean up the response
            if "STANDALONE QUESTION:" in rewritten:
                rewritten = rewritten.split("STANDALONE QUESTION:")[-1].strip()
            
            print(f"📝 Rewritten query: {rewritten}")
            return rewritten
        except Exception as e:
            print(f"⚠️  Query rewrite failed: {e}. Using original query.")
            return query
    
    def answer_question(self, query: str, debug: bool = True) -> str:
        """
        Answer a question using RAG.
        
        Args:
            query: User's question
            debug: Whether to show retrieval debug info
            
        Returns:
            Model's answer with citations
        """
        # Rewrite query if it's a follow-up
        search_query = self._rewrite_query(query)
        
        # Retrieve relevant chunks
        retrieved_chunks = self.retriever.retrieve(
            search_query,
            top_k=self.top_k,
            debug=debug
        )
        
        if not retrieved_chunks:
            return "Not found in the document."
        
        # Build RAG prompt
        prompt = build_rag_prompt(
            query=query,  # Use original query for answering
            retrieved_chunks=retrieved_chunks,
            conversation_history=self.conversation_history
        )
        
        # Generate answer
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=1000
                )
            )
            answer = response.text.strip()
            
            # Store in conversation history
            self.conversation_history.append({
                "user": query,
                "assistant": answer,
                "retrieved_chunks": [(c.chunk_id, c.page_number) for c, _ in retrieved_chunks]
            })
            
            return answer
            
        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg
    
    def chat_loop(self):
        """Run interactive chat loop."""
        print("\n" + "="*80)
        print("🎯 RAG CONVERSATIONAL AGENT")
        print("="*80)
        print("Ask questions about the document. Type 'quit' or 'exit' to stop.")
        print("Type 'clear' to clear conversation history.")
        print("="*80 + "\n")
        
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Goodbye!")
                    break
                
                # Check for clear command
                if user_input.lower() == 'clear':
                    self.conversation_history = []
                    print("🧹 Conversation history cleared.\n")
                    continue
                
                # Get answer
                print()  # Blank line before retrieval debug
                answer = self.answer_question(user_input, debug=True)
                
                # Display answer
                print(f"Assistant: {answer}\n")
                print("-" * 80 + "\n")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}\n")
    
    def reset_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        print("🧹 Conversation history cleared.")


def create_chat_agent(
    retriever: VectorRetriever,
    api_key: str,
    model_name: str = "gemini-1.5-flash",
    top_k: int = 5
) -> ConversationalRAG:
    """
    Convenience function to create a chat agent.
    
    Args:
        retriever: Initialized VectorRetriever
        api_key: Gemini API key
        model_name: Model to use
        top_k: Number of chunks to retrieve
        
    Returns:
        Initialized ConversationalRAG
    """
    return ConversationalRAG(
        retriever=retriever,
        api_key=api_key,
        model_name=model_name,
        top_k=top_k
    )
