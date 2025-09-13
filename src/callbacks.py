"""
Centralized callback registration to prevent duplicate callback issues.
"""

import dash
import logging
from dash import Input, Output, State
from .chatbot import WaterQualityChatbot
from .chat_sidebar import ChatSidebar

# Configure logging for callbacks
logger = logging.getLogger(__name__)


def register_chat_callbacks(app, chatbot: WaterQualityChatbot):
    """Register chat sidebar callbacks with duplicate prevention.
    
    Args:
        app: Dash app instance
        chatbot: WaterQualityChatbot instance
    """
    if hasattr(app, '_chat_callbacks_registered'):
        return

    chat_sidebar = ChatSidebar(chatbot)

    # Combined callback for global chart context updates (Overview page)
    @app.callback(
        Output("global-chart-context", "data"),
        [Input("overview-chart-context", "id")],
        prevent_initial_call=True
    )
    def update_global_chart_context(overview_trigger):
        """Update global chart context for overview page."""
        from .prep import load_and_prepare
        df, cfg = load_and_prepare()
        
        total_samples = len(df)
        total_exceedances = df['SINGLE_EXCEED'].sum()
        exceedance_rate = (total_exceedances / total_samples) * 100 if total_samples > 0 else 0
        total_closures = df['CLOSED'].sum()
        closure_rate = (total_closures / total_samples) * 100 if total_samples > 0 else 0
        beaches = sorted(df['BEACH'].dropna().unique().tolist())
        years = sorted(df['YEAR'].dropna().unique().tolist())
        
        return {
            "page": "Overview",
            "chart_type": "Multiple charts (KPIs, time series, rankings)",
            "title": "Halifax Lakes Water Quality Overview",
            "data_summary": f"Dataset with {total_samples:,} samples across {len(beaches)} beaches from {years[0]} to {years[-1]}. Overall exceedance rate: {exceedance_rate:.1f}%, closure rate: {closure_rate:.1f}%",
            "filters": "No active filters - showing all data",
            "charts": [
                "Weekly median Enterococci levels across all lakes",
                "Individual beach trends",
                "Top 5 riskiest beaches by exceedance rate",
                "Top 5 safest beaches by safety rate"
            ]
        }
    
    @app.callback(
        Output("chat-sidebar", "is_open"),
        [Input("toggle-sidebar-btn", "n_clicks"),
         Input("close-sidebar-btn", "n_clicks")],
        [State("chat-sidebar", "is_open")],
        prevent_initial_call=True
    )
    def toggle_sidebar(n_toggle, n_close, is_open):
        """Toggle sidebar open/closed state."""
        ctx = dash.callback_context
        if not ctx.triggered:
            return is_open
        
        trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
        if trigger_id in ["toggle-sidebar-btn", "close-sidebar-btn"]:
            return not is_open
        return is_open
    
    @app.callback(
        Output("sidebar-chat-messages", "children"),
        Output("sidebar-chat-input", "value"),
        Output("sidebar-chat-input", "disabled"),
        Output("sidebar-send-button", "disabled"),
        Output("sidebar-clear-button", "disabled"),
        Output("analyze-chart-btn", "disabled"),
        Output("send-button-text", "children"),
        Output("analyze-button-text", "children"),
        [Input("sidebar-send-button", "n_clicks"),
         Input("sidebar-clear-button", "n_clicks"),
         Input("analyze-chart-btn", "n_clicks")],
        [State("sidebar-chat-input", "value"),
         State("sidebar-chat-messages", "children"),
         State("global-chart-context", "data")],
        prevent_initial_call=True
    )
    def handle_chat_interaction(n_send, n_clear, n_analyze, user_input, current_messages, chart_context):
        """Handle chat interactions with loading states."""
        ctx = dash.callback_context
        if not ctx.triggered:
            return (current_messages, "", False, False, False, False, "Send", "Analyze Chart")

        trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
        chart_context = chart_context or {}

        if trigger_id == "sidebar-clear-button":
            return (chat_sidebar._get_welcome_message("Dashboard"), "", False, False, False, False, "Send", "Analyze Chart")

        if trigger_id == "analyze-chart-btn":
            if chart_context:
                loading_message = chat_sidebar._create_message_bubble("🤖 Analyzing chart...", is_user=False, is_loading=True)
                new_messages = current_messages + [loading_message]
                try:
                    if chatbot:
                        analysis_prompt = chat_sidebar._create_chart_analysis_prompt(chart_context)
                        response = chatbot.chat(analysis_prompt, chart_context=chart_context)
                        ai_message = chat_sidebar._create_message_bubble(response["response"], is_user=False)
                    else:
                        # Fallback: Provide basic chart analysis without OpenAI
                        analysis_text = f"""📊 **Chart Analysis**

**Current Chart:** {chart_context.get('title', 'Unknown Chart')}
**Chart Type:** {chart_context.get('chart_type', 'Unknown Type')}
**Page:** {chart_context.get('page', 'Unknown Page')}

**Data Summary:**
{chart_context.get('data_summary', 'No summary available')}

**Active Filters:**
{chart_context.get('filters', 'No filters applied')}

**Key Insights:**
• This chart shows water quality data for Halifax Lakes
• Use the filters to explore different time periods or beaches
• Look for patterns and trends in the data
• Pay attention to exceedance rates and closure events

**What to Look For:**
• Seasonal patterns in water quality
• Beaches with consistently high or low values
• Trends over time (improving or worsening)
• Correlation between different metrics

Try asking specific questions like "How many closures happened this year?" or "Which beach has the highest exceedance rate?" for more detailed analysis!"""
                        ai_message = chat_sidebar._create_message_bubble(analysis_text, is_user=False)
                    
                    final_messages = current_messages + [ai_message]
                    return (final_messages, "", False, False, False, False, "Send", "Analyze Chart")
                except Exception as e:
                    error_message = chat_sidebar._create_message_bubble(f"Sorry, I encountered an error: {str(e)}", is_user=False)
                    final_messages = current_messages + [error_message]
                    return (final_messages, "", False, False, False, False, "Send", "Analyze Chart")
            else:
                error_message = chat_sidebar._create_message_bubble("No chart data available for analysis. Please navigate to a page with charts.", is_user=False)
                return (current_messages + [error_message], "", False, False, False, False, "Send", "Analyze Chart")

        if trigger_id == "sidebar-send-button" and user_input and user_input.strip():
            user_message = chat_sidebar._create_message_bubble(user_input, is_user=True)
            new_messages = current_messages + [user_message]
            
            # Show loading state
            loading_message = chat_sidebar._create_message_bubble("🤖 Thinking...", is_user=False, is_loading=True)
            loading_messages = new_messages + [loading_message]
            
            try:
                logger.info(f"Processing user message: {user_input}")
                
                # Try to process with chatbot if available
                if chatbot:
                    response = chatbot.chat(user_input, chart_context=chart_context)
                    ai_message = chat_sidebar._create_message_bubble(
                        response["response"], 
                        is_user=False,
                        chart_data=response.get("chart_data"),
                        suggested_questions=response.get("suggested_questions", [])
                    )
                    final_messages = new_messages + [ai_message]
                    
                    # Handle chart generation from query results
                    if response.get("chart_data"):
                        logger.info("Chart data generated from query")
                else:
                    # Fallback: Use data querying without OpenAI
                    from src.chatbot import WaterQualityChatbot
                    try:
                        # Create a temporary chatbot instance for data querying only
                        temp_chatbot = WaterQualityChatbot.__new__(WaterQualityChatbot)
                        from src.prep import load_and_prepare
                        temp_chatbot.df, temp_chatbot.cfg = load_and_prepare()
                        temp_chatbot.system_prompt = "Data querying only"
                        
                        # Execute data query
                        query_result = temp_chatbot.query_data(user_input)
                        
                        if query_result and query_result.get("summary"):
                            # Format the response
                            response_text = temp_chatbot._format_query_response(query_result, user_input)
                            suggested_questions = temp_chatbot._generate_suggested_questions(query_result, user_input)
                            ai_message = chat_sidebar._create_message_bubble(
                                response_text, 
                                is_user=False,
                                chart_data=query_result.get("chart"),
                                suggested_questions=suggested_questions
                            )
                            final_messages = new_messages + [ai_message]
                        else:
                            # No specific query matched, provide general help
                            help_message = """I can help you analyze the Halifax Lakes Water Quality data! Here are some things you can ask:

• "How many beach closures happened in 2024?"
• "What's the average exceedance rate?"
• "Which beaches have the highest closure rates?"
• "Show me trends over time"
• "Compare beaches"
• "What's the worst performing beach?"

Try asking a specific question about the data!"""
                            ai_message = chat_sidebar._create_message_bubble(help_message, is_user=False)
                            final_messages = new_messages + [ai_message]
                    except Exception as query_error:
                        logger.error(f"Error in data query: {str(query_error)}")
                        error_message = chat_sidebar._create_message_bubble(
                            f"Sorry, I couldn't process that query. Please try asking about beach closures, exceedance rates, or water quality trends.", 
                            is_user=False
                        )
                        final_messages = new_messages + [error_message]
                
                logger.info("Chat interaction completed successfully")
                return (final_messages, "", False, False, False, False, "Send", "Analyze Chart")
            except Exception as e:
                logger.error(f"Error in chat interaction: {str(e)}")
                error_message = chat_sidebar._create_message_bubble(
                    f"Sorry, I encountered an error: {str(e)}", 
                    is_user=False
                )
                final_messages = new_messages + [error_message]
                return (final_messages, "", False, False, False, False, "Send", "Analyze Chart")
        
        return (current_messages, user_input, False, False, False, False, "Send", "Analyze Chart")
    
    # Callback for suggested question clicks
    @app.callback(
        Output("sidebar-chat-input", "value"),
        [Input({"type": "suggested-question", "index": dash.dependencies.ALL}, "n_clicks")],
        [State({"type": "suggested-question", "index": dash.dependencies.ALL}, "children")],
        prevent_initial_call=True
    )
    def handle_suggested_question_click(n_clicks_list, question_texts):
        """Handle clicks on suggested questions."""
        ctx = dash.callback_context
        if not ctx.triggered:
            return ""
        
        # Get the clicked button's text
        trigger_id = ctx.triggered[0]["prop_id"]
        if trigger_id and "n_clicks" in trigger_id:
            # Extract the index from the trigger_id
            import json
            trigger_data = json.loads(trigger_id.split(".")[0])
            index = trigger_data["index"]
            if index < len(question_texts):
                return question_texts[index]
        
        return ""
    
    # Mark callbacks as registered
    app._chat_callbacks_registered = True
