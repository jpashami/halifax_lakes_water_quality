import os
import pathlib
import yaml
import pandas as pd
from dash import Dash, dcc, html, page_container
import dash_bootstrap_components as dbc

# Import chatbot components
try:
    from src.chatbot import WaterQualityChatbot
    from src.chat_sidebar import ChatSidebar
    from src.callbacks import register_chat_callbacks
    chatbot_available = True
except (ImportError, ValueError):
    chatbot_available = False


BASE_DIR = pathlib.Path(__file__).parent
DATA_PATH = BASE_DIR / "Beach_Water_Quality_3154524762510604513.csv"
CONFIG_PATH = BASE_DIR / "config.yaml"
VERSION_PATH = BASE_DIR / "VERSION"


def read_version() -> str:
    try:
        return (VERSION_PATH.read_text(encoding="utf-8").strip())
    except Exception:
        return "0.0.0"


def read_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


external_stylesheets = [dbc.themes.BOOTSTRAP]
app = Dash(__name__, use_pages=True, external_stylesheets=external_stylesheets, suppress_callback_exceptions=True)
server = app.server

# Initialize chatbot and sidebar if available
chatbot = None
chat_sidebar = None
if chatbot_available:
    try:
        print("Initializing chatbot...")
        chatbot = WaterQualityChatbot()
        print("Chatbot initialized successfully")
        chat_sidebar = ChatSidebar(chatbot)
        print("Chat sidebar initialized successfully")
    except Exception as e:
        print(f"Warning: Could not initialize chatbot: {e}")
        print("This is likely because OPENAI_API_KEY is not set in your environment.")
        print("To use the AI chat feature, please:")
        print("1. Create a .env file in the project root")
        print("2. Add: OPENAI_API_KEY=your_api_key_here")
        print("3. Or set the environment variable directly")
        chatbot_available = False
        chatbot = None
        chat_sidebar = None
else:
    print("Chatbot not available - import failed")


# Navbar
def make_navbar(version: str) -> dbc.Navbar:
    return dbc.Navbar(
        dbc.Container([
            html.A(
                dbc.Row([
                    dbc.Col(html.Div("Halifax Lakes Water Quality")),
                ], align="center", className="g-2"),
                href="/",
                style={"textDecoration": "none"}
            ),
            dbc.NavbarToggler(id="navbar-toggler"),
            dbc.Collapse(
                dbc.Nav([
                    dbc.NavItem(dbc.NavLink("Overview", href="/", active="exact")),
                    dbc.NavItem(dbc.NavLink("Beach Detail", href="/beach", active="exact")),
                    dbc.NavItem(dbc.NavLink("Compliance", href="/compliance", active="exact")),
                    dbc.NavItem(dbc.NavLink("AI Assistant", href="/chatbot", active="exact")),
                ], className="ms-auto", navbar=True),
                id="navbar-collapse",
                navbar=True,
            ),
            html.Span(f"v{version}", className="ms-3 text-muted", style={"fontSize": "0.9rem"}),
        ]),
        color="light",
        dark=False,
        sticky="top",
        className="mb-3"
    )


print(f"Chatbot available: {chatbot_available}")
print(f"Chat sidebar available: {chat_sidebar is not None}")

app.layout = dbc.Container([
    make_navbar(read_version()),
    dbc.Row([
        dbc.Col(page_container, width=12)
    ], className="mt-2"),

    # Global chart context store
    dcc.Store(id="global-chart-context", data={}),

    # Chat sidebar and toggle button (if available)
    chat_sidebar.create_sidebar("Dashboard") if chat_sidebar else html.Div(id="no-chat-sidebar"),
    chat_sidebar.create_toggle_button() if chat_sidebar else html.Div(id="no-chat-button"),
    
    # JavaScript for sidebar resizing
    html.Script("""
        document.addEventListener('DOMContentLoaded', function() {
            const handle = document.getElementById('sidebar-resize-handle');
            const sidebar = document.getElementById('chat-sidebar');
            
            if (handle && sidebar) {
                let isResizing = false;
                
                handle.addEventListener('mousedown', function(e) {
                    isResizing = true;
                    document.addEventListener('mousemove', resize);
                    document.addEventListener('mouseup', stopResize);
                });
                
                function resize(e) {
                    if (isResizing) {
                        const newWidth = window.innerWidth - e.clientX;
                        if (newWidth > 300 && newWidth < 800) {
                            sidebar.style.width = newWidth + 'px';
                        }
                    }
                }
                
                function stopResize() {
                    isResizing = false;
                    document.removeEventListener('mousemove', resize);
                    document.removeEventListener('mouseup', stopResize);
                }
            }
        });
    """)
], fluid=True, style={"maxWidth": "100%", "padding": "0 15px"})

# Register chat sidebar callbacks if available
if chatbot_available and chatbot:
    register_chat_callbacks(app, chatbot)


if __name__ == "__main__":
    app.run_server(debug=True)



