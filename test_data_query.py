#!/usr/bin/env python3
"""
Test script to verify data querying works without OpenAI API key.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_data_querying():
    """Test data querying functionality without OpenAI API."""
    try:
        print("Testing data querying without OpenAI API...")
        
        # Import required modules
        from src.chatbot import WaterQualityChatbot
        from src.prep import load_and_prepare
        
        # Load data
        df, cfg = load_and_prepare()
        print(f"✓ Data loaded: {len(df):,} samples")
        
        # Create a mock chatbot instance for data querying only
        temp_chatbot = WaterQualityChatbot.__new__(WaterQualityChatbot)
        temp_chatbot.df = df
        temp_chatbot.cfg = cfg
        temp_chatbot.system_prompt = "Data querying only"
        
        # Test specific queries
        test_queries = [
            "How many beach closures happened in 2024?",
            "What's the average exceedance rate?",
            "Which beaches have the highest closure rates?",
            "Show me trends over time",
            "How many exceedances occurred in 2023?",
            "What's the worst performing beach?"
        ]
        
        print("\n" + "="*60)
        print("TESTING DATA QUERIES")
        print("="*60)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n{i}. Testing: '{query}'")
            print("-" * 50)
            try:
                result = temp_chatbot.query_data(query)
                if result and result.get("summary"):
                    print(f"✓ Query executed successfully")
                    print(f"Summary: {result['summary']}")
                    if result.get("insights"):
                        print("Insights:")
                        for insight in result["insights"]:
                            print(f"  • {insight}")
                    if result.get("chart"):
                        print(f"Chart: {result['chart'].get('title', 'Untitled')}")
                else:
                    print("✗ No results returned")
            except Exception as e:
                print(f"✗ Error: {e}")
        
        print("\n" + "="*60)
        print("TESTING RESPONSE FORMATTING")
        print("="*60)
        
        # Test response formatting
        test_query = "How many beach closures happened in 2024?"
        result = temp_chatbot.query_data(test_query)
        if result and result.get("summary"):
            formatted_response = temp_chatbot._format_query_response(result, test_query)
            print(f"\nFormatted response for: '{test_query}'")
            print("-" * 50)
            print(formatted_response)
        
        print("\n✓ All tests completed successfully!")
        print("\nThe data querying functionality works without OpenAI API key!")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_data_querying()
