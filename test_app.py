#!/usr/bin/env python3
"""
Simple test script to check if the app can start without errors.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Testing app imports...")
    from app import app, chatbot_available, chatbot, chat_sidebar
    print(f"✓ App imported successfully")
    print(f"✓ Chatbot available: {chatbot_available}")
    print(f"✓ Chatbot instance: {chatbot is not None}")
    print(f"✓ Chat sidebar instance: {chat_sidebar is not None}")
    
    print("\nTesting app layout...")
    layout = app.layout
    print(f"✓ App layout created successfully")
    
    print("\nAll tests passed! The app should run without errors.")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
