#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "=== Automata Simulator setup ==="

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 was not found."
  echo "Install Python 3 with: brew install python"
  read -r -p "Press Enter to close..."
  exit 1
fi

if ! python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"; then
  echo "Python 3.11 or newer is required. Install it with: brew install python"
  read -r -p "Press Enter to close..."
  exit 1
fi

if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew was not found. Install Homebrew, then run: brew install graphviz"
  read -r -p "Press Enter to close..."
  exit 1
fi

if ! command -v dot >/dev/null 2>&1; then
  echo "Installing Graphviz..."
  brew install graphviz
fi

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

source .venv/bin/activate
python -m pip install --upgrade pip

if ! python -c "import streamlit, graphviz" >/dev/null 2>&1; then
  pip install -r requirements.txt
fi

echo "Starting the Automata Simulator..."
streamlit run app.py
