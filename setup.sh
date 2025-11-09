#!/bin/bash
set -e
echo "Installing system packages (Debian/Ubuntu)..."
sudo apt update
sudo apt install -y python3-pip sqlite3
echo "Installing Python packages..."
pip3 install -r requirements.txt
echo "Starting the Flask app (development server)..."
python3 app.py
