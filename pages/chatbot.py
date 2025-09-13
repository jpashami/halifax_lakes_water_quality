"""
AI Chatbot page for Halifax Lakes Water Quality Dashboard.

Provides an interactive chat interface for chart interpretation and creation.
"""

import json
from dash import html, dcc, register_page, callback, Input, Output, State, dash_table
import dash
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from plotly.utils import PlotlyJSONEncoder

from src.chatbot import WaterQualityChatbot


register_page(__name__, path="/chatbot", name="AI Assistant")


# Initialize chatbot (will require API key)
try:
    chatbot = WaterQualityChatbot()
    chatbot_available = True
except (ValueError, Exception) as e:
    print(f"Chatbot page: Could not initialize chatbot: {e}")
    chatbot = None
    chatbot_available = False


def create_message_bubble(message: str, is_user: bool = True) -> dbc.Card:
    """Create a styled message bubble for the chat interface.
    
    Args:
        message: The message text
        is_user: Whether this is a user message (True) or AI response (False)
        
    Returns:
        dbc.Card: Styled message bubble
    """
    if is_user:
        return dbc.Card([
            dbc.CardBody([
                html.P(message, className="mb-0")
            ])
        ], className="ms-auto mb-2", style={"maxWidth": "80%", "backgroundColor": "#007bff", "color": "white"})
    else:
        return dbc.Card([
            dbc.CardBody([
                html.P(message, className="mb-0")
            ])
        ], className="me-auto mb-2", style={"maxWidth": "80%", "backgroundColor": "#f8f9fa", "color": "black"})


def create_chart_card(chart_data: dict) -> dbc.Card:
    """Create a card containing a generated chart.
    
    Args:
        chart_data: Dictionary containing chart information
        
    Returns:
        dbc.Card: Card containing the chart
    """
    return dbc.Card([
        dbc.CardHeader([
            html.H5(chart_data.get("title", "Generated Chart"), className="mb-0")
        ]),
        dbc.CardBody([
            dcc.Graph(
                figure=chart_data.get("figure"),
                config={"displayModeBar": True, "displaylogo": False}
            ),
            html.P(
                chart_data.get("description", ""),
                className="text-muted mt-2 mb-0"
            )
        ])
    ], className="mb-3")


# Sample conversation for demonstration
sample_messages = [
    {"role": "user", "content": "Hello! Can you help me understand the water quality data?"},
    {"role": "assistant", "content": "Hello! I'd be happy to help you understand the Halifax Lakes Water Quality data. I can interpret existing charts, create new visualizations, and answer questions about water quality trends, compliance, and beach safety. What would you like to know?"}
]

# Layout
layout = dbc.Container([
    dbc.Row([
        dbc.Col(html.Div([
            html.H4("AI Assistant"),
            html.P("Ask questions about water quality data, request chart interpretations, or create new visualizations."),
            html.Ul([
                html.Li("Interpret existing charts and identify patterns"),
                html.Li("Create custom charts based on your questions"),
                html.Li("Answer questions about water quality trends and compliance"),
                html.Li("Provide insights about beach safety and closures"),
            ], className="mb-0"),
        ]), md=12)
    ], className="mb-3"),
    
    # API Key warning if not available
    dbc.Alert([
        html.H5("OpenAI API Key Required"),
        html.P("To use the AI Assistant, please set your OpenAI API key as an environment variable:"),
        html.Code("set OPENAI_API_KEY=your_api_key_here"),
        html.Br(),
        html.P("Or restart the application with the API key configured.", className="mb-0")
    ], color="warning", className="mb-3") if not chatbot_available else html.Div(),
    
    # Chat interface
    dbc.Row([
        dbc.Col([
            # Chat messages area
            dbc.Card([
                dbc.CardBody([
                    html.Div(id="chat-messages", children=[
                        create_message_bubble(msg["content"], msg["role"] == "user")
                        for msg in sample_messages
                    ], style={"height": "400px", "overflowY": "auto", "padding": "10px"})
                ])
            ], className="mb-3"),
            
            # Input area
            dbc.Card([
                dbc.CardBody([
                    dbc.Row([
                        dbc.Col([
                            dbc.InputGroup([
                                dbc.Input(
                                    id="chat-input",
                                    placeholder="Ask about water quality data, request charts, or get insights...",
                                    type="text",
                                    value=""
                                ),
                                dbc.Button(
                                    "Send",
                                    id="send-button",
                                    color="primary",
                                    n_clicks=0
                                )
                            ])
                        ], width=10),
                        dbc.Col([
                            dbc.Button(
                                "Clear Chat",
                                id="clear-button",
                                color="outline-secondary",
                                n_clicks=0
                            )
                        ], width=2)
                    ])
                ])
            ])
        ], md=8),
        
        # Sidebar with data summary
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Dataset Summary", className="mb-0")
                ]),
                dbc.CardBody([
                    html.Div(id="data-summary", children=[
                        html.P("Loading data summary...")
                    ])
                ])
            ]),
            
            # Quick actions
            dbc.Card([
                dbc.CardHeader([
                    html.H5("Quick Actions", className="mb-0")
                ]),
                dbc.CardBody([
                    dbc.ButtonGroup([
                        dbc.Button("Show Trends", id="quick-trends", color="outline-primary", size="sm", className="mb-1"),
                        dbc.Button("Exceedance Rates", id="quick-exceed", color="outline-primary", size="sm", className="mb-1"),
                        dbc.Button("Beach Closures", id="quick-closures", color="outline-primary", size="sm", className="mb-1"),
                        dbc.Button("Safe Days", id="quick-safe", color="outline-primary", size="sm", className="mb-1")
                    ], vertical=True, className="w-100")
                ])
            ], className="mt-3")
        ], md=4)
    ]),
    
    # Generated charts area
    html.Div(id="generated-charts", children=[])
], fluid=True)


