#!/bin/bash

# Setup a clean virtual environment
echo "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Flask
echo "Installing dependencies..."
pip install -r requirements.txt

# Provide hint on K6 installation if not present
if ! command -v k6 &> /dev/null; then
    echo ""
    echo "=========================================================="
    echo "WARNING: k6 is not installed or not in your PATH."
    echo "You must install k6 for the load tests to execute."
    echo "Install via Snap: sudo snap install k6"
    echo "Or via apt (Debian/Ubuntu):"
    echo "  sudo gpg -k"
    echo "  sudo gpg --no-default-keyring --keyring /usr/share/keyrings/k6-archive-keyring.gpg --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys C5AD17C747E3415A3642D57D77C6C491D6AC1D69"
    echo "  echo 'deb [signed-by=/usr/share/keyrings/k6-archive-keyring.gpg] https://dl.k6.io/deb stable main' | sudo tee /etc/apt/sources.list.d/k6.list"
    echo "  sudo apt-get update"
    echo "  sudo apt-get install k6"
    echo "=========================================================="
    echo ""
fi

# Run the UI server
echo "Starting K6 Dashboard GUI on http://localhost:5000"
python3 app.py
