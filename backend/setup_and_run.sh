#!/bin/bash

# ScoutAI Backend Setup and Run Script

set -e  # Exit on error

echo "========================================="
echo "ScoutAI Backend Setup"
echo "========================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Creating from template..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your:"
    echo "   - OPENAI_API_KEY"
    echo "   - DATABASE_URL (if using real database)"
    echo ""
    read -p "Press Enter after editing .env file..."
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Check if sample data exists
if [ ! -f "data_pipeline/sample_premier_league_data.csv" ]; then
    echo "Generating sample data..."
    cd data_pipeline
    python generate_sample_data.py
    cd ..
    echo "✅ Sample data generated"
else
    echo "✅ Sample data already exists"
fi
echo ""

# Ask if user wants to load data
echo "========================================="
echo "Do you want to set up the database?"
echo "========================================="
echo "This will:"
echo "1. Load sample player data (if not already loaded)"
echo "2. Initialize knowledge base with embeddings"
echo ""
read -p "Setup database now? (y/n): " setup_db

if [ "$setup_db" = "y" ] || [ "$setup_db" = "Y" ]; then
    echo ""
    echo "Setting up knowledge base..."
    cd app
    python knowledge_base.py
    cd ..
    echo ""
    echo "✅ Knowledge base initialized"
    echo ""
    echo "Note: To load player data into database, run:"
    echo "  cd data_pipeline/processors"
    echo "  python load_fbref_data.py ../sample_premier_league_data.csv 'Premier League'"
fi

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "To start the API server:"
echo "  source venv/bin/activate  # If not already activated"
echo "  cd app"
echo "  python main.py"
echo ""
echo "Or use uvicorn directly:"
echo "  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "API will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
