#!/bin/bash

# Startup script for Hidden Job Board Scraper

echo "🚀 Starting Hidden Job Board Scraper"
echo "======================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "📝 Creating .env from .env.example..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✅ Created .env file. Please edit it with your API keys."
    fi
fi

# Initialize database
echo "🗄️  Initializing database..."
python -c "from database import init_db; init_db()" 2>/dev/null && echo "✅ Database initialized"

# Ask if user wants to add companies
read -p "📋 Do you want to add companies to scrape? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🏢 Adding companies..."
    python init_companies.py
fi

echo ""
echo "======================================"
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env file with your API keys"
echo "  2. Start the API: python api.py"
echo "  3. Visit: http://localhost:8000/docs"
echo ""
echo "Or run a quick test: python example_usage.py"
echo "======================================"

