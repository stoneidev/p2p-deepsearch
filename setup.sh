#!/bin/bash

# Industry Research Multi-Agent System Setup Script
# This script automates the setup process

set -e

echo "=========================================="
echo "Industry Research Multi-Agent System"
echo "Setup Script"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    echo "Please install Python 3.11 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"

# Check if Python version is 3.11 or higher
REQUIRED_VERSION="3.11"
if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 11) else 1)"; then
    echo -e "${YELLOW}Warning: Python 3.11+ recommended (found $PYTHON_VERSION)${NC}"
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment already exists${NC}"
    read -p "Do you want to recreate it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf venv
        python3 -m venv venv
        echo -e "${GREEN}✓ Virtual environment recreated${NC}"
    fi
else
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✓ pip upgraded${NC}"

# Install dependencies
echo ""
echo "Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${RED}Error: requirements.txt not found${NC}"
    exit 1
fi

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p output
mkdir -p logs
mkdir -p .cache
mkdir -p tests
echo -e "${GREEN}✓ Directories created${NC}"

# Setup .env file
echo ""
echo "Setting up environment variables..."
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}✓ .env file created from .env.example${NC}"
        echo -e "${YELLOW}⚠ Please edit .env file and add your API keys${NC}"
    else
        echo -e "${RED}Error: .env.example not found${NC}"
        exit 1
    fi
else
    echo -e "${YELLOW}.env file already exists${NC}"
fi

# Check API keys
echo ""
echo "Checking API keys..."
source .env 2>/dev/null || true

if [ -z "$ANTHROPIC_API_KEY" ] || [ "$ANTHROPIC_API_KEY" = "your_anthropic_api_key_here" ]; then
    echo -e "${YELLOW}⚠ ANTHROPIC_API_KEY not set${NC}"
    echo "Get your key from: https://console.anthropic.com/"
fi

if [ -z "$TAVILY_API_KEY" ] || [ "$TAVILY_API_KEY" = "your_tavily_api_key_here" ]; then
    echo -e "${YELLOW}⚠ TAVILY_API_KEY not set${NC}"
    echo "Get your key from: https://app.tavily.com/"
fi

# Run tests (optional)
echo ""
read -p "Do you want to run tests? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Running tests..."
    python -m pytest tests/ -v || echo -e "${YELLOW}Some tests failed (this is okay for first setup)${NC}"
fi

# Create .gitignore if it doesn't exist
echo ""
if [ ! -f ".gitignore" ]; then
    echo "Creating .gitignore..."
    cat > .gitignore << EOL
# Environment variables
.env
.env.local

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv

# Output
output/
*.pdf
*.docx
!README.md

# Logs
logs/
*.log

# Cache
.cache/
.pytest_cache/

# IDE
.vscode/
.idea/
*.swp
*.swo
.DS_Store
EOL
    echo -e "${GREEN}✓ .gitignore created${NC}"
fi

# Print success message
echo ""
echo "=========================================="
echo -e "${GREEN}✓ Setup completed successfully!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your API keys"
echo "2. Activate virtual environment: source venv/bin/activate"
echo "3. Run the application: python main.py"
echo ""
echo "Optional:"
echo "- Run tests: pytest tests/"
echo "- Start web interface: python web/app.py"
echo "- View examples: python example_usage.py"
echo ""
echo "Documentation:"
echo "- README.md - Main documentation"
echo "- QUICKSTART.md - Quick start guide"
echo "- OPTIMIZATION.md - Optimization tips"
echo "- COMPARISON.md - Comparison with GPT Researcher"
echo ""
echo "=========================================="