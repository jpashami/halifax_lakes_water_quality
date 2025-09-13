"""
AI Chatbot service for Halifax Lakes Water Quality Dashboard.

This module provides OpenAI integration for chart interpretation and dynamic chart creation.
"""

import os
import logging
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
import plotly.express as px
from openai import OpenAI

# Try to load python-dotenv for .env file support
try:
    from dotenv import load_dotenv
    load_dotenv()  # Load .env file if it exists
except ImportError:
    # python-dotenv not installed, continue without it
    pass

# Configure logging with optional file logging
def setup_logging():
    handlers = [logging.StreamHandler()]
    try:
        handlers.append(logging.FileHandler('chatbot.log'))
    except (OSError, PermissionError):
        # File logging failed (read-only filesystem, etc.)
        pass
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )

setup_logging()
logger = logging.getLogger(__name__)

# Safer relative/absolute imports
try:
    from .prep import load_and_prepare
    from .charts import (
        line_trend,
        bar_exceedance_rate,
        weekly_all_lakes_median,
        bar_closure_counts,
        percent_exceed_by_beach,
        count_days_by_beach
    )
except ImportError:
    from prep import load_and_prepare
    from charts import (
        line_trend,
        bar_exceedance_rate,
        weekly_all_lakes_median,
        bar_closure_counts,
        percent_exceed_by_beach,
        count_days_by_beach
    )


class WaterQualityChatbot:
    """AI chatbot for Halifax Lakes Water Quality data analysis and visualization."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the chatbot with OpenAI API key.
        
        Args:
            api_key: OpenAI API key. If None, will try to get from environment variable OPENAI_API_KEY.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
        
        # Configurable model name
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client = OpenAI(api_key=self.api_key)
        
        # Load and prepare data with robust DATE handling
        self.df, self.cfg = load_and_prepare()
        if 'DATE' in self.df.columns:
            self.df['DATE'] = pd.to_datetime(self.df['DATE'], errors='coerce')
        
        # System prompt for the AI assistant
        self.system_prompt = self._create_system_prompt()
    
    def _n_beaches(self) -> int:
        """Get the number of unique beaches, excluding NaN values."""
        return self.df['BEACH'].dropna().nunique()
    
    def _safe_rate(self, numerator: int, denominator: int) -> float:
        """Calculate percentage rate safely, avoiding division by zero."""
        return (numerator / denominator * 100) if denominator > 0 else 0.0
    
    def _create_system_prompt(self) -> str:
        """Create the system prompt for the AI assistant."""
        return f"""You are an AI assistant specialized in analyzing Halifax Lakes Water Quality data. 

DATASET CONTEXT:
- Dataset contains beach water quality measurements with Enterococci levels (CFU/100mL)
- Key columns: BEACH, DATE, REPORT_VALUE_NUM, GEOMETRIC_MEAN_VALUE_NUM, SINGLE_EXCEED, GM_EXCEED, CLOSED, SAFE_DAY
- Regulatory thresholds: Single sample > 70 CFU/100mL, Geometric mean > 35 CFU/100mL
- Available beaches: {sorted(self.df['BEACH'].dropna().unique().tolist())}
- Date range: {self.df['DATE'].min()} to {self.df['DATE'].max()}
- Total samples: {len(self.df)}
- Total beaches: {self._n_beaches()}

AVAILABLE CHART FUNCTIONS:
1. line_trend(df, y_col, color) - Time series line chart
2. bar_exceedance_rate(df, group_cols, flag_col) - Bar chart of exceedance rates
3. weekly_all_lakes_median(df, threshold) - Weekly median across all lakes
4. bar_closure_counts(df, group_cols) - Bar chart of closure counts
5. percent_exceed_by_beach(df, flag_col) - Percent exceedance by beach
6. count_days_by_beach(df, day_flag_col) - Count days by beach

DATA QUERYING CAPABILITIES:
The system automatically executes data queries based on user questions. When users ask specific questions like:
- "How many beach closures happened in 2024?"
- "What's the average exceedance rate?"
- "Which beaches have the highest closure rates?"

The system will:
1. Execute the appropriate data query on the actual dataset
2. Return accurate numerical results and statistics
3. Generate relevant charts when appropriate
4. Provide detailed insights based on the actual data

YOUR CAPABILITIES:
1. EXECUTE DATA QUERIES: Direct access to the dataset for accurate answers
2. INTERPRET EXISTING CHARTS: Explain what charts show, identify patterns, trends, and insights
3. CREATE NEW CHARTS: Generate visualizations based on user requests using available functions
4. ANSWER QUESTIONS: Provide insights about water quality, compliance, trends, and beach safety
5. DATA ANALYSIS: Help users understand the data structure and available metrics

RESPONSE FORMAT:
- For chart interpretation: Provide clear, non-technical explanations
- For chart creation: Return JSON with chart_type, parameters, and description
- For questions: Give concise, accurate answers based on the data
- Always be helpful and educational about water quality science

