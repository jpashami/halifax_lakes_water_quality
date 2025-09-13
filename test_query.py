#!/usr/bin/env python3
"""
Test script to demonstrate the data querying functionality.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_query():
    """Test the query functionality without requiring OpenAI API key."""
    try:
        print("Testing data querying functionality...")
        
        # Import the chatbot (this will fail if no API key, but we can test the query methods)
        from src.chatbot import WaterQualityChatbot
        
        print("✓ Chatbot imported successfully")
        
        # Test the query_data method directly (this doesn't require OpenAI)
        print("\nTesting query_data method...")
        
        # Create a mock chatbot instance for testing
        import pandas as pd
        from src.prep import load_and_prepare
        
        # Load the data
        df, cfg = load_and_prepare()
        print(f"✓ Data loaded: {len(df):,} samples")
        
        # Create a mock chatbot instance
        class MockChatbot:
            def __init__(self):
                self.df = df
                self.cfg = cfg
                self.system_prompt = "Mock prompt"
            
            def query_data(self, query):
                # Import the query method
                from src.chatbot import WaterQualityChatbot
                chatbot = WaterQualityChatbot.__new__(WaterQualityChatbot)
                chatbot.df = self.df
                chatbot.cfg = self.cfg
                return chatbot.query_data(query)
        
        mock_chatbot = MockChatbot()
        
        # Test specific queries
        test_queries = [
            "How many beach closures happened in 2024?",
            "What's the average exceedance rate?",
            "Which beaches have the highest closure rates?",
            "Show me trends over time"
        ]
        
        for query in test_queries:
            print(f"\n--- Testing: '{query}' ---")
            try:
                result = mock_chatbot.query_data(query)
                print(f"✓ Query executed successfully")
                print(f"Summary: {result.get('summary', 'No summary')[:100]}...")
                if result.get('insights'):
                    print(f"Insights: {len(result['insights'])} insights generated")
                if result.get('chart'):
                    print(f"Chart: {result['chart'].get('title', 'Untitled')}")
            except Exception as e:
                print(f"✗ Error: {e}")
        
        print("\n✓ All tests completed!")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_query()
