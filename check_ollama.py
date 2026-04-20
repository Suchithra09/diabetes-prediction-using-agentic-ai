"""
Helper script to check if Ollama is running and the required model is available.
Run this before starting the Streamlit app.
"""

import requests
import subprocess
import sys

def check_ollama_running():
    """Check if Ollama server is running."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def check_model_available():
    """Check if llama3odel is available."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            for model in models:
                if "llama3in model.get("name", ""):
                    return True
        return False
    except requests.exceptions.RequestException:
        return False

def main():
    """Main check function."""
    print("=" * 70)
    print("DIAPREDICT - Ollama System Check")
    print("=" * 70)
    print()
    
    # Check if Ollama is running
    print("🔍 Checking if Ollama is running...")
    if check_ollama_running():
        print("✅ Ollama is running at http://localhost:11434")
    else:
        print("❌ Ollama is NOT running")
        print()
        print("📝 To start Ollama, open a new terminal and run:")
        print("   ollama serve")
        print()
        sys.exit(1)
    
    print()
    
    # Check if model is available
    print("🔍 Checking if llama3odel is available...")
    if check_model_available():
        print("✅ llama3odel is available")
    else:
        print("❌ llama3odel is NOT available")
        print()
        print("📝 To download the model, run:")
        print("   ollama pull llama3
        print()
        sys.exit(1)
    
    print()
    print("=" * 70)
    print("✅ All systems ready! You can now run the Streamlit app:")
    print("   streamlit run app.py")
    print("=" * 70)

if __name__ == "__main__":
    main()
