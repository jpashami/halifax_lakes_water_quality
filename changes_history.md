# Change Log

## [0.2.6] JavaScript Error Fix

- Date: 2025-01-13
- Author: AI assistant
- Context: Fixed JavaScript error with clientside callback that was causing "Cannot read properties of undefined (reading 'apply')" error.

### Problem
- **JavaScript Error**: The clientside callback for sidebar resizing was causing a JavaScript error
- **Callback Issue**: The callback was trying to access undefined properties, causing the app to crash

### Solution
- **Removed Problematic Callback**: Removed the complex clientside callback that was causing the error
- **Simple JavaScript Approach**: Added a simple JavaScript snippet directly to the HTML layout
- **Maintained Functionality**: Sidebar resizing still works, but with a more stable implementation

### How It Works
- **Direct JavaScript**: The resize functionality is now handled by a simple script tag in the layout
- **DOM Ready**: Uses `DOMContentLoaded` event to ensure elements exist before attaching listeners
- **Error-Free**: No more complex Dash clientside callbacks that can cause undefined property errors

---

## [0.2.5] Expandable Sidebar and Interactive Features

- Date: 2025-01-13
- Author: AI assistant
- Context: User requested expandable sidebar and charts, plus fix for non-clickable suggested questions.

### Problem
1. **Non-clickable Suggested Questions**: The suggested questions appeared as buttons but weren't actually clickable
2. **Fixed Sidebar Size**: The chat sidebar had a fixed width and couldn't be resized
3. **Small Charts**: Charts within the chat were small and couldn't be expanded for better viewing

### Solution
- **Enhanced Suggested Questions**: Added proper CSS classes and styling to make suggested questions fully clickable with hover effects
- **Resizable Sidebar**: Added a drag handle on the left edge of the sidebar for resizing (300px to 800px range)
- **Expandable Charts**: Added expand buttons to charts with full-screen overlay functionality
- **Improved Styling**: Enhanced visual feedback for all interactive elements

### How It Works
- **Suggested Questions**: Now use `suggested-question-btn` CSS class with proper hover and active states
- **Sidebar Resizing**: Blue drag handle on the left edge allows users to resize the sidebar width
- **Chart Expansion**: Each chart has an expand button (⛶) that opens the chart in a full-screen overlay
- **Visual Feedback**: All interactive elements have smooth transitions and hover effects

---

## [0.2.4] Duplicate Callback Fix

- Date: 2025-01-13
- Author: AI assistant
- Context: Fixed duplicate callback output error that was preventing the application from running properly.

### Problem
- **Duplicate Callback Output Error**: Two callbacks were trying to output to the same `sidebar-chat-input.value`, causing a Dash error: "Output 0 (sidebar-chat-input.value) is already in use"

### Solution
- **Combined Callbacks**: Merged the `handle_suggested_question_click` callback into the main `handle_chat_interaction` callback
- **Single Input/Output**: Now all chat interactions (send, clear, analyze, suggested questions) are handled by one unified callback
- **Maintained Functionality**: All features work exactly the same, but without the duplicate output conflict

### How It Works
- The main callback now accepts inputs from both regular chat buttons and suggested question buttons
- Uses `dash.callback_context` to determine which button was clicked
- Handles suggested question clicks by extracting the question text and populating the input field
- Eliminates the duplicate output error while preserving all interactive features

---

## [0.2.3] Chart Display and Interactive Features

- Date: 2025-09-13
- Author: AI assistant
- Context: User feedback indicated that charts were being generated but not displayed, and requested interactive suggested questions.

### Problem
1. **Charts Not Displaying**: The chatbot was saying "Chart Generated" but charts weren't actually shown in the sidebar
2. **No Interactive Questions**: Users wanted clickable suggested follow-up questions to improve the chat experience
3. **Specific Beach Queries Not Working**: Queries like "how many exceeded days in 2024 for Albro beach?" were not matching correctly

### Implemented
**Chart Display System:**
- **Enhanced Message Bubbles**: Updated `_create_message_bubble()` to support chart display and suggested questions
- **Chart Component**: Added `_create_chart_display()` method to render Plotly charts within chat messages
- **Responsive Charts**: Charts are displayed with 300px height and responsive configuration
- **Chart Integration**: Charts are now properly passed from chatbot responses to the UI

