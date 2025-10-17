"""
Vector Store module for Book Assistant
FIXED: Handles nested JSON structure and suppresses ChromaDB telemetry
"""
import json
import os
from typing import List, Dict
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.docstore.document import Document
from src.config import settings

# Suppress ChromaDB telemetry warnings
os.environ["ANONYMIZED_TELEMETRY"] = "False"

class BookVectorStore:
    """
    Manages vector embeddings for book data using ChromaDB
    """
    
    def __init__(self):
        """Initialize embeddings model and vector store"""
        print("Initializing BookVectorStore...")
        
        # Initialize embedding model
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        self.vector_store = None
        self.books_data = []
        
    def load_books_data(self) -> bool:
        """
        Load books data from nested JSON file
        FIXED: Extracts books from {"genres": {"Fiction": [...], "Fantasy": [...]}} structure
        """
        try:
            json_path = settings.books_data_path
            
            if not os.path.isabs(json_path):
                json_path = os.path.join(os.getcwd(), json_path)
            
            print(f"Loading books from: {json_path}")
            
            with open(json_path, 'r', encoding='utf-8') as f:
                raw_data = json.load(f)
            
            # FIX: Extract books from nested structure
            self.books_data = []
            if "genres" in raw_data:
                print("Detected nested JSON structure with 'genres' key")
                for genre_name, books_list in raw_data["genres"].items():
                    if isinstance(books_list, list):
                        # FIX: Convert published_date to string if it's an integer
                        for book in books_list:
                            if isinstance(book.get("published_date"), int):
                                book["published_date"] = str(book["published_date"])
                        self.books_data.extend(books_list)
                        print(f"  Loaded {len(books_list)} books from {genre_name}")
            else:
                # Fallback: Assume flat list
                self.books_data = raw_data if isinstance(raw_data, list) else []
            
            print(f"✅ Loaded {len(self.books_data)} total books from JSON")
            
            # Validate
            if not self.books_data:
                print("⚠️ Warning: No books loaded - check JSON structure")
                return False
                
            # Debug sample
            if self.books_data:
                sample = self.books_data[0]
                print(f"Sample: {sample.get('title', 'Unknown')} ({sample.get('genre', 'Unknown')})")
            
            return True
        except Exception as e:
            print(f"❌ Error loading books data: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def create_documents(self) -> List[Document]:
        """
        Convert book data into LangChain Document objects
        """
        documents = []
        
        for book in self.books_data:
            if not isinstance(book, dict):
                print(f"Skipping invalid book entry: {book}")
                continue
            
            # Rich content for embedding
            tags_str = ', '.join(book.get('tags', []))
            content = f"""
Title: {book.get('title', 'Unknown')}
Author: {book.get('author', 'Unknown')}
Genre: {book.get('genre', 'Unknown')}
Summary: {book.get('summary', '')}
Tags: {tags_str}
Published: {book.get('published_date', 'Unknown')}
Rating: {book.get('rating', 0)}/5
Pages: {book.get('pages', 0)}
Language: {book.get('language', 'English')}
            """.strip()
            
            # Metadata (convert tags list to string for ChromaDB compatibility)
            metadata = {
                "id": str(book.get("id", "")),
                "title": str(book.get("title", "Unknown")),
                "author": str(book.get("author", "Unknown")),
                "genre": str(book.get("genre", "Unknown")),
                "rating": float(book.get("rating", 0)),
                "pages": int(book.get("pages", 0)),
                "language": str(book.get("language", "English")),
                "published_date": str(book.get("published_date", "Unknown")),
                "tags": tags_str,  # Convert list to string
                "summary": str(book.get("summary", ""))
            }
            
            doc = Document(
                page_content=content,
                metadata=metadata
            )
            documents.append(doc)
        
        print(f"✅ Created {len(documents)} documents for embedding")
        return documents
    
    def initialize_vector_store(self, force_recreate: bool = False) -> bool:
        """
        Initialize or load the vector store
        """
        try:
            os.makedirs(settings.vector_db_path, exist_ok=True)
            persist_directory = settings.vector_db_path
            
            # Check if exists
            store_exists = os.path.exists(persist_directory) and \
                          len(os.listdir(persist_directory)) > 0
            
            if store_exists and not force_recreate:
                print("Loading existing vector store...")
                self.vector_store = Chroma(
                    persist_directory=persist_directory,
                    embedding_function=self.embeddings
                )
                
                # Verify it has data
                try:
                    test_results = self.vector_store.similarity_search("test", k=1)
                    print(f"✅ Vector store loaded with {len(test_results)} sample results")
                except Exception as e:
                    print(f"⚠️ Vector store exists but may be empty: {e}")
                    print("Recreating vector store...")
                    return self.initialize_vector_store(force_recreate=True)
                
                return True
            
            # Create new vector store
            print("Creating new vector store...")
            
            # Load books data
            if not self.load_books_data():
                print("❌ Failed to load books data")
                return False
            
            # Create documents
            documents = self.create_documents()
            
            if not documents:
                print("❌ No documents to embed - check JSON structure")
                return False
            
            print(f"Generating embeddings for {len(documents)} books (this may take 1-2 minutes)...")
            
            # Create vector store with embeddings
            self.vector_store = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory=persist_directory
            )
            
            # Persist to disk
            self.vector_store.persist()
            print(f"✅ Vector store created and saved to {persist_directory}")
            
            # Verify
            test_results = self.vector_store.similarity_search("fantasy", k=2)
            print(f"✅ Verification: Found {len(test_results)} results for test query")
            
            return True
            
        except Exception as e:
            print(f"❌ Error initializing vector store: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        """Perform semantic similarity search"""
        if not self.vector_store:
            raise ValueError("Vector store not initialized")
        
        try:
            results = self.vector_store.similarity_search(query, k=k)
            return results
        except Exception as e:
            print(f"Error during similarity search: {e}")
            return []
    
    def similarity_search_with_score(self, query: str, k: int = 5) -> List[tuple]:
        """Perform semantic similarity search with relevance scores"""
        if not self.vector_store:
            raise ValueError("Vector store not initialized")
        
        try:
            results = self.vector_store.similarity_search_with_score(query, k=k)
            return results
        except Exception as e:
            print(f"Error during similarity search: {e}")
            return []
    
    def get_vector_store(self):
        """Get the vector store instance"""
        return self.vector_store

# Global instance
_vector_store_instance = None

def get_vector_store() -> BookVectorStore:
    """Get or create global vector store instance (Singleton)"""
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = BookVectorStore()
        _vector_store_instance.initialize_vector_store()
    return _vector_store_instance