Remember: You're helping users understand water quality data to make informed decisions about beach safety."""

    def chat(self, user_message: str, conversation_history: List[Dict[str, str]] = None, chart_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a user message and return AI response with optional chart generation.
        
        Args:
            user_message: User's input message
            conversation_history: Previous conversation messages for context
            chart_context: Dictionary containing current chart context information
            
        Returns:
            Dict containing response text, chart data (if applicable), and metadata
        """
        logger.info(f"Processing chat message: {user_message[:100]}...")
        
        if conversation_history is None:
            conversation_history = []
        
        # First, try to query the data directly
        logger.info("Executing data query...")
        query_result = self.query_data(user_message)
        logger.info(f"Query result: {query_result.get('summary', 'No summary')[:100]}...")
        
        # Create a comprehensive response based on the query results
        if query_result and query_result.get("summary"):
            # Use the query results as the primary response
            ai_response = self._format_query_response(query_result, user_message)
            chart_data = query_result.get("chart")
            suggested_questions = self._generate_suggested_questions(query_result, user_message)
        else:
            # Fallback to OpenAI if no specific query was executed
            ai_response = self._get_openai_response(user_message, conversation_history, chart_context, query_result)
            chart_data = None
            suggested_questions = []
        
        logger.info("Chat processing completed successfully")
        return {
            "response": ai_response,
            "chart_data": chart_data,
            "suggested_questions": suggested_questions,
            "query_result": query_result,
            "success": True
        }
    
    def _format_query_response(self, query_result: Dict[str, Any], user_message: str) -> str:
        """Format the query results into a natural language response."""
        response_parts = []
        
        # Start with the summary
        if query_result.get("summary"):
            response_parts.append(query_result["summary"])
        
        # Add insights if available
        if query_result.get("insights"):
            response_parts.append("\n**Key Insights:**")
            for insight in query_result["insights"]:
                response_parts.append(f"• {insight}")
        
        # Add data details if available
        if query_result.get("data"):
            data = query_result["data"]
            if isinstance(data, dict):
                response_parts.append("\n**Data Details:**")
                for key, value in data.items():
                    if isinstance(value, (int, float)):
                        if key.endswith("_rate") or key.endswith("_percentage"):
                            response_parts.append(f"• {key.replace('_', ' ').title()}: {value:.1f}%")
                        else:
                            response_parts.append(f"• {key.replace('_', ' ').title()}: {value:,}")
                    elif isinstance(value, str):
                        response_parts.append(f"• {key.replace('_', ' ').title()}: {value}")
        
        # Add chart information if available
        if query_result.get("chart"):
            chart = query_result["chart"]
            response_parts.append(f"\n📊 **Chart Generated:** {chart.get('title', 'Data Visualization')}")
            if chart.get("description"):
                response_parts.append(f"*{chart['description']}*")
        
        return "\n".join(response_parts)
    
    def _generate_suggested_questions(self, query_result: Dict[str, Any], user_message: str) -> List[str]:
        """Generate relevant follow-up questions based on the query result.
        
        Args:
            query_result: The result of the data query
            user_message: The original user message
            
        Returns:
            List of suggested follow-up questions
        """
        suggestions = []
        query_lower = user_message.lower()
        
        # Get context from query result
        data = query_result.get("data", {})
        year = data.get("year", "all years")
        beach = data.get("beach", None)
        
        # Generate contextual suggestions
        if "closure" in query_lower or "closed" in query_lower:
            if year != "all years":
                suggestions.extend([
                    f"Which beaches had the most closures in {year}?",
                    f"What was the closure rate for {year}?",
                    f"Compare closures in {year} vs other years",
                    f"Show me closure trends over time",
                    f"What caused the most closures in {year}?"
                ])
            else:
                suggestions.extend([
                    "Which year had the most closures?",
                    "What's the average closure rate?",
                    "Show me closure trends by beach",
                    "Which beaches are most prone to closures?",
                    "Compare closure rates across years"
                ])
        
        elif "exceedance" in query_lower or "exceed" in query_lower:
            if year != "all years":
                suggestions.extend([
                    f"Which beaches had the highest exceedance rates in {year}?",
                    f"What was the average exceedance rate in {year}?",
                    f"Compare exceedances in {year} vs other years",
                    f"Show me exceedance trends over time",
                    f"What's the worst month for exceedances in {year}?"
                ])
            else:
                suggestions.extend([
                    "Which year had the most exceedances?",
                    "What's the average exceedance rate?",
                    "Show me exceedance trends by beach",
                    "Which beaches have the highest exceedance rates?",
                    "Compare exceedance rates across years"
                ])
        
        elif "beach" in query_lower and beach:
            suggestions.extend([
                f"How many closures did {beach} have in 2024?",
                f"What's the exceedance rate for {beach}?",
                f"Show me trends for {beach} over time",
                f"Compare {beach} to other beaches",
                f"What's the worst month for {beach}?"
            ])
        
        elif "trend" in query_lower or "over time" in query_lower:
            suggestions.extend([
                "Which beaches are improving?",
                "Which beaches are getting worse?",
                "What's the best performing beach?",
                "What's the worst performing beach?",
                "Show me seasonal patterns"
            ])
        
        else:
            # General suggestions
            suggestions.extend([
                "Which beach has the highest exceedance rate?",
                "How many closures happened this year?",
                "Show me trends over time",
                "What's the worst performing beach?",
                "Compare beaches by safety"
            ])
        
        return suggestions[:5]  # Return only 5 suggestions
    
    def _get_openai_response(self, user_message: str, conversation_history: List[Dict[str, str]], chart_context: Dict[str, Any], query_result: Dict[str, Any]) -> str:
        """Get response from OpenAI as fallback."""
        # Enhance system prompt with chart context if available
        system_prompt = self.system_prompt
        if chart_context:
            logger.info(f"Adding chart context: {chart_context.get('chart_type', 'Unknown type')}")
            system_prompt += self._create_contextual_system_prompt(chart_context)
        
        # Add query results to the system prompt
        if query_result and query_result.get("summary"):
            system_prompt += f"\n\nDATA QUERY RESULTS:\n{query_result['summary']}\n"
            if query_result.get("insights"):
                system_prompt += f"Key insights: {'; '.join(query_result['insights'])}\n"
        
        # Prepare messages for OpenAI
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_message})
        
        try:
            logger.info("Sending request to OpenAI...")
            # Get AI response
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
            
            ai_response = response.choices[0].message.content
            logger.info(f"Received AI response: {ai_response[:100]}...")
            return ai_response
            
        except Exception as e:
            logger.error(f"Error in OpenAI processing: {str(e)}")
            return f"I apologize, but I encountered an error: {str(e)}"
    
    def _extract_chart_request(self, ai_response: str, user_message: str) -> Optional[Dict[str, Any]]:
        """Extract chart creation request from AI response.
        
        Args:
            ai_response: AI's response text
            user_message: Original user message
            
        Returns:
            Dict with chart data if chart should be created, None otherwise
        """
        # Look for chart creation keywords in the response
        chart_keywords = [
            "create a chart", "generate a chart", "show a chart", "visualize",
            "plot", "graph", "bar chart", "line chart", "time series"
        ]
        
        if not any(keyword in ai_response.lower() for keyword in chart_keywords):
            return None
        
        # Try to create a chart based on the user's request
        try:
            chart_data = self._create_chart_from_request(user_message)
            return chart_data
        except Exception as e:
            print(f"Error creating chart: {e}")
            return None
    
    def _create_chart_from_request(self, user_message: str) -> Optional[Dict[str, Any]]:
        """Create a chart based on user request.
        
        Args:
            user_message: User's chart request
            
        Returns:
            Dict with chart configuration and data
        """
        message_lower = user_message.lower()
        
        # Time series requests
        if any(word in message_lower for word in ["trend", "time series", "over time", "timeline"]):
            if "all lakes" in message_lower or "all beaches" in message_lower:
                fig = weekly_all_lakes_median(self.df, threshold=70.0)
                return {
                    "type": "line",
                    "figure": fig,
                    "title": "Weekly Median Enterococci Levels - All Lakes",
                    "description": "Shows weekly median Enterococci levels across all Halifax lakes with regulatory threshold line at 70 CFU/100mL."
                }
            else:
                # Default to first beach for time series
                beaches = sorted(self.df['BEACH'].dropna().unique().tolist())
                if beaches:
                    beach_df = self.df[self.df['BEACH'] == beaches[0]]
                    fig = line_trend(beach_df)
                    return {
                        "type": "line",
                        "figure": fig,
                        "title": f"Enterococci Levels - {beaches[0]}",
                        "description": f"Time series of Enterococci levels for {beaches[0]} beach."
                    }
        
        # Exceedance rate requests
        elif any(word in message_lower for word in ["exceedance", "exceed", "compliance", "violation"]):
            if "single" in message_lower:
                fig = percent_exceed_by_beach(self.df, "SINGLE_EXCEED")
                return {
                    "type": "bar",
                    "figure": fig,
                    "title": "Single Sample Exceedance Rates by Beach",
                    "description": "Percentage of samples exceeding the 70 CFU/100mL threshold by beach."
                }
            elif "geometric" in message_lower or "gm" in message_lower:
                fig = percent_exceed_by_beach(self.df, "GM_EXCEED")
                return {
                    "type": "bar",
                    "figure": fig,
                    "title": "Geometric Mean Exceedance Rates by Beach",
                    "description": "Percentage of samples exceeding the 35 CFU/100mL geometric mean threshold by beach."
                }
            else:
                # Default to single sample exceedance
                fig = percent_exceed_by_beach(self.df, "SINGLE_EXCEED")
                return {
                    "type": "bar",
                    "figure": fig,
                    "title": "Single Sample Exceedance Rates by Beach",
                    "description": "Percentage of samples exceeding the 70 CFU/100mL threshold by beach."
                }
        
        # Closure requests
        elif any(word in message_lower for word in ["closure", "closed", "shutdown"]):
            fig = count_days_by_beach(self.df, "CLOSED")
            return {
                "type": "bar",
                "figure": fig,
                "title": "Days with Beach Closures by Beach",
                "description": "Number of days each beach was closed due to water quality issues."
            }
        
        # Safe days requests
        elif any(word in message_lower for word in ["safe", "safety", "swimming"]):
            fig = count_days_by_beach(self.df, "SAFE_DAY")
            return {
                "type": "bar",
                "figure": fig,
                "title": "Safe Swimming Days by Beach",
                "description": "Number of days each beach was safe for swimming (not closed and below threshold)."
            }
        
        # Default: show overview chart
        else:
            fig = weekly_all_lakes_median(self.df, threshold=70.0)
            return {
                "type": "line",
                "figure": fig,
                "title": "Weekly Median Enterococci Levels - All Lakes",
                "description": "Overview of water quality trends across all Halifax lakes."
            }
    
    def query_data(self, query: str) -> Dict[str, Any]:
        """Query the dataset based on natural language and return results with optional visualization.
        
        Args:
            query: Natural language query about the data
            
        Returns:
            Dict containing query results, summary, and optional chart
        """
        logger.info(f"Executing data query: {query}")
        query_lower = query.lower()
        
        # Initialize result structure
        result = {
            "query": query,
            "summary": "",
            "data": {},
            "chart": None,
            "insights": []
        }
        
        try:
            # Specific count queries with beach names (most specific)
            # Only match if there's a specific beach name mentioned, not just the word "beach"
            beaches = sorted(self.df['BEACH'].dropna().unique().tolist())
            specific_beach_mentioned = any(beach.lower() in query_lower for beach in beaches)
            
            if (any(word in query_lower for word in ["closure", "closed", "exceedance", "exceed", "exceeded", "exceeding", "closures", "exceedances"]) and 
                specific_beach_mentioned):
                logger.info(f"Detected specific beach count query: {query_lower}")
                result.update(self._query_beach_data(query_lower))
            
            # General count queries (closures, exceedances, etc.)
            elif any(word in query_lower for word in ["closure", "closed", "exceedance", "exceed", "exceeded", "exceeding", "closures", "exceedances"]):
                logger.info(f"Detected specific count query: {query_lower}")
                result.update(self._query_specific_counts(query_lower))
            
            # Beach-specific queries (general beach analysis)
            elif any(word in query_lower for word in ["beach", "beaches"]):
                logger.info("Detected beach-specific query")
                result.update(self._query_beach_data(query_lower))
            
            # Year-specific queries
            elif any(word in query_lower for word in ["year", "years", "2020", "2021", "2022", "2023", "2024"]):
                logger.info("Detected year-specific query")
                result.update(self._query_year_data(query_lower))
            
            # Seasonal queries
            elif any(word in query_lower for word in ["season", "summer", "winter", "spring", "fall", "month"]):
                logger.info("Detected seasonal query")
                result.update(self._query_seasonal_data(query_lower))
            
            # Comparison queries
            elif any(word in query_lower for word in ["compare", "comparison", "versus", "vs", "better", "worse"]):
                logger.info("Detected comparison query")
                result.update(self._query_comparison_data(query_lower))
            
            # Statistical queries
            elif any(word in query_lower for word in ["average", "mean", "median", "highest", "lowest", "worst", "best"]):
                logger.info("Detected statistical query")
                result.update(self._query_statistical_data(query_lower))
            
            # Trend analysis
            elif any(word in query_lower for word in ["trend", "improving", "getting worse", "over time"]):
                logger.info("Detected trend analysis query")
                result.update(self._query_trend_data(query_lower))
            
            # Default: general overview
            else:
                logger.info("Using general overview query")
                result.update(self._query_general_data(query_lower))
                
        except Exception as e:
            logger.error(f"Error in data query: {str(e)}")
            result["summary"] = f"Error processing query: {str(e)}"
            result["insights"] = ["Unable to process the query due to an error."]
        
        logger.info(f"Query completed. Summary: {result.get('summary', 'No summary')[:100]}...")
        return result
    
    def _query_specific_counts(self, query: str) -> Dict[str, Any]:
        """Query specific counts like closures, exceedances, etc."""
        # Extract year if mentioned
        mentioned_year = None
        for year in ["2020", "2021", "2022", "2023", "2024"]:
            if year in query:
                mentioned_year = int(year)
                break
        
        # Filter data by year if specified
        if mentioned_year:
            df_filtered = self.df[self.df['YEAR'] == mentioned_year]
            year_text = str(mentioned_year)
        else:
            df_filtered = self.df
            year_text = "all years"
        
        # Check for closure queries
        if any(word in query for word in ["closure", "closed", "closures"]):
            total_closures = df_filtered['CLOSED'].sum()
            unique_closure_days = len(df_filtered[df_filtered['CLOSED'] == 1]['DATE'].unique())
            
            # Get closure breakdown by beach
            beach_closures = df_filtered[df_filtered['CLOSED'] == 1].groupby('BEACH').size().sort_values(ascending=False)
            
            # Create chart
            fig = count_days_by_beach(df_filtered, "CLOSED")
            
            return {
                "summary": f"In {year_text}, there were {total_closures:,} total beach closure events across {len(beach_closures)} beaches, occurring on {unique_closure_days} unique days.",
                "data": {
                    "total_closures": total_closures,
                    "unique_closure_days": unique_closure_days,
                    "beaches_with_closures": len(beach_closures),
                    "year": year_text,
                    "top_beach_closures": beach_closures.head(5).to_dict()
                },
                "chart": {
                    "type": "bar",
                    "figure": fig,
                    "title": f"Beach Closures by Beach - {year_text.title()}",
                    "description": f"Number of closure events by beach in {year_text}."
                },
                "insights": [
                    f"Total closure events in {year_text}: {total_closures:,}",
                    f"Unique days with closures: {unique_closure_days}",
                    f"Beaches affected: {len(beach_closures)} out of {self._n_beaches()} total beaches",
                    f"Most affected beach: {beach_closures.index[0]} with {beach_closures.iloc[0]} closures" if len(beach_closures) > 0 else "No closures recorded"
                ]
            }
        
        # Check for exceedance queries
        elif any(word in query for word in ["exceedance", "exceed", "exceedances"]):
            total_exceedances = df_filtered['SINGLE_EXCEED'].sum()
            unique_exceedance_days = len(df_filtered[df_filtered['SINGLE_EXCEED'] == 1]['DATE'].unique())
            
            # Get exceedance breakdown by beach
            beach_exceedances = df_filtered[df_filtered['SINGLE_EXCEED'] == 1].groupby('BEACH').size().sort_values(ascending=False)
            
            # Create chart
            fig = percent_exceed_by_beach(df_filtered, "SINGLE_EXCEED")
            
            return {
                "summary": f"In {year_text}, there were {total_exceedances:,} total exceedance events (samples > 70 CFU/100mL) across {len(beach_exceedances)} beaches, occurring on {unique_exceedance_days} unique days.",
                "data": {
                    "total_exceedances": total_exceedances,
                    "unique_exceedance_days": unique_exceedance_days,
                    "beaches_with_exceedances": len(beach_exceedances),
                    "year": year_text,
                    "top_beach_exceedances": beach_exceedances.head(5).to_dict()
                },
                "chart": {
                    "type": "bar",
                    "figure": fig,
                    "title": f"Exceedance Rates by Beach - {year_text.title()}",
                    "description": f"Percentage of samples exceeding 70 CFU/100mL threshold by beach in {year_text}."
                },
                "insights": [
                    f"Total exceedance events in {year_text}: {total_exceedances:,}",
                    f"Unique days with exceedances: {unique_exceedance_days}",
                    f"Beaches with exceedances: {len(beach_exceedances)} out of {self._n_beaches()} total beaches",
                    f"Highest exceedance rate: {beach_exceedances.index[0]} with {beach_exceedances.iloc[0]} exceedances" if len(beach_exceedances) > 0 else "No exceedances recorded"
                ]
            }
        
        # Default count query
        else:
            total_samples = len(df_filtered)
            total_closures = df_filtered['CLOSED'].sum()
            total_exceedances = df_filtered['SINGLE_EXCEED'].sum()
            
            return {
                "summary": f"In {year_text}, there were {total_samples:,} total samples, {total_closures:,} closure events, and {total_exceedances:,} exceedance events.",
                "data": {
                    "total_samples": total_samples,
                    "total_closures": total_closures,
                    "total_exceedances": total_exceedances,
                    "year": year_text
                },
                "chart": None,
                "insights": [
                    f"Total samples in {year_text}: {total_samples:,}",
                    f"Closure events: {total_closures:,}",
                    f"Exceedance events: {total_exceedances:,}",
                    f"Closure rate: {(total_closures/total_samples*100):.1f}%" if total_samples > 0 else "No data available"
                ]
            }
    
    def _query_beach_data(self, query: str) -> Dict[str, Any]:
        """Query beach-specific data."""
        beaches = sorted(self.df['BEACH'].dropna().unique().tolist())
        
        # Extract specific beach if mentioned (flexible matching)
        mentioned_beach = None
        for beach in beaches:
            beach_lower = beach.lower()
            # Check for exact match or partial match
            if (beach_lower in query or 
                any(word in beach_lower for word in query.split() if len(word) > 3)):
                mentioned_beach = beach
                break
        
        # Extract year if mentioned
        mentioned_year = None
        for year in ["2020", "2021", "2022", "2023", "2024"]:
            if year in query:
                mentioned_year = int(year)
                break
        
        if mentioned_beach:
            # Filter by year if specified
            if mentioned_year:
                beach_df = self.df[(self.df['BEACH'] == mentioned_beach) & (self.df['YEAR'] == mentioned_year)]
                year_text = f" in {mentioned_year}"
            else:
                beach_df = self.df[self.df['BEACH'] == mentioned_beach]
                year_text = ""
            
            sample_count = len(beach_df)
            
            # Handle specific query types
            if any(word in query for word in ["exceedance", "exceed", "exceeded", "exceeding"]):
                # Specific exceedance query
                total_exceedances = beach_df['SINGLE_EXCEED'].sum()
                unique_exceedance_days = len(beach_df[beach_df['SINGLE_EXCEED'] == 1]['DATE'].unique())
                
                # Create chart
                fig = percent_exceed_by_beach(beach_df, "SINGLE_EXCEED")
                
                return {
                    "summary": f"For {mentioned_beach}{year_text}: {total_exceedances} total exceedance events (samples > 70 CFU/100mL) occurring on {unique_exceedance_days} unique days.",
                    "data": {
                        "beach": mentioned_beach,
                        "year": mentioned_year,
                        "total_exceedances": total_exceedances,
                        "unique_exceedance_days": unique_exceedance_days,
                        "samples": sample_count
                    },
                    "chart": {
                        "type": "bar",
                        "figure": fig,
                        "title": f"Exceedance Rate - {mentioned_beach}{year_text.title()}",
                        "description": f"Percentage of samples exceeding 70 CFU/100mL threshold for {mentioned_beach}{year_text}."
                    },
                    "insights": [
                        f"Total exceedance events: {total_exceedances}",
                        f"Unique days with exceedances: {unique_exceedance_days}",
                        f"Total samples analyzed: {sample_count}",
                        f"Exceedance rate: {self._safe_rate(total_exceedances, sample_count):.1f}%"
                    ]
                }
            
            elif any(word in query for word in ["closure", "closed"]):
                # Specific closure query
                total_closures = beach_df['CLOSED'].sum()
                unique_closure_days = len(beach_df[beach_df['CLOSED'] == 1]['DATE'].unique())
                
                # Create chart
                fig = count_days_by_beach(beach_df, "CLOSED")
                
                return {
                    "summary": f"For {mentioned_beach}{year_text}: {total_closures} total closure events occurring on {unique_closure_days} unique days.",
                    "data": {
                        "beach": mentioned_beach,
                        "year": mentioned_year,
                        "total_closures": total_closures,
                        "unique_closure_days": unique_closure_days,
                        "samples": sample_count
                    },
                    "chart": {
                        "type": "bar",
                        "figure": fig,
                        "title": f"Closure Events - {mentioned_beach}{year_text.title()}",
                        "description": f"Number of closure events for {mentioned_beach}{year_text}."
                    },
                    "insights": [
                        f"Total closure events: {total_closures}",
                        f"Unique days with closures: {unique_closure_days}",
                        f"Total samples analyzed: {sample_count}",
                        f"Closure rate: {self._safe_rate(total_closures, sample_count):.1f}%"
                    ]
                }
            
            else:
                # General beach analysis
                exceedance_rate = self._safe_rate(beach_df['SINGLE_EXCEED'].sum(), sample_count)
                closure_days = beach_df['CLOSED'].sum()
                safe_days = beach_df['SAFE_DAY'].sum()
                
                # Create chart
                fig = line_trend(beach_df)
                
                return {
                    "summary": f"Analysis for {mentioned_beach}{year_text}: {sample_count:,} samples, {exceedance_rate:.1f}% exceedance rate, {closure_days} closure days, {safe_days} safe days.",
                    "data": {
                        "beach": mentioned_beach,
                        "year": mentioned_year,
                        "samples": sample_count,
                        "exceedance_rate": exceedance_rate,
                        "closure_days": closure_days,
                        "safe_days": safe_days
                    },
                    "chart": {
                        "type": "line",
                        "figure": fig,
                        "title": f"Enterococci Levels - {mentioned_beach}{year_text.title()}",
                        "description": f"Time series of Enterococci levels for {mentioned_beach}{year_text}."
                    },
                    "insights": [
                        f"{mentioned_beach} has {'high' if exceedance_rate > 20 else 'moderate' if exceedance_rate > 10 else 'low'} exceedance rate",
                        f"Beach was closed {closure_days} days due to water quality issues",
                        f"Safe swimming days: {safe_days} out of {sample_count} total samples"
                    ]
                }
        else:
            # All beaches analysis
            beach_stats = []
            for beach in beaches:
                beach_df = self.df[self.df['BEACH'] == beach]
                sample_count = len(beach_df)
                exceedance_rate = self._safe_rate(beach_df['SINGLE_EXCEED'].sum(), sample_count)
                beach_stats.append({
                    "beach": beach,
                    "samples": sample_count,
                    "exceedance_rate": exceedance_rate
                })
            
            # Sort by exceedance rate
            beach_stats.sort(key=lambda x: x['exceedance_rate'], reverse=True)
            
            # Create chart
            fig = percent_exceed_by_beach(self.df, "SINGLE_EXCEED")
            
            return {
                "summary": f"Analysis of all {len(beaches)} beaches. Top riskiest: {beach_stats[0]['beach']} ({beach_stats[0]['exceedance_rate']:.1f}% exceedance).",
                "data": {"beach_stats": beach_stats},
                "chart": {
                    "type": "bar",
                    "figure": fig,
                    "title": "Exceedance Rates by Beach",
                    "description": "Percentage of samples exceeding 70 CFU/100mL threshold by beach."
                },
                "insights": [
                    f"Highest risk beach: {beach_stats[0]['beach']} ({beach_stats[0]['exceedance_rate']:.1f}% exceedance)",
                    f"Lowest risk beach: {beach_stats[-1]['beach']} ({beach_stats[-1]['exceedance_rate']:.1f}% exceedance)",
                    f"Average exceedance rate across all beaches: {sum(b['exceedance_rate'] for b in beach_stats) / len(beach_stats):.1f}%"
                ]
            }
    
    def _query_year_data(self, query: str) -> Dict[str, Any]:
        """Query year-specific data."""
        years = sorted(self.df['YEAR'].dropna().unique().tolist())
        
        # Extract specific year if mentioned
        mentioned_year = None
        for year in years:
            if str(year) in query:
                mentioned_year = year
                break
        
        if mentioned_year:
            year_df = self.df[self.df['YEAR'] == mentioned_year]
            sample_count = len(year_df)
            exceedance_rate = self._safe_rate(year_df['SINGLE_EXCEED'].sum(), sample_count)
            closure_days = year_df['CLOSED'].sum()
            
            # Create chart
            fig = percent_exceed_by_beach(year_df, "SINGLE_EXCEED")
            
            return {
                "summary": f"Analysis for {mentioned_year}: {sample_count:,} samples, {exceedance_rate:.1f}% exceedance rate, {closure_days} closure days.",
                "data": {
                    "year": mentioned_year,
                    "samples": sample_count,
                    "exceedance_rate": exceedance_rate,
                    "closure_days": closure_days
                },
                "chart": {
                    "type": "bar",
                    "figure": fig,
                    "title": f"Exceedance Rates by Beach - {mentioned_year}",
                    "description": f"Percentage of samples exceeding 70 CFU/100mL threshold by beach in {mentioned_year}."
                },
                "insights": [
                    f"{mentioned_year} had {'high' if exceedance_rate > 20 else 'moderate' if exceedance_rate > 10 else 'low'} overall exceedance rate",
                    f"Total closure days in {mentioned_year}: {closure_days}",
                    f"Average samples per beach: {sample_count / self._n_beaches():.0f}"
                ]
            }
        else:
            # Year-over-year comparison
            year_stats = []
            for year in years:
                year_df = self.df[self.df['YEAR'] == year]
                sample_count = len(year_df)
                exceedance_rate = self._safe_rate(year_df['SINGLE_EXCEED'].sum(), sample_count)
                year_stats.append({
                    "year": year,
                    "samples": sample_count,
                    "exceedance_rate": exceedance_rate
                })
            
            # Create chart
            fig = px.bar(
                pd.DataFrame(year_stats),
                x="year",
                y="exceedance_rate",
                title="Exceedance Rate by Year",
                labels={"exceedance_rate": "Exceedance Rate (%)", "year": "Year"}
            )
            fig.add_hline(y=10, line_dash="dash", line_color="red", annotation_text="10% threshold")
            
            return {
                "summary": f"Year-over-year analysis: {year_stats[0]['year']} had {year_stats[0]['exceedance_rate']:.1f}% exceedance rate.",
                "data": {"year_stats": year_stats},
                "chart": {
                    "type": "bar",
                    "figure": fig,
                    "title": "Exceedance Rate by Year",
                    "description": "Percentage of samples exceeding 70 CFU/100mL threshold by year."
                },
                "insights": [
                    f"Best year: {min(year_stats, key=lambda x: x['exceedance_rate'])['year']} ({min(year_stats, key=lambda x: x['exceedance_rate'])['exceedance_rate']:.1f}% exceedance)",
                    f"Worst year: {max(year_stats, key=lambda x: x['exceedance_rate'])['year']} ({max(year_stats, key=lambda x: x['exceedance_rate'])['exceedance_rate']:.1f}% exceedance)",
                    f"Trend: {'Improving' if year_stats[-1]['exceedance_rate'] < year_stats[0]['exceedance_rate'] else 'Worsening'} over time"
                ]
            }
    
    def _query_seasonal_data(self, query: str) -> Dict[str, Any]:
        """Query seasonal data."""
        # Add month names to query analysis
        month_names = ["january", "february", "march", "april", "may", "june", 
                      "july", "august", "september", "october", "november", "december"]
        
        mentioned_month = None
        for i, month in enumerate(month_names, 1):
            if month in query:
                mentioned_month = i
                break
        
        if mentioned_month:
            month_df = self.df[self.df['MONTH'] == mentioned_month]
            sample_count = len(month_df)
            exceedance_rate = self._safe_rate(month_df['SINGLE_EXCEED'].sum(), sample_count)
            
            return {
                "summary": f"Analysis for {month_names[mentioned_month-1].title()}: {sample_count:,} samples, {exceedance_rate:.1f}% exceedance rate.",
                "data": {
                    "month": mentioned_month,
                    "month_name": month_names[mentioned_month-1].title(),
                    "samples": sample_count,
                    "exceedance_rate": exceedance_rate
                },
                "chart": None,
                "insights": [
                    f"{month_names[mentioned_month-1].title()} has {'high' if exceedance_rate > 20 else 'moderate' if exceedance_rate > 10 else 'low'} exceedance rate",
                    f"Sample count in {month_names[mentioned_month-1].title()}: {sample_count:,}"
                ]
            }
        else:
            # Seasonal analysis (swim vs off-season)
            swim_season = self.df[self.df['SEASON'] == 'Swim']
            off_season = self.df[self.df['SEASON'] == 'Off']
            
            swim_exceedance = self._safe_rate(swim_season['SINGLE_EXCEED'].sum(), len(swim_season))
            off_exceedance = self._safe_rate(off_season['SINGLE_EXCEED'].sum(), len(off_season))
            
            # Create chart
            fig = px.bar(
                x=['Swim Season', 'Off Season'],
                y=[swim_exceedance, off_exceedance],
                title="Exceedance Rate by Season",
                labels={"y": "Exceedance Rate (%)", "x": "Season"}
            )
            fig.add_hline(y=10, line_dash="dash", line_color="red", annotation_text="10% threshold")
            
            return {
                "summary": f"Seasonal analysis: Swim season has {swim_exceedance:.1f}% exceedance rate, Off season has {off_exceedance:.1f}%.",
                "data": {
                    "swim_season": {"samples": len(swim_season), "exceedance_rate": swim_exceedance},
                    "off_season": {"samples": len(off_season), "exceedance_rate": off_exceedance}
                },
                "chart": {
                    "type": "bar",
                    "figure": fig,
                    "title": "Exceedance Rate by Season",
                    "description": "Comparison of exceedance rates between swim season and off season."
                },
                "insights": [
                    f"Swim season is {'worse' if swim_exceedance > off_exceedance else 'better'} than off season",
                    f"Swim season samples: {len(swim_season):,}, Off season samples: {len(off_season):,}",
                    f"Seasonal difference: {abs(swim_exceedance - off_exceedance):.1f} percentage points"
                ]
            }
    
    def _query_comparison_data(self, query: str) -> Dict[str, Any]:
        """Query comparison data between beaches or time periods."""
        beaches = sorted(self.df['BEACH'].dropna().unique().tolist())
        
        # Find mentioned beaches
        mentioned_beaches = []
        for beach in beaches:
            if beach.lower() in query:
                mentioned_beaches.append(beach)
        
        if len(mentioned_beaches) >= 2:
            # Compare specific beaches
            comparison_data = []
            for beach in mentioned_beaches:
                beach_df = self.df[self.df['BEACH'] == beach]
                sample_count = len(beach_df)
                exceedance_rate = self._safe_rate(beach_df['SINGLE_EXCEED'].sum(), sample_count)
                comparison_data.append({
                    "beach": beach,
                    "samples": sample_count,
                    "exceedance_rate": exceedance_rate
                })
            
            # Create comparison chart
            fig = px.bar(
                pd.DataFrame(comparison_data),
                x="beach",
                y="exceedance_rate",
                title=f"Comparison: {', '.join(mentioned_beaches)}",
                labels={"exceedance_rate": "Exceedance Rate (%)", "beach": "Beach"}
            )
            
            best_beach = min(comparison_data, key=lambda x: x['exceedance_rate'])
            worst_beach = max(comparison_data, key=lambda x: x['exceedance_rate'])
            
            return {
                "summary": f"Comparison of {len(mentioned_beaches)} beaches: {best_beach['beach']} is best ({best_beach['exceedance_rate']:.1f}%), {worst_beach['beach']} is worst ({worst_beach['exceedance_rate']:.1f}%).",
                "data": {"comparison_data": comparison_data},
                "chart": {
                    "type": "bar",
                    "figure": fig,
                    "title": f"Beach Comparison: {', '.join(mentioned_beaches)}",
                    "description": f"Exceedance rate comparison between {', '.join(mentioned_beaches)}."
                },
                "insights": [
                    f"Best performing: {best_beach['beach']} ({best_beach['exceedance_rate']:.1f}% exceedance)",
                    f"Worst performing: {worst_beach['beach']} ({worst_beach['exceedance_rate']:.1f}% exceedance)",
                    f"Performance gap: {worst_beach['exceedance_rate'] - best_beach['exceedance_rate']:.1f} percentage points"
                ]
            }
        else:
            # General comparison insights
            beach_stats = []
            for beach in beaches:
                beach_df = self.df[self.df['BEACH'] == beach]
                sample_count = len(beach_df)
                exceedance_rate = self._safe_rate(beach_df['SINGLE_EXCEED'].sum(), sample_count)
                beach_stats.append({
                    "beach": beach,
                    "exceedance_rate": exceedance_rate
                })
            
            beach_stats.sort(key=lambda x: x['exceedance_rate'])
            
            return {
                "summary": f"Comparison of all beaches: {beach_stats[0]['beach']} is best ({beach_stats[0]['exceedance_rate']:.1f}%), {beach_stats[-1]['beach']} is worst ({beach_stats[-1]['exceedance_rate']:.1f}%).",
                "data": {"beach_stats": beach_stats},
                "chart": None,
                "insights": [
                    f"Top 3 best beaches: {', '.join([b['beach'] for b in beach_stats[:3]])}",
                    f"Top 3 worst beaches: {', '.join([b['beach'] for b in beach_stats[-3:]])}",
                    f"Performance range: {beach_stats[-1]['exceedance_rate'] - beach_stats[0]['exceedance_rate']:.1f} percentage points"
                ]
            }
    
    def _query_statistical_data(self, query: str) -> Dict[str, Any]:
        """Query statistical data."""
        if "average" in query or "mean" in query:
            avg_exceedance = self._safe_rate(self.df['SINGLE_EXCEED'].sum(), len(self.df))
            avg_value = self.df['REPORT_VALUE_NUM'].mean()
            
            return {
                "summary": f"Statistical analysis: Average exceedance rate is {avg_exceedance:.1f}%, average Enterococci level is {avg_value:.1f} CFU/100mL.",
                "data": {
                    "average_exceedance": avg_exceedance,
                    "average_value": avg_value,
                    "total_samples": len(self.df)
                },
                "chart": None,
                "insights": [
                    f"Overall exceedance rate: {avg_exceedance:.1f}%",
                    f"Average Enterococci level: {avg_value:.1f} CFU/100mL",
                    f"Total samples analyzed: {len(self.df):,}"
                ]
            }
        
        elif "highest" in query or "worst" in query:
            worst_sample = self.df.loc[self.df['REPORT_VALUE_NUM'].idxmax()]
            
            return {
                "summary": f"Worst sample: {worst_sample['REPORT_VALUE_NUM']:.1f} CFU/100mL at {worst_sample['BEACH']} on {worst_sample['DATE'].strftime('%Y-%m-%d')}.",
                "data": {
                    "worst_value": worst_sample['REPORT_VALUE_NUM'],
                    "worst_beach": worst_sample['BEACH'],
                    "worst_date": worst_sample['DATE']
                },
                "chart": None,
                "insights": [
                    f"Highest recorded value: {worst_sample['REPORT_VALUE_NUM']:.1f} CFU/100mL",
                    f"Location: {worst_sample['BEACH']}",
                    f"Date: {worst_sample['DATE'].strftime('%B %d, %Y')}"
                ]
            }
        
        elif "lowest" in query or "best" in query:
            best_sample = self.df.loc[self.df['REPORT_VALUE_NUM'].idxmin()]
            
            return {
                "summary": f"Best sample: {best_sample['REPORT_VALUE_NUM']:.1f} CFU/100mL at {best_sample['BEACH']} on {best_sample['DATE'].strftime('%Y-%m-%d')}.",
                "data": {
                    "best_value": best_sample['REPORT_VALUE_NUM'],
                    "best_beach": best_sample['BEACH'],
                    "best_date": best_sample['DATE']
                },
                "chart": None,
                "insights": [
                    f"Lowest recorded value: {best_sample['REPORT_VALUE_NUM']:.1f} CFU/100mL",
                    f"Location: {best_sample['BEACH']}",
                    f"Date: {best_sample['DATE'].strftime('%B %d, %Y')}"
                ]
            }
        
        else:
            # General statistics
            stats = {
                "total_samples": len(self.df),
                "total_exceedances": self.df['SINGLE_EXCEED'].sum(),
                "exceedance_rate": self._safe_rate(self.df['SINGLE_EXCEED'].sum(), len(self.df)),
                "mean_value": self.df['REPORT_VALUE_NUM'].mean(),
                "median_value": self.df['REPORT_VALUE_NUM'].median(),
                "max_value": self.df['REPORT_VALUE_NUM'].max(),
                "min_value": self.df['REPORT_VALUE_NUM'].min()
            }
            
            return {
                "summary": f"Dataset statistics: {stats['total_samples']:,} samples, {stats['exceedance_rate']:.1f}% exceedance rate, mean value {stats['mean_value']:.1f} CFU/100mL.",
                "data": stats,
                "chart": None,
                "insights": [
                    f"Total samples: {stats['total_samples']:,}",
                    f"Exceedance rate: {stats['exceedance_rate']:.1f}%",
                    f"Mean Enterococci level: {stats['mean_value']:.1f} CFU/100mL",
                    f"Range: {stats['min_value']:.1f} - {stats['max_value']:.1f} CFU/100mL"
                ]
            }
    
    def _query_trend_data(self, query: str) -> Dict[str, Any]:
        """Query trend analysis data."""
        # Year-over-year trends
        years = sorted(self.df['YEAR'].dropna().unique().tolist())
        year_trends = []
        
        for year in years:
            year_df = self.df[self.df['YEAR'] == year]
            exceedance_rate = self._safe_rate(year_df['SINGLE_EXCEED'].sum(), len(year_df))
            year_trends.append({
                "year": year,
                "exceedance_rate": exceedance_rate,
                "samples": len(year_df)
            })
        
        # Calculate trend direction
        if len(year_trends) >= 2:
            first_year = year_trends[0]['exceedance_rate']
            last_year = year_trends[-1]['exceedance_rate']
            trend_direction = "improving" if last_year < first_year else "worsening" if last_year > first_year else "stable"
            trend_magnitude = abs(last_year - first_year)
        else:
            trend_direction = "insufficient data"
            trend_magnitude = 0
        
        # Create trend chart
        fig = px.line(
            pd.DataFrame(year_trends),
            x="year",
            y="exceedance_rate",
            title="Exceedance Rate Trend Over Time",
            labels={"exceedance_rate": "Exceedance Rate (%)", "year": "Year"},
            markers=True
        )
        fig.add_hline(y=10, line_dash="dash", line_color="red", annotation_text="10% threshold")
        
        # Create clearer summary
        if len(year_trends) >= 2:
            best_year = min(year_trends, key=lambda x: x['exceedance_rate'])
            worst_year = max(year_trends, key=lambda x: x['exceedance_rate'])
            most_recent = year_trends[-1]
            
            summary = f"Trend analysis: Water quality is {trend_direction} with a {trend_magnitude:.1f} percentage point change from {years[0]} to {years[-1]}. "
            summary += f"Best year: {best_year['year']} ({best_year['exceedance_rate']:.1f}%), Worst year: {worst_year['year']} ({worst_year['exceedance_rate']:.1f}%). "
            summary += f"Most recent ({most_recent['year']}): {most_recent['exceedance_rate']:.1f}% exceedance rate."
        else:
            summary = f"Trend analysis: {trend_direction} - insufficient data for trend analysis."
        
        return {
            "summary": summary,
            "data": {
                "year_trends": year_trends,
                "trend_direction": trend_direction,
                "trend_magnitude": trend_magnitude,
                "best_year": best_year if len(year_trends) >= 2 else None,
                "worst_year": worst_year if len(year_trends) >= 2 else None,
                "most_recent": most_recent if len(year_trends) >= 2 else None
            },
            "chart": {
                "type": "line",
                "figure": fig,
                "title": "Exceedance Rate Trend Over Time",
                "description": "Year-over-year trend in exceedance rates across all beaches."
            },
            "insights": [
                f"Overall trend: {trend_direction}",
                f"Change from {years[0]} to {years[-1]}: {trend_magnitude:.1f} percentage points",
                f"Best year: {min(year_trends, key=lambda x: x['exceedance_rate'])['year']} ({min(year_trends, key=lambda x: x['exceedance_rate'])['exceedance_rate']:.1f}%)",
                f"Worst year: {max(year_trends, key=lambda x: x['exceedance_rate'])['year']} ({max(year_trends, key=lambda x: x['exceedance_rate'])['exceedance_rate']:.1f}%)"
            ]
        }
    
    def _query_general_data(self, query: str) -> Dict[str, Any]:
        """Query general data overview."""
        total_samples = len(self.df)
        total_exceedances = self.df['SINGLE_EXCEED'].sum()
        exceedance_rate = self._safe_rate(total_exceedances, total_samples)
        total_closures = self.df['CLOSED'].sum()
        safe_days = self.df['SAFE_DAY'].sum()
        
        # Create overview chart
        fig = weekly_all_lakes_median(self.df, threshold=70.0)
        
        return {
            "summary": f"General overview: {total_samples:,} samples across {self._n_beaches()} beaches, {exceedance_rate:.1f}% exceedance rate, {total_closures} closure days, {safe_days} safe days.",
            "data": {
                "total_samples": total_samples,
                "total_beaches": self._n_beaches(),
                "exceedance_rate": exceedance_rate,
                "total_closures": total_closures,
                "safe_days": safe_days
            },
            "chart": {
                "type": "line",
                "figure": fig,
                "title": "Weekly Median Enterococci Levels - All Lakes",
                "description": "Overview of water quality trends across all Halifax lakes."
            },
            "insights": [
                f"Dataset covers {len(self.df['YEAR'].dropna().unique())} years from {self.df['YEAR'].min()} to {self.df['YEAR'].max()}",
                f"Overall exceedance rate: {exceedance_rate:.1f}%",
                f"Safe swimming days: {safe_days:,} out of {total_samples:,} total samples",
                f"Beach closure days: {total_closures:,}"
            ]
        }
    
    def get_data_summary(self) -> Dict[str, Any]:
        """Get a summary of the dataset for context.
        
        Returns:
            Dict with dataset summary information
        """
        return {
            "total_samples": len(self.df),
            "date_range": {
                "start": str(self.df['DATE'].min()),
                "end": str(self.df['DATE'].max())
            },
            "beaches": sorted(self.df['BEACH'].dropna().unique().tolist()),
            "years": sorted(self.df['YEAR'].dropna().unique().tolist()),
            "exceedance_rates": {
                "single_sample": self._safe_rate(self.df['SINGLE_EXCEED'].sum(), len(self.df)),
                "geometric_mean": self._safe_rate(self.df['GM_EXCEED'].sum(), len(self.df))
            },
            "closure_rate": self._safe_rate(self.df['CLOSED'].sum(), len(self.df)),
            "safe_day_rate": self._safe_rate(self.df['SAFE_DAY'].sum(), len(self.df))
        }
    
    def _create_contextual_system_prompt(self, chart_context: Dict[str, Any]) -> str:
        """Create additional system prompt based on current chart context.
        
        Args:
            chart_context: Dictionary containing chart context information
            
        Returns:
            str: Additional system prompt text
        """
        context_prompt = "\n\nCURRENT CHART CONTEXT:\n"
        
        if "chart_type" in chart_context:
            context_prompt += f"- You are currently analyzing a {chart_context['chart_type']} chart.\n"
        
        if "title" in chart_context:
            context_prompt += f"- Chart title: {chart_context['title']}\n"
        
        if "data_summary" in chart_context:
            context_prompt += f"- Data summary: {chart_context['data_summary']}\n"
        
        if "filters" in chart_context:
            context_prompt += f"- Active filters: {chart_context['filters']}\n"
        
        if "page" in chart_context:
            context_prompt += f"- Current page: {chart_context['page']}\n"
        
        context_prompt += "\nWhen responding, focus on the specific chart and data being displayed. Provide insights that are directly relevant to what the user is currently viewing."
        
        return context_prompt