**Interactive Suggested Questions:**
- **Smart Question Generation**: Added `_generate_suggested_questions()` method that creates contextual follow-up questions
- **Clickable Buttons**: Suggested questions are displayed as clickable buttons that populate the chat input
- **Contextual Suggestions**: Questions are tailored based on the query type (closures, exceedances, trends, etc.)
- **Callback Handling**: Added callback to handle suggested question clicks and populate the input field

**Improved Query Matching:**
- **Flexible Beach Matching**: Enhanced beach name matching to handle partial names (e.g., "Albro beach" matches "Albro Lake Beach")
- **Better Query Prioritization**: Reordered query matching logic to prioritize specific beach queries over general queries
- **Enhanced Pattern Recognition**: Added support for "exceeded" and "exceeding" variations in queries

**Specific Beach Query Support:**
- **Year + Beach Filtering**: Enhanced `_query_beach_data()` to handle year-specific beach queries
- **Exceedance Day Counting**: Added specific logic to count unique exceedance days for individual beaches
- **Detailed Beach Analysis**: Provides comprehensive statistics for specific beach queries

### How It Works
- **Chart Display**: When chatbot generates chart data, it's passed to `_create_message_bubble()` which renders the chart using `dcc.Graph`
- **Suggested Questions**: After each response, the system generates 5 relevant follow-up questions based on the query context
- **Interactive Flow**: Users can click suggested questions to automatically populate the chat input and continue the conversation
- **Smart Matching**: Beach names are matched flexibly, allowing users to use partial names like "Albro beach" instead of the full "Albro Lake Beach"

### Files Modified
- `src/chatbot.py`: Added suggested question generation and enhanced beach query handling
- `src/chat_sidebar.py`: Enhanced message bubbles with chart display and suggested questions
- `src/callbacks.py`: Added suggested question click handling and chart integration
- `VERSION`: Updated to 0.2.3
- `changes_history.md`: Added this entry

### Testing
- Charts now display properly in the sidebar
- Suggested questions appear after each response
- Clicking suggested questions populates the chat input
- Specific beach queries work correctly (e.g., "Albro beach 2024 exceedances")
- Flexible beach name matching handles partial names

## [0.2.2] Robustness and Correctness Improvements

- Date: 2025-09-13
- Author: AI assistant
- Context: Code review feedback identified several robustness and correctness issues in the chatbot implementation.

### Problem
The chatbot had several issues that could cause failures in production:
- Package imports would break when run as a script (relative imports)
- Hard-coded model name "gpt-4" not available in all environments
- NaN values counted as unique beaches in statistics
- Division by zero potential in rate calculations
- DATE column not guaranteed to be datetime type
- File logging could fail on read-only filesystems
- Year-over-year analysis summaries were unclear

### Implemented
**Robustness Improvements:**
- **Safe Imports**: Added fallback for relative/absolute imports to work both as package and script
- **Configurable Model**: Made OpenAI model configurable via `OPENAI_MODEL` environment variable (defaults to "gpt-4o-mini")
- **Safe Rate Calculations**: Added `_safe_rate()` helper method to prevent division by zero
- **Robust Date Handling**: Added defensive `pd.to_datetime()` conversion with error handling
- **Optional File Logging**: Made file logging optional to handle read-only filesystems (Docker/k8s)
- **NaN-Safe Counting**: Added `_n_beaches()` helper method using `dropna().nunique()`

**Correctness Fixes:**
- **Division by Zero Guards**: Replaced all manual rate calculations with safe helper method
- **Accurate Beach Counting**: Fixed all instances of `len(df['BEACH'].unique())` to exclude NaN values
- **Improved Summaries**: Enhanced year-over-year analysis with clearer best/worst/most recent year information
- **Clean Imports**: Removed unused imports (base64, json, plotly.graph_objects)

**Code Quality:**
- Added comprehensive error handling for file operations
- Improved logging with graceful degradation
- Enhanced trend analysis with more descriptive summaries
- Better separation of concerns with helper methods

