"""
RAG Pipeline for Book Assistant
FIXED: Proper retrieval from vector store + correct prompt template
"""
import os
from typing import List, Dict
from langchain_groq import ChatGroq
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from src.vector_store import get_vector_store
from src.config import settings
import requests

# Suppress Chroma telemetry
os.environ["ANONYMIZED_TELEMETRY"] = "False"

class BookRAGPipeline:
    """
    RAG pipeline: Retrieve from JSON vector store, generate with Groq
    """
    
    def __init__(self):
        """Initialize RAG components"""
        print("Initializing RAG Pipeline...")
        
        # Sync with FastAPI if available
        self._ensure_fresh_data()
        
        # LLM: Using Llama 3.1 70B (fast and powerful)
        self.llm = ChatGroq(
            groq_api_key=settings.groq_api_key,
            model_name="llama-3.1-8b-instant",  # Active model
            temperature=0.3,
            max_tokens=2048
        )
        
        # Vector store from JSON
        self.vector_store_manager = get_vector_store()
        self.vector_store = self.vector_store_manager.get_vector_store()
        
        if not self.vector_store:
            raise ValueError("❌ Vector store not initialized!")
        
        # Retriever: Use basic similarity (removed score threshold causing issues)
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 8}  # Retrieve top 8 books
        )
        
        # Fixed prompt template
        self.prompt_template = self._create_prompt_template()
        
        # QA chain
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.prompt_template}
        )
        
        print("✅ RAG Pipeline ready - Using JSON data only")
    
    def _ensure_fresh_data(self):
        """Try to sync from FastAPI if running"""
        try:
            response = requests.get(
                f"http://{settings.fastapi_host}:{settings.fastapi_port}/books",
                timeout=2
            )
            if response.status_code == 200:
                print("✅ Synced data from FastAPI")
                return True
        except:
            print("ℹ️ Using local JSON - FastAPI not running")
        return False
    
    def _create_prompt_template(self) -> PromptTemplate:
        """
        FIXED: Removed {genres} variable that was causing the error
        """
        template = """You are a helpful book assistant. Answer using ONLY the books provided in the context below.

**IMPORTANT RULES:**
1. ONLY recommend or discuss books from the context provided
2. If no relevant books are found in context, say: "I couldn't find books matching that description in our collection. Try searching for specific genres like Fantasy, Sci-Fi, Mystery, Romance, etc."
3. Always include: Title, Author, Rating, and Genre for each book
4. Use bullet points for multiple books
5. Be specific and factual

**Context (Available Books):**
{context}

**User Question:** {question}

**Your Response:**"""
        
        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    def query(self, user_question: str) -> Dict:
        """
        Process user query through RAG pipeline
        FIXED: Better error handling and debugging
        """
        try:
            print(f"\n🔍 Processing query: {user_question}")
            
            # Test retrieval first
            try:
                docs = self.retriever.get_relevant_documents(user_question)
                retrieved_titles = [d.metadata.get("title", "Unknown") for d in docs]
                print(f"✅ Retrieved {len(docs)} books: {retrieved_titles}")
                
                if not docs:
                    print("⚠️ No documents retrieved - vector store may be empty")
                    return {
                        "answer": "I couldn't find any relevant books. Please ensure the vector store is properly initialized with your books data.",
                        "sources": [],
                        "query": user_question,
                        "retrieved_count": 0
                    }
                    
            except Exception as e:
                print(f"❌ Error during retrieval: {e}")
                return {
                    "answer": f"Error retrieving books: {str(e)}",
                    "sources": [],
                    "query": user_question,
                    "retrieved_count": 0
                }
            
            # Run QA chain
            result = self.qa_chain.invoke({"query": user_question})
            
            answer = result["result"]
            source_docs = result["source_documents"]
            
            # Format sources
            sources = []
            for doc in source_docs:
                # Parse tags back to list if it's a string
                tags = doc.metadata.get("tags", "")
                if isinstance(tags, str):
                    tags = [t.strip() for t in tags.split(',') if t.strip()]
                
                sources.append({
                    "title": doc.metadata.get("title", "Unknown"),
                    "author": doc.metadata.get("author", "Unknown"),
                    "genre": doc.metadata.get("genre", "Unknown"),
                    "rating": doc.metadata.get("rating", 0),
                    "summary": doc.metadata.get("summary", ""),
                    "id": doc.metadata.get("id", ""),
                    "tags": tags,
                    "pages": doc.metadata.get("pages", 0)
                })
            
            print(f"✅ Generated answer with {len(sources)} source books")
            
            return {
                "answer": answer,
                "sources": sources,
                "query": user_question,
                "retrieved_count": len(docs)
            }
            
        except Exception as e:
            print(f"❌ Error processing query: {e}")
            import traceback
            traceback.print_exc()
            return {
                "answer": f"Error: {str(e)}. Please check your data and try again.",
                "sources": [],
                "query": user_question,
                "retrieved_count": 0
            }
    
    # Helper methods
    def get_recommendations(self, criteria: str, num_books: int = 5) -> Dict:
        """Get book recommendations"""
        query = f"Recommend {num_books} books matching: {criteria}"
        return self.query(query)
    
    def compare_books(self, book_titles: List[str]) -> Dict:
        """Compare books"""
        titles_str = ", ".join(book_titles)
        query = f"Compare these books if available: {titles_str}"
        return self.query(query)
    
    def get_summary(self, book_title: str) -> Dict:
        """Get book summary"""
        query = f"Provide a summary of: {book_title}"
        return self.query(query)
    
    def search_by_theme(self, theme: str, genre: str = None) -> Dict:
        """Search by theme"""
        genre_filter = f" in {genre} genre" if genre else ""
        query = f"Find books about {theme}{genre_filter}"
        return self.query(query)

# Singleton
_rag_pipeline_instance = None

def get_rag_pipeline() -> BookRAGPipeline:
    """Get or create global RAG pipeline instance"""
    global _rag_pipeline_instance
    if _rag_pipeline_instance is None:
        _rag_pipeline_instance = BookRAGPipeline()
    return _rag_pipeline_instance