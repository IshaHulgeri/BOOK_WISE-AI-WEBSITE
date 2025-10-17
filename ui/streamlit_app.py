"""
Streamlit UI for Book Assistant
FIXED: Correct imports and better error handling
"""
import streamlit as st
import requests
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.book_rag import get_rag_pipeline  # Fixed import
from src.config import settings

# Page configuration
st.set_page_config(
    page_title=" Book Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1F77B4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .source-card {
        background-color: #e8f4f8;
        padding: 0.8rem;
        border-radius: 8px;
        margin: 0.3rem 0;
        border-left: 4px solid #1F77B4;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag_pipeline" not in st.session_state:
    with st.spinner("🔧 Initializing Book Assistant... This may take a moment."):
        try:
            st.session_state.rag_pipeline = get_rag_pipeline()
            st.success("✅ Book Assistant ready!")
        except Exception as e:
            st.error(f"❌ Error initializing assistant: {e}")
            st.error("Please check:")
            st.error("1. Your .env file has GROQ_API_KEY")
            st.error("2. books.json is in data/ folder")
            st.error("3. Virtual environment is activated")
            st.stop()

def display_source_books(sources):
    """Display source books"""
    if not sources:
        return
    
    st.markdown("### 📖 Source Books Referenced")
    
    for idx, source in enumerate(sources, 1):
        with st.expander(f"📕 {source['title']} by {source['author']}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Genre:** {source['genre']}")
                st.markdown(f"**Pages:** {source.get('pages', 'N/A')}")
                tags = source.get('tags', [])
                if isinstance(tags, list) and tags:
                    st.markdown(f"**Tags:** {', '.join(tags)}")
                elif isinstance(tags, str) and tags:
                    st.markdown(f"**Tags:** {tags}")
                st.markdown(f"**Summary:** {source['summary']}")
            
            with col2:
                st.metric("Rating", f"⭐ {source['rating']}/5")

def get_api_stats():
    """Fetch statistics from FastAPI"""
    try:
        response = requests.get(
            f"http://{settings.fastapi_host}:{settings.fastapi_port}/stats",
            timeout=2
        )
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

# Main header
st.markdown('<h1 class="main-header">📚 Book Assistant</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Your AI-powered book discovery companion</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2702/2702154.png", width=100)
    st.title("🎯 Quick Actions")
    
    # Query type selector
    query_type = st.selectbox(
        "Choose query type:",
        [
            "💬 Free Chat",
            "🔍 Get Recommendations",
            "📖 Book Summary",
            "⚖️ Compare Books",
            "🎨 Search by Theme"
        ]
    )
    
    st.divider()
    
    # Display API statistics
    st.subheader("📊 Collection Stats")
    stats = get_api_stats()
    if stats:
        st.metric("Total Books", stats.get("total_books", "N/A"))
        st.metric("Avg Rating", f"⭐ {stats.get('average_rating', 'N/A')}")
        st.metric("Avg Pages", stats.get("average_pages", "N/A"))
        
        with st.expander("Genres"):
            genres = stats.get("genres", {})
            for genre, count in genres.items():
                st.write(f"• {genre}: {count} books")
    else:
        st.info("💡 Start FastAPI to see stats:\n\n`uvicorn src.fileapi:app --reload`")
    
    st.divider()
    
    # Example queries
    st.subheader("💡 Example Queries")
    examples = [
        "Suggest 5 fantasy books",
        "Best mystery books for beginners",
        "Books about adventure",
        "Compare fiction and sci-fi books",
        "Romance books with high ratings",
        "Technical books for programmers"
    ]
    
    for example in examples:
        if st.button(example, key=f"example_{example}", use_container_width=True):
            st.session_state.example_query = example
    
    st.divider()
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    # Reset vector store button
    if st.button("🔄 Reset Vector Store", use_container_width=True, help="Use this if you updated books.json"):
        import shutil
        if os.path.exists(settings.vector_db_path):
            shutil.rmtree(settings.vector_db_path)
            st.success("Vector store deleted! Restart app to rebuild.")

# Main chat interface
st.markdown("### 💭 Chat with Book Assistant")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Display sources if available
        if message["role"] == "assistant" and "sources" in message:
            if message["sources"]:
                display_source_books(message["sources"])

# Query input based on selected type
user_input = None

if query_type == "💬 Free Chat":
    # Check if example query was clicked
    if "example_query" in st.session_state:
        user_input = st.session_state.example_query
        del st.session_state.example_query
    else:
        user_input = st.chat_input("Ask me anything about books...")

elif query_type == "🔍 Get Recommendations":
    with st.form("recommendations_form"):
        st.write("Get personalized book recommendations")
        criteria = st.text_area(
            "Describe what you're looking for:",
            placeholder="E.g., mystery books for beginners, fantasy with magic"
        )
        num_books = st.slider("Number of recommendations:", 1, 10, 5)
        submit = st.form_submit_button("Get Recommendations")
        
        if submit and criteria:
            user_input = f"Recommend {num_books} books: {criteria}"

elif query_type == "📖 Book Summary":
    with st.form("summary_form"):
        st.write("Get a summary of a specific book")
        book_title = st.text_input(
            "Book Title:",
            placeholder="E.g., Anna Karenina, Pride and Prejudice"
        )
        submit = st.form_submit_button("Get Summary")
        
        if submit and book_title:
            user_input = f"Provide a detailed summary of: {book_title}"

elif query_type == "⚖️ Compare Books":
    with st.form("compare_form"):
        st.write("Compare multiple books")
        book1 = st.text_input("First Book:", placeholder="E.g., Anna Karenina")
        book2 = st.text_input("Second Book:", placeholder="E.g., Pride and Prejudice")
        book3 = st.text_input("Third Book (optional):", placeholder="Leave empty if not needed")
        submit = st.form_submit_button("Compare Books")
        
        if submit and book1 and book2:
            books_list = [book1, book2]
            if book3:
                books_list.append(book3)
            user_input = f"Compare these books: {', '.join(books_list)}"

elif query_type == "🎨 Search by Theme":
    with st.form("theme_form"):
        st.write("Search books by theme or topic")
        theme = st.text_input(
            "Theme or Topic:",
            placeholder="E.g., adventure, magic, technology"
        )
        genre_filter = st.selectbox(
            "Filter by Genre (optional):",
            ["All Genres", "Fiction", "Fantasy", "Sci-Fi", "Mystery", "Romance", 
             "Biography", "History", "Self-Help", "Technical", "Children"]
        )
        submit = st.form_submit_button("Search")
        
        if submit and theme:
            if genre_filter != "All Genres":
                user_input = f"Find books about {theme} in {genre_filter} genre"
            else:
                user_input = f"Find books about {theme}"

# Process user input
if user_input:
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Get response from RAG pipeline
    with st.chat_message("assistant"):
        with st.spinner("🤔 Thinking..."):
            try:
                # Query the RAG pipeline
                result = st.session_state.rag_pipeline.query(user_input)
                
                answer = result["answer"]
                sources = result["sources"]
                retrieved_count = result.get("retrieved_count", 0)
                
                # Display answer
                st.markdown(answer)
                
                # Show retrieval stats
                if retrieved_count > 0:
                    st.caption(f"📚 Retrieved {retrieved_count} relevant books from database")
                
                # Display sources
                if sources:
                    display_source_books(sources)
                else:
                    st.info("💡 No specific source books were used for this response.")
                
                # Add assistant message to chat
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })
                
            except Exception as e:
                error_msg = f"❌ I encountered an error: {str(e)}"
                st.error(error_msg)
                st.error("Please check:")
                st.error("1. Vector store is properly initialized")
                st.error("2. books.json file is properly formatted")
                st.error("3. Groq API key is valid")
                
                # Add error to chat
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg,
                    "sources": []
                })

# Footer
st.divider()
st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>📚 Book Assistant | Powered by RAG, LangChain & Groq</p>
        <p style='font-size: 0.8rem;'>Ask me about book recommendations, summaries, comparisons, and more!</p>
    </div>
""", unsafe_allow_html=True)