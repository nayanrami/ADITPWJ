#!/bin/bash

echo "================================================================================"
echo "🚀 MESA Setup Script"
echo "================================================================================"
echo ""

# Check Python version
echo "📋 Checking Python version..."
python3 --version
if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed!"
    exit 1
fi
echo "✅ Python 3 is available"
echo ""

# Upgrade pip
echo "📦 Upgrading pip..."
python3 -m pip install --upgrade pip --user
echo "✅ Pip upgraded"
echo ""

# Install dependencies
echo "📚 Installing dependencies..."
echo "This may take several minutes..."
echo ""

python3 -m pip install --user numpy==1.24.3
python3 -m pip install --user pandas==2.0.3
python3 -m pip install --user scikit-learn==1.3.0
python3 -m pip install --user networkx==3.1
python3 -m pip install --user optuna==3.3.0
python3 -m pip install --user matplotlib==3.7.2

# TensorFlow (CPU version for compatibility)
echo ""
echo "📦 Installing TensorFlow (this may take a while)..."
python3 -m pip install --user tensorflow-cpu==2.13.0

echo ""
echo "================================================================================"
echo "✅ Setup Complete!"
echo "================================================================================"
echo ""
echo "You can now run:"
echo "  1. Demo (synthetic data):  python3 mesa_demo.py"
echo "  2. Full training:          python3 mesa_complete_production.py"
echo ""
echo "Note: For full training, update the DATA_PATH in mesa_complete_production.py"
echo ""
