#!/bin/bash

# Book Assistant Setup Script
# This script sets up the complete environment for the Book Assistant project

echo "================================================"
echo " Book Assistant - Setup Script"
echo "================================================"

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo " Python is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo " Python found: $(python --version)"

# Create virtual environment
echo ""
echo " Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo " Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Upgrade pip
echo "⬆  Upgrading pip..."
python -m pip install --upgrade pip

# Install requirements
echo " Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo " Creating project directories..."
mkdir -p data
mkdir -p vectordb
mkdir -p src
mkdir -p ui

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo " Creating .env file..."
    cat > .env << EOL
# Groq API Configuration
import os
client = Groq(api_key=os.getenv('GROQ_API_KEY'))

# FastAPI Configuration
FASTAPI_HOST=127.0.0.1
FASTAPI_PORT=8000

# Vector Store Configuration
VECTOR_DB_PATH=./vectordb
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Data Configuration
BOOKS_DATA_PATH=./data/books.json
EOL
    echo "  Please edit .env file and add your GROQ_API_KEY"
else
    echo " .env file already exists"
fi

# Check if books.json exists
if [ ! -f data/books.json ]; then
    echo " Warning: data/books.json not found"
    echo "   Please add your books data to data/books.json"
fi

echo ""
echo "================================================"
echo " Setup Complete!"
echo "================================================"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your GROQ_API_KEY"
echo "2. Ensure books.json is in the data/ folder"
echo "3. Run FastAPI: uvicorn src.api:app --reload"
echo "4. Run Streamlit: streamlit run ui/streamlit_app.py"
echo ""
echo "For Windows, activate venv with: venv\\Scripts\\activate"
echo "For Linux/Mac, activate venv with: source venv/bin/activate"
echo ""