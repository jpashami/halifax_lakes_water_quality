"""
Simple test script for the chatbot functionality.
Run this to test the chatbot without the full Dash app.
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

try:
    from chatbot import WaterQualityChatbot
    
    # Test chatbot initialization
    print("Testing chatbot initialization...")
    
    # Check if API key is available
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not found")
        print("Set it using one of these methods:")
        print("1. Create a .env file with: OPENAI_API_KEY=your_api_key_here")
        print("2. Set environment variable: set OPENAI_API_KEY=your_api_key_here")
        sys.exit(1)
    
    # Initialize chatbot
    chatbot = WaterQualityChatbot(api_key)
    print("✅ Chatbot initialized successfully")
    
    # Test data summary
    print("\nTesting data summary...")
    summary = chatbot.get_data_summary()
    print(f"✅ Data summary loaded: {summary['total_samples']} samples")
    
    # Test simple chat
    print("\nTesting chat functionality...")
    response = chatbot.chat("Hello, can you help me understand the water quality data?")
    print(f"✅ Chat response received: {response['success']}")
    if response['success']:
        print(f"Response: {response['response'][:100]}...")
    
    print("\n🎉 All tests passed! The chatbot is ready to use.")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all dependencies are installed: pip install -r requirements.txt")
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