### How It Works
- **Import Safety**: Uses try/except to handle both package and script execution contexts
- **Model Flexibility**: Reads model from environment or uses sensible default
- **Calculation Safety**: All rate calculations use `_safe_rate(numerator, denominator)` helper
- **Data Integrity**: DATE column is always converted to datetime, beach counts exclude NaN
- **Deployment Ready**: File logging fails gracefully, works in containerized environments

### Files Modified
- `src/chatbot.py`: Complete robustness overhaul with safe calculations and imports
- `VERSION`: Updated to 0.2.2
- `changes_history.md`: Added this entry

### Testing
- All existing functionality preserved
- Division by zero scenarios handled gracefully
- NaN values properly excluded from counts
- Model configuration works with environment variables
- File logging works in both writable and read-only environments

# Change Log

## [0.1.0] Dash dashboard scaffold for Halifax beach water quality

- Date: 2025-09-11
- Author: AI assistant
- Context: Source dataset `Beach_Water_Quality_3154524762510604513.csv` with fields `BEACH_NAME`, `BEACH_SAMPLE_NAME`, `SAMPLING_DATE`, `YEAR`, `REPORT_VALUE`, `UNITS`, `GEOMETRIC_MEAN_VALUE`, thresholds, `BEACH_CLOSURE_FLAG`, `CATEGORY_TYPE`.

### Problem
Exploring Halifax beach water quality requires interactive, lightweight analytics to:
- Understand trends, exceedances, and closures across beaches and seasons.
- Assess regulatory compliance versus single-sample (70 CFU/100mL) and geometric mean (35 CFU/100mL) thresholds.
- Communicate safety metrics (e.g., % safe swimming days) and identify higher-risk beaches.
The current project has only the CSV and no application for analysis, mapping, or reporting. No versioning or documented change process exists yet.

### Implemented
Implemented a multi-page Dash app (Plotly + Flask) with:
- A reusable data prep module to parse dates, validate units, and derive features:
  - Temporal keys: year, month, week, season (May–Sep default).
  - Binary flags: single-sample exceed (`REPORT_VALUE > 70`), geometric-mean exceed (`GM > 35`).
  - Rolling geometric mean over a configurable window (N samples within M days).
  - Closure run detection and duration from `BEACH_CLOSURE_FLAG`.
  - Safe swimming day metric.
