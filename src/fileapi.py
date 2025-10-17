"""
FastAPI application for Book Assistant
Provides REST API endpoints to access book data
FIXED: Handles nested JSON structure with genres as keys
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import json
import os
from src.config import settings

# Initialize FastAPI app
app = FastAPI(
    title="Book Assistant API",
    description="API for accessing book data and recommendations",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class Book(BaseModel):
    """Book model matching the JSON structure"""
    id: str
    title: str
    author: str
    published_date: str
    pages: int
    genre: str
    language: str
    rating: float
    tags: List[str]
    summary: str

class BookSearchRequest(BaseModel):
    """Request model for book search"""
    query: Optional[str] = None
    genre: Optional[str] = None
    min_rating: Optional[float] = None
    max_pages: Optional[int] = None
    language: Optional[str] = None

# In-memory storage
books_data: List[Dict] = []

def load_books_data():
    """
    Load books data from nested JSON file
    FIXED: Extracts books from {"genres": {"Fiction": [...], "Fantasy": [...]}} structure
    """
    global books_data
    try:
        json_path = settings.books_data_path
        
        if not os.path.isabs(json_path):
            json_path = os.path.join(os.getcwd(), json_path)
        
        print(f"Loading books from: {json_path}")
        
        with open(json_path, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # FIX: Extract books from nested structure
        books_data = []
        if "genres" in raw_data:
            print("Detected nested JSON structure with 'genres' key")
            for genre_name, books_list in raw_data["genres"].items():
                if isinstance(books_list, list):
                    books_data.extend(books_list)
                    print(f"  Loaded {len(books_list)} books from {genre_name}")
        else:
            # Fallback: Assume flat list
            books_data = raw_data if isinstance(raw_data, list) else []
        
        print(f"✅ Successfully loaded {len(books_data)} total books")
        
        # Debug: Show sample
        if books_data:
            sample = books_data[0]
            print(f"Sample book: {sample.get('title', 'Unknown')} - {sample.get('genre', 'Unknown')}")
        
        return True
    except FileNotFoundError:
        print(f"❌ Error: Books data file not found at {json_path}")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON format - {e}")
        return False
    except Exception as e:
        print(f"❌ Error loading books data: {e}")
        import traceback
        traceback.print_exc()
        return False

@app.on_event("startup")
async def startup_event():
    """Load books on startup"""
    success = load_books_data()
    if not success:
        print("⚠️ Warning: Failed to load books data")

@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "message": "Book Assistant API",
        "status": "active",
        "total_books": len(books_data),
        "endpoints": [
            "/books - Get all books",
            "/books/{book_id} - Get specific book",
            "/books/genre/{genre} - Get books by genre",
            "/books/search - Search books with filters",
            "/genres - List all genres",
            "/stats - Collection statistics"
        ]
    }

@app.get("/books", response_model=List[Book])
async def get_all_books(
    limit: int = Query(default=100, ge=1, le=500),
    skip: int = Query(default=0, ge=0)
):
    """Get all books with pagination"""
    return books_data[skip:skip + limit]

@app.get("/books/{book_id}", response_model=Book)
async def get_book_by_id(book_id: str):
    """Get a specific book by its ID"""
    for book in books_data:
        if book["id"] == book_id:
            return book
    
    raise HTTPException(status_code=404, detail=f"Book with id '{book_id}' not found")

@app.get("/books/genre/{genre}", response_model=List[Book])
async def get_books_by_genre(genre: str):
    """Get all books in a specific genre"""
    filtered_books = [book for book in books_data if book["genre"].lower() == genre.lower()]
    
    if not filtered_books:
        raise HTTPException(status_code=404, detail=f"No books found in genre '{genre}'")
    
    return filtered_books

@app.post("/books/search", response_model=List[Book])
async def search_books(search_request: BookSearchRequest):
    """Search books with multiple filters"""
    filtered_books = books_data.copy()
    
    # Filter by genre
    if search_request.genre:
        filtered_books = [
            book for book in filtered_books 
            if book["genre"].lower() == search_request.genre.lower()
        ]
    
    # Filter by minimum rating
    if search_request.min_rating:
        filtered_books = [
            book for book in filtered_books 
            if book["rating"] >= search_request.min_rating
        ]
    
    # Filter by maximum pages
    if search_request.max_pages:
        filtered_books = [
            book for book in filtered_books 
            if book["pages"] <= search_request.max_pages
        ]
    
    # Filter by language
    if search_request.language:
        filtered_books = [
            book for book in filtered_books 
            if book["language"].lower() == search_request.language.lower()
        ]
    
    # Filter by query in title, author, or tags
    if search_request.query:
        query_lower = search_request.query.lower()
        filtered_books = [
            book for book in filtered_books 
            if (query_lower in book["title"].lower() or 
                query_lower in book["author"].lower() or
                any(query_lower in tag.lower() for tag in book.get("tags", [])))
        ]
    
    return filtered_books

@app.get("/genres")
async def get_all_genres():
    """Get list of all available genres"""
    genres = list(set(book["genre"] for book in books_data))
    return {"genres": sorted(genres)}

@app.get("/stats")
async def get_statistics():
    """Get statistics about the book collection"""
    if not books_data:
        return {"error": "No books data loaded"}
    
    genres = {}
    total_pages = 0
    total_rating = 0
    
    for book in books_data:
        # Count books per genre
        genre = book["genre"]
        genres[genre] = genres.get(genre, 0) + 1
        
        # Sum for averages
        total_pages += book["pages"]
        total_rating += book["rating"]
    
    return {
        "total_books": len(books_data),
        "genres": genres,
        "average_pages": round(total_pages / len(books_data), 2),
        "average_rating": round(total_rating / len(books_data), 2)
    }

# Run with: uvicorn src.fileapi:app --reload --host 0.0.0.0 --port 8000