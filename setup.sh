#!/bin/bash
# Setup script for AI_CODING_RATE OData Service

set -e

echo "🚀 Setting up AI_CODING_RATE OData Service..."

# Check Python version
echo "✓ Checking Python..."
python3 --version

# Install pip if not available
if ! command -v pip3 &> /dev/null; then
    echo "Installing pip..."
    curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
    python3 get-pip.py --user
    rm get-pip.py
    export PATH="$HOME/.local/bin:$PATH"
fi

# Create virtual environment
echo "✓ Creating virtual environment..."
python3 -m venv venv || {
    echo "⚠️  venv creation failed, installing globally..."
    python3 -m pip install --user -r requirements.txt
    exit 0
}

# Activate virtual environment
echo "✓ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "✓ Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Copy .env.example to .env and configure your HANA credentials:"
echo "   cp .env.example .env"
echo ""
echo "2. Run tests:"
echo "   source venv/bin/activate  # if using venv"
echo "   pytest"
echo ""
echo "3. Start the service:"
echo "   python app/service.py"
echo ""