- Config-driven thresholds in `config.yaml`: single_sample_threshold=70, gm_threshold=35, gm_window_samples=5, gm_window_days=30, swim_season_months=[5,6,7,8,9].
- Pages (initial):
  - Overview: KPI tiles (exceed %s, # closures, avg closure duration, % safe days, # samples), weekly trends, top-5 cleanest/riskier.
  - Beach Detail: interactive time series with thresholds, rolling GM, monthly boxplots, latest samples table.
  - Compliance: % samples >70 and % GM>35 by beach/year, closures vs exceedances correlation, failing beaches table.
  - Risk & Seasonality and Map to be added in a later iteration.
- Performance: cached load and pre-aggregations for daily/weekly/seasonal summaries; downsampling for long series.
- Versioning: created `VERSION` (0.1.0) displayed in navbar; added `changes_history.md`.

### How and Why This Works
- Dash provides a lightweight, Python-native way to build interactive web dashboards with Plotly visual quality and Flask routing.
- Centralized preprocessing standardizes thresholds and derived metrics to keep charts consistent and performant; caching avoids recomputation.
- Multi-page structure cleanly separates Overview, Detail, Compliance, and Seasonality, supporting both expert analysis and public communication use cases.
- Configurable thresholds and swim season allow easy policy adjustments without code changes.
- Versioning and documented changes ensure reproducibility, clear iteration history, and compliance with the requested governance process.

## [0.1.1] Documentation: Add README

- Date: 2025-09-11
- Author: AI assistant

### Problem
The project lacked a README, making it harder to run the app, understand features, and reproduce the environment.

### Suggested Fix
Add a concise `README.md` covering features, quick start (venv and --user installs), data requirements, configuration, structure, and notes.

### How and Why This Works
A clear README reduces setup friction, improves maintainability, and enables collaborators to run and extend the dashboard quickly.

## [0.1.2] Overview: All-lakes time series + Active page color

- Date: 2025-09-11
- Author: AI assistant

### Problem
- The Overview page lacked a single aggregated trend line to summarize Enterococci levels across all lakes.
- The active page in the navbar did not have distinct styling, reducing navigational clarity.

### Fix
- Added an "All Lakes Weekly Median" time series chart on Overview using weekly median of `REPORT_VALUE` across all beaches, with a threshold line at 70 CFU/100mL.
- Clarified the existing multi-line chart title to indicate it shows values by beach.
- Styled the active navbar link with distinct color and underline; enabled active state in links.
 - Added a new closures diagram (bar chart of `BEACH_CLOSURE_FLAG=1` counts) on the Compliance page.

### Why It Works
- The aggregated chart highlights city-wide trends without beach-level noise, improving communication and monitoring.
- Clear active-page styling improves UX and wayfinding.

## [0.1.3] Add page descriptions and formulas; clarify year coloring

- Date: 2025-09-11
- Author: AI assistant

### Problem
Users found the Compliance page unclear (YEAR used as color) and wanted on-page explanations and formulas for metrics.

### Fix
- Added explanatory descriptions to Overview, Beach Detail, and Compliance pages.
- Documented formulas for exceedance rates and weekly median; clarified that bar colors encode YEAR on Compliance.

### Why It Works
Inline context helps interpret visuals without referring to external docs, improving clarity and reducing confusion.

## [0.1.4] Compliance: YEAR filter + days charts

- Date: 2025-09-11
- Author: AI assistant

### Problem
YEAR as color cluttered the chart and did not support focused analysis. Also requested absolute counts in days.

### Fix
- Added a YEAR dropdown filter (default latest) and removed color-by-year.
- Exceedance charts now reflect the selected year only.
- Added two day-count charts: days with single-sample exceedance and days with closures.

### Why It Works
This improves clarity and allows targeted analysis. Day counts communicate real-world impact alongside percentages.

## [0.2.0] AI Chatbot Integration for Chart Interpretation and Creation

- Date: 2025-01-27
- Author: AI assistant

### Problem
Users need an intelligent way to interpret existing charts and create new visualizations based on their specific questions about Halifax beach water quality data. The current dashboard provides static views but lacks an interactive AI assistant to help users understand patterns, ask questions, and generate custom analyses.

### Suggested Fix
Implement an AI-powered chatbot using OpenAI's API that can:
- Interpret and explain existing charts and data patterns
- Generate new charts and tables based on user requests
- Provide contextual insights about water quality trends and compliance
- Support natural language queries about the dataset

### How and Why This Works
- OpenAI integration provides natural language understanding for complex data queries
- Chart interpretation uses existing data and chart functions to provide context-aware explanations
- Dynamic chart creation leverages the existing chart library with AI-generated parameters
- Chat interface allows iterative exploration and refinement of analyses
- This transforms the static dashboard into an interactive analytical tool

## [0.2.1] Persistent AI Chat Sidebar with Contextual Chart Analysis

- Date: 2025-01-27
- Author: AI assistant

### Problem
The standalone AI Assistant page required users to navigate away from their current analysis to get AI help. Users needed contextual AI assistance that could interpret the specific charts and data they were currently viewing on any page.

### Fix
Implemented a persistent AI chat sidebar that:
- Appears on all pages via a floating toggle button
- Automatically detects and analyzes the current page's charts and data
- Provides contextual AI responses based on the specific chart being viewed
- Maintains conversation history while switching between pages
- Includes quick "Analyze Chart" button for instant chart interpretation

### How and Why This Works
- Chat sidebar component integrates with all existing pages without disrupting their functionality
- Chart context is automatically passed to the AI based on current page state (selected beach, year filter, etc.)
- AI responses are enhanced with specific chart information (title, data summary, active filters)
- Floating button provides easy access without cluttering the interface
- Contextual analysis makes AI assistance more relevant and useful for users


