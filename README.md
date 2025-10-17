<<<<<<< HEAD
#  Book Assistant - AI-Powered Book Discovery

A comprehensive book recommendation system using **RAG (Retrieval-Augmented Generation)**, **LangChain**, **Groq LLM**, **FastAPI**, and **Streamlit**.

##  Features

- **Intelligent Recommendations**: Get personalized book suggestions based on your preferences
- **Semantic Search**: Find books using natural language queries
- **Book Summaries**: Get concise summaries of any book in the database
- **Book Comparisons**: Compare multiple books side-by-side
- **Theme-based Discovery**: Explore books by themes and topics
- **Interactive UI**: Beautiful Streamlit interface with chat functionality
- **REST API**: FastAPI backend for data access
- **Vector Search**: Powered by ChromaDB for semantic similarity

##  Architecture

```
User Query → Streamlit UI → RAG Pipeline → Vector Store (Semantic Search)
                                ↓
                            Retrieved Books
                                ↓
                        Groq LLM (Generation) → Response to User
```

##  Prerequisites

- Python 3.8 or higher
- Groq API Key ([Get it here](https://console.groq.com/))
- 2GB+ free disk space (for embeddings)

##  Quick Start

### 1. Clone or Download the Project

Ensure you have the following structure:
```
D:/Book_Assistant/
├── data/
│   └── books.json
├── src/
│   ├── __init__.py
│   ├── api.py
│   ├── config.py
│   ├── rag_pipeline.py
│   └── vector_store.py
├── ui/
│   └── streamlit_app.py
├── .env
├── requirements.txt
└── README.md
```

### 2. Set Up Environment

#### Windows:
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### Linux/Mac:
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Edit the `.env` file and add your Groq API key:

```env
GROQ_API_KEY=your_actual_groq_api_key_here
FASTAPI_HOST=127.0.0.1
FASTAPI_PORT=8000
VECTOR_DB_PATH=./vectordb
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
BOOKS_DATA_PATH=./data/books.json
```

### 4. Prepare Your Data

Ensure your `books.json` is in the `data/` folder with the following structure:

```json
[
  {
    "id": "fiction_1",
    "title": "Book Title",
    "author": "Author Name",
    "published_date": "2020",
    "pages": 300,
    "genre": "Fiction",
    "language": "English",
    "rating": 4.5,
    "tags": ["adventure", "drama"],
    "summary": "Book summary here..."
  }
]
```

### 5. Run the Application

#### Option A: Run FastAPI (Optional - for direct API access)

```bash
# From project root
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
```

Access API documentation at: `http://localhost:8000/docs`

#### Option B: Run Streamlit UI (Recommended)

```bash
# From project root
streamlit run ui/streamlit_app.py
```

The app will open in your browser at: `http://localhost:8501`

**Note**: The Streamlit app will automatically initialize the RAG pipeline, which may take 1-2 minutes on first run to generate embeddings.

##  Usage Guide

### Query Types

1. **Free Chat** 
   - Ask any question about books
   - Example: "Suggest mystery books for beginners"

2. **Get Recommendations** 
   - Specify your preferences
   - Example: "Fantasy books like Harry Potter but shorter"

3. **Book Summary** 
   - Get summaries of specific books
   - Example: "Summarize The Great Gatsby"

4. **Compare Books** 
   - Compare 2-3 books
   - Example: Compare "1984" and "Brave New World"

5. **Search by Theme** 
   - Find books by theme/topic
   - Example: "Books about time travel in Sci-Fi"

### Example Queries

```
 "Recommend 5 mystery books for beginners"
 "What's the plot of To Kill a Mockingbird?"
 "Compare Pride and Prejudice and Jane Eyre"
 "Fantasy books with strong female leads"
 "Best rated sci-fi books under 300 pages"
 "Books similar to Harry Potter"
 "Summarize the top 3 romance novels"
```

##  How It Works

### 1. **Vector Store Creation**
- Books are converted into embeddings using HuggingFace models
- Stored in ChromaDB for fast semantic search
- Created automatically on first run

### 2. **Query Processing**
- User query is sent to the RAG pipeline
- Vector store retrieves top 5 most relevant books
- Retrieved context is passed to Groq LLM

### 3. **Answer Generation**
- Groq LLM (Mixtral-8x7b) generates response
- Response includes recommendations with reasoning
- Source books are displayed for transparency

## 📊 API Endpoints

If running FastAPI separately:

- `GET /` - API health check
- `GET /books` - Get all books (with pagination)
- `GET /books/{book_id}` - Get specific book
- `GET /books/genre/{genre}` - Get books by genre
- `POST /books/search` - Search with filters
- `GET /genres` - List all genres
- `GET /stats` - Collection statistics

## 🔧 Troubleshooting

### Issue: "GROQ_API_KEY not found"
**Solution**: Ensure `.env` file exists and contains valid API key

### Issue: "Books data file not found"
**Solution**: Check that `books.json` is in `data/` folder

### Issue: Vector store initialization takes long
**Solution**: Normal on first run. Subsequent runs load cached embeddings (much faster)

### Issue: Import errors
**Solution**: Ensure virtual environment is activated and all dependencies are installed

### Issue: Port already in use
**Solution**: Change port in `.env` or kill process using the port

##  Project Structure Explained

```
Book_Assistant/
│
├── data/                      # Data storage
│   └── books.json       # Book database (JSON)
│
├── src/                       # Source code
│   ├── __init__.py           # Package initializer
│   ├── config.py             # Configuration & environment variables
│   ├── api.py                # FastAPI REST API
│   ├── vector_store.py       # ChromaDB vector store management
│   └── rag_pipeline.py       # RAG + LangChain + Groq integration
│
├── ui/                        # User interface
│   └── streamlit_app.py      # Streamlit web app
│
├── vectordb/                  # Vector embeddings (auto-generated)
│
├── .env                       # Environment variables (API keys)
├── requirements.txt           # Python dependencies
└── README.md                  # Documentation
```

## 🧪 Testing

### Test FastAPI:
```bash
# Start API
uvicorn src.api:app --reload

# In another terminal, test endpoints
curl http://localhost:8000/
curl http://localhost:8000/books
curl http://localhost:8000/stats
```

### Test RAG Pipeline:
```python
from src.rag_pipeline import get_rag_pipeline

pipeline = get_rag_pipeline()
result = pipeline.query("Recommend mystery books")
print(result["answer"])
```

##  Customization

### Change LLM Model
Edit `src/rag_pipeline.py`:
```python
self.llm = ChatGroq(
    model_name="llama-3.1-70b-versatile",  # Change model here
    temperature=0.5  # Adjust creativity
)
```

### Modify Prompt Template
Edit `_create_prompt_template()` in `src/rag_pipeline.py`

### Adjust Number of Retrieved Books
Edit `src/rag_pipeline.py`:
```python
self.retriever = self.vector_store.as_retriever(
    search_kwargs={"k": 10}  # Change from 5 to 10
)
```

### Change UI Theme
Edit `ui/streamlit_app.py` CSS section

##  Technologies Used

- **LangChain**: RAG framework and LLM orchestration
- **Groq**: Ultra-fast LLM inference (Mixtral-8x7b)
- **ChromaDB**: Vector database for embeddings
- **HuggingFace**: Sentence transformers for embeddings
- **FastAPI**: High-performance REST API
- **Streamlit**: Interactive web interface
- **Python**: Core programming language

## 🔮 Future Enhancements

- [ ] User authentication and profiles
- [ ] Save favorite books and reading lists
- [ ] Multi-language support
- [ ] Book ratings and reviews integration
- [ ] Advanced filtering (publication year, awards)
- [ ] Export recommendations as PDF
- [ ] Integration with online bookstores
- [ ] Social sharing features

## 📄 License

This project is open source and available under the MIT License.

##  Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

##  Support

For issues or questions:
1. Check the Troubleshooting section
2. Review example queries
3. Ensure all dependencies are installed
4. Verify API key is valid

##  Acknowledgments

- Groq for providing fast LLM inference
- LangChain for the RAG framework
- HuggingFace for embedding models
- Streamlit for the amazing UI framework

---

**Made with ❤️ for book lovers everywhere**
=======
# Book_Wise-AI-Powered-Book-Assistant
Ai powered book assistant that helps you suggest books according to your needs
>>>>>>> 08628ccc6a2f35d556947c60b77ce55e2a114541
#   B O O K _ W I S E - A I - W E B S I T E 
 
 