@callback(
    Output("data-summary", "children"),
    Input("send-button", "n_clicks")
)
def update_data_summary(n_clicks):
    """Update the data summary sidebar."""
    if not chatbot_available:
        return html.P("API key not configured", className="text-muted")
    
    try:
        summary = chatbot.get_data_summary()
        return [
            html.P(f"Total Samples: {summary['total_samples']:,}", className="mb-1"),
            html.P(f"Date Range: {summary['date_range']['start'][:10]} to {summary['date_range']['end'][:10]}", className="mb-1"),
            html.P(f"Beaches: {len(summary['beaches'])}", className="mb-1"),
            html.P(f"Years: {summary['years'][0]} - {summary['years'][-1]}", className="mb-1"),
            html.Hr(),
            html.H6("Exceedance Rates:", className="mb-1"),
            html.P(f"Single Sample: {summary['exceedance_rates']['single_sample']:.1f}%", className="mb-1"),
            html.P(f"Geometric Mean: {summary['exceedance_rates']['geometric_mean']:.1f}%", className="mb-1"),
            html.P(f"Closure Rate: {summary['closure_rate']:.1f}%", className="mb-1"),
            html.P(f"Safe Day Rate: {summary['safe_day_rate']:.1f}%", className="mb-0")
        ]
    except Exception as e:
        return html.P(f"Error loading data: {str(e)}", className="text-danger")


@callback(
    Output("chat-messages", "children"),
    Output("generated-charts", "children"),
    Output("chat-input", "value"),
    Input("send-button", "n_clicks"),
    Input("clear-button", "n_clicks"),
    State("chat-input", "value"),
    State("chat-messages", "children"),
    State("generated-charts", "children")
)
def handle_chat(n_send, n_clear, user_input, current_messages, current_charts):
    """Handle chat interactions."""
    ctx = dash.callback_context
    
    if not ctx.triggered:
        return current_messages, current_charts, ""
    
    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
    
    if trigger_id == "clear-button":
        return [], [], ""
    
    if trigger_id == "send-button" and user_input and user_input.strip():
        if not chatbot_available:
            error_message = create_message_bubble(
                "Sorry, the AI Assistant is not available. Please configure your OpenAI API key.", 
                is_user=False
            )
            return current_messages + [error_message], current_charts, ""
        
        try:
            # Add user message
            user_message = create_message_bubble(user_input, is_user=True)
            new_messages = current_messages + [user_message]
            
            # Get AI response
            response = chatbot.chat(user_input)
            
            # Add AI response
            ai_message = create_message_bubble(response["response"], is_user=False)
            new_messages = new_messages + [ai_message]
            
            # Handle chart generation
            new_charts = current_charts
            if response.get("chart_data"):
                chart_card = create_chart_card(response["chart_data"])
                new_charts = new_charts + [chart_card]
            
            return new_messages, new_charts, ""
            
        except Exception as e:
            error_message = create_message_bubble(
                f"Sorry, I encountered an error: {str(e)}", 
                is_user=False
            )
            return current_messages + [error_message], current_charts, ""
    
    return current_messages, current_charts, user_input


@callback(
    Output("chat-input", "value", allow_duplicate=True),
    Input("quick-trends", "n_clicks"),
    Input("quick-exceed", "n_clicks"),
    Input("quick-closures", "n_clicks"),
    Input("quick-safe", "n_clicks"),
    prevent_initial_call=True
)
def handle_quick_actions(n_trends, n_exceed, n_closures, n_safe):
    """Handle quick action buttons."""
    ctx = dash.callback_context
    
    if not ctx.triggered:
        return ""
    
    trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
    
    quick_actions = {
        "quick-trends": "Show me the water quality trends over time",
        "quick-exceed": "Create a chart showing exceedance rates by beach",
        "quick-closures": "Show me beach closure data",
        "quick-safe": "Create a chart showing safe swimming days by beach"
    }
    
    return quick_actions.get(trigger_id, "")
