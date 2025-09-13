"""
Reusable chat sidebar component for contextual AI assistance.

This component provides a persistent chat interface that can interpret
charts and data from any page in the dashboard.
"""

from dash import html, dcc, callback, Input, Output, State, clientside_callback, ClientsideFunction
import dash_bootstrap_components as dbc
import json
from typing import Dict, Any, Optional

from .chatbot import WaterQualityChatbot


class ChatSidebar:
    """Persistent chat sidebar component for contextual AI assistance."""
    
    def __init__(self, chatbot: WaterQualityChatbot):
        """Initialize the chat sidebar with chatbot instance.
        
        Args:
            chatbot: WaterQualityChatbot instance for AI interactions
        """
        self.chatbot = chatbot
        self.sidebar_id = "chat-sidebar"
        self.chat_messages_id = "sidebar-chat-messages"
        self.chat_input_id = "sidebar-chat-input"
        self.send_button_id = "sidebar-send-button"
        self.clear_button_id = "sidebar-clear-button"
        self.chart_context_id = "chart-context-store"
    
    def create_sidebar(self, page_name: str = "Dashboard") -> dbc.Offcanvas:
        """Create the chat sidebar component.
        
        Args:
            page_name: Name of the current page for context
            
        Returns:
            dbc.Offcanvas: The chat sidebar component
        """
        return dbc.Offcanvas([
            # Resize handle
            html.Div(
                id="sidebar-resize-handle",
                style={
                    "position": "absolute",
                    "left": "0",
                    "top": "0",
                    "width": "4px",
                    "height": "100%",
                    "background": "#007bff",
                    "cursor": "col-resize",
                    "zIndex": "1000"
                }
            ),
            # Header
            dbc.Row([
                dbc.Col([
                    html.H5("AI Assistant", className="mb-0"),
                    html.Small(f"Analyzing: {page_name}", className="text-muted")
                ], width=8),
                dbc.Col([
                    dbc.Button(
                        html.I(className="fas fa-times"),
                        id="close-sidebar-btn",
                        color="outline-secondary",
                        size="sm",
                        className="float-end"
                    )
                ], width=4)
            ], className="mb-3"),
            
            # Chat messages area
            dbc.Card([
                dbc.CardBody([
                    html.Div(
                        id=self.chat_messages_id,
                        children=self._get_welcome_message(page_name),
                        style={
                            "height": "400px", 
                            "overflowY": "auto", 
                            "padding": "10px",
                            "backgroundColor": "#f8f9fa",
                            "borderRadius": "5px"
                        }
                    )
                ])
            ], className="mb-3"),
            
            # Input area
            dbc.Card([
                dbc.CardBody([
                    dbc.InputGroup([
                        dbc.Input(
                            id=self.chat_input_id,
                            placeholder="Ask about this chart or data...",
                            type="text",
                            value="",
                            disabled=False
                        ),
                        dbc.Button(
                            [
                                html.Span("Send", id="send-button-text"),
                                dbc.Spinner(
                                    html.Div(id="send-spinner", style={"display": "none"}),
                                    size="sm",
                                    color="light"
                                )
                            ],
                            id=self.send_button_id,
                            color="primary",
                            n_clicks=0,
                            size="sm",
                            disabled=False
                        )
                    ], size="sm"),
                    dbc.Row([
                        dbc.Col([
                            dbc.Button(
                                "Clear Chat",
                                id=self.clear_button_id,
                                color="outline-secondary",
                                size="sm",
                                className="mt-2",
                                disabled=False
                            )
                        ], width=6),
                        dbc.Col([
                            dbc.Button(
                                [
                                    html.Span("Analyze Chart", id="analyze-button-text"),
                                    dbc.Spinner(
                                        html.Div(id="analyze-spinner", style={"display": "none"}),
                                        size="sm",
                                        color="light"
                                    )
                                ],
                                id="analyze-chart-btn",
                                color="outline-info",
                                size="sm",
                                className="mt-2",
                                disabled=False
                            )
                        ], width=6)
                    ])
                ])
            ]),
            
            # Hidden store for chart context
            dcc.Store(id=self.chart_context_id, data={})
            
        ], 
        id=self.sidebar_id,
        title="",
        is_open=False,
        placement="end",
        style={"width": "min(400px, 30vw)", "minWidth": "300px", "maxWidth": "500px", "transition": "transform .3s ease-in-out"}
        )
    
    def _get_welcome_message(self, page_name: str) -> list:
        """Get welcome message for the current page.
        
        Args:
            page_name: Name of the current page
            
        Returns:
            List of message components
        """
        return [
            self._create_message_bubble(
                f"Hello! I'm here to help you analyze the Halifax Lakes Water Quality data. "
                f"I can answer questions about beach closures, exceedance rates, trends, and more. "
                f"Try asking questions like:\n\n"
                f"• 'How many beach closures happened in 2024?'\n"
                f"• 'What's the average exceedance rate?'\n"
                f"• 'Which beaches have the highest closure rates?'\n"
                f"• 'Show me trends over time'\n\n"
                f"What would you like to know?",
                is_user=False
            )
        ]
    
    def _create_message_bubble(self, message: str, is_user: bool = True, is_loading: bool = False, chart_data: dict = None, suggested_questions: list = None) -> dbc.Card:
        """Create a styled message bubble with optional chart and suggested questions.
        
        Args:
            message: The message text
            is_user: Whether this is a user message (True) or AI response (False)
            is_loading: Whether this is a loading message
            chart_data: Optional chart data to display
            suggested_questions: Optional list of suggested follow-up questions
            
        Returns:
            dbc.Card: Styled message bubble
        """
        if is_user:
            return dbc.Card([
                dbc.CardBody([
                    html.P(message, className="mb-0", style={"fontSize": "0.9rem"})
                ])
            ], className="ms-auto mb-2", style={
                "maxWidth": "85%", 
                "backgroundColor": "#007bff", 
                "color": "white",
                "borderRadius": "15px 15px 5px 15px"
            })
        else:
            loading_class = "loading-message" if is_loading else ""
            
            # Build card content
            card_content = [
                html.P(message, className=f"mb-0 {loading_class}", style={"fontSize": "0.9rem"})
            ]
            
            # Add chart if provided
            if chart_data and not is_loading:
                chart_content = self._create_chart_display(chart_data)
                card_content.append(chart_content)
            
            # Add suggested questions if provided
            if suggested_questions and not is_loading:
                questions_content = self._create_suggested_questions(suggested_questions)
                card_content.append(questions_content)
            
            return dbc.Card([
                dbc.CardBody(card_content)
            ], className="me-auto mb-2", style={
                "maxWidth": "85%", 
                "backgroundColor": "#e9ecef", 
                "color": "black",
                "borderRadius": "15px 15px 15px 5px"
            })
    
    def _create_chart_display(self, chart_data: dict) -> dbc.Card:
        """Create a chart display component.
        
        Args:
            chart_data: Dictionary containing chart information
            
        Returns:
            dbc.Card: Chart display component
        """
        if not chart_data or not chart_data.get("figure"):
            return html.Div()
        
        # Generate unique IDs for this chart
        chart_id = f"chart-{id(chart_data)}"
        expand_btn_id = f"expand-chart-{id(chart_data)}"
        
        return dbc.Card([
            dbc.CardHeader([
                dbc.Row([
                    dbc.Col([
                        html.H6(chart_data.get("title", "Chart"), className="mb-0", style={"fontSize": "0.9rem"})
                    ], width=10),
                    dbc.Col([
                        dbc.Button(
                            "⛶",  # Expand icon
                            id=expand_btn_id,
                            size="sm",
                            color="outline-secondary",
                            className="p-1",
                            style={"fontSize": "0.7rem", "minWidth": "25px", "height": "25px"}
                        )
                    ], width=2, className="text-end")
                ])
            ], className="py-2"),
            dbc.CardBody([
                dcc.Graph(
                    id=chart_id,
                    figure=chart_data["figure"],
                    config={"displayModeBar": True, "responsive": True, "displaylogo": False},
                    style={"height": "300px"}
                )
            ], className="py-2")
        ], className="mt-2", style={"border": "1px solid #dee2e6"})
    
    def _create_suggested_questions(self, questions: list) -> html.Div:
        """Create suggested follow-up questions.
        
        Args:
            questions: List of suggested questions
            
        Returns:
            html.Div: Suggested questions component
        """
        if not questions:
            return html.Div()
        
        question_buttons = []
        for i, question in enumerate(questions[:5]):  # Limit to 5 questions
            question_buttons.append(
                dbc.Button(
                    question,
                    id={"type": "suggested-question", "index": i},
                    size="sm",
                    color="outline-primary",
                    className="me-1 mb-1 suggested-question-btn",
                    style={"fontSize": "0.8rem", "textAlign": "left", "whiteSpace": "normal"}
                )
            )
        
        return html.Div([
            html.Hr(className="my-2"),
            html.P("💡 Suggested questions:", className="mb-2", style={"fontSize": "0.8rem", "fontWeight": "bold"}),
            html.Div(question_buttons, className="d-flex flex-wrap")
        ], className="mt-2")
    
    def create_toggle_button(self) -> dbc.Button:
        """Create the button to toggle the sidebar.
        
        Returns:
            dbc.Button: Toggle button for the sidebar
        """
        return dbc.Button(
            [
                html.I(className="fas fa-robot me-2"),
                "AI Assistant"
            ],
            id="toggle-sidebar-btn",
            color="info",
            className="position-fixed",
            style={
                "bottom": "20px",
                "right": "20px",
                "zIndex": 1000,
                "borderRadius": "25px",
                "boxShadow": "0 4px 8px rgba(0,0,0,0.1)"
            }
        )
    
    
    def _create_chart_analysis_prompt(self, chart_context: Dict[str, Any]) -> str:
        """Create a prompt for analyzing the current chart.
        
        Args:
            chart_context: Dictionary containing chart information
            
        Returns:
            str: Formatted prompt for chart analysis
        """
        prompt = "Please analyze this chart and provide insights:\n\n"
        
        if "chart_type" in chart_context:
            prompt += f"Chart Type: {chart_context['chart_type']}\n"
        
        if "title" in chart_context:
            prompt += f"Title: {chart_context['title']}\n"
        
        if "data_summary" in chart_context:
            prompt += f"Data Summary: {chart_context['data_summary']}\n"
        
        if "filters" in chart_context:
            prompt += f"Active Filters: {chart_context['filters']}\n"
        
        prompt += "\nPlease provide a detailed analysis of what this chart shows, identify any patterns, trends, or insights, and explain what this means for water quality management."
        
        return prompt
    
    def _create_contextual_prompt(self, user_input: str, chart_context: Dict[str, Any]) -> str:
        """Create a contextual prompt that includes current chart information.
        
        Args:
            user_input: User's question
            chart_context: Current chart context
            
        Returns:
            str: Contextual prompt for the AI
        """
        if not chart_context:
            return user_input
        
        context_info = "Current chart context:\n"
        
        if "chart_type" in chart_context:
            context_info += f"- Chart type: {chart_context['chart_type']}\n"
        
        if "title" in chart_context:
            context_info += f"- Chart title: {chart_context['title']}\n"
        
        if "data_summary" in chart_context:
            context_info += f"- Data summary: {chart_context['data_summary']}\n"
        
        if "filters" in chart_context:
            context_info += f"- Active filters: {chart_context['filters']}\n"
        
        return f"{context_info}\n\nUser question: {user_input}\n\nPlease answer the user's question in the context of the current chart and data being displayed."


# Clientside callback for Enter key functionality
clientside_callback(
    """
    function(n_submit, n_clicks, value) {
        if (n_submit > 0 && value && value.trim()) {
            return n_clicks + 1;
        }
        return n_clicks;
    }
    """,
    Output("sidebar-send-button", "n_clicks"),
    Input("sidebar-chat-input", "n_submit"),
    State("sidebar-send-button", "n_clicks"),
    State("sidebar-chat-input", "value")
)


