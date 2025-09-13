# Halifax Lakes Water Quality Dashboard

A comprehensive, interactive Dash application for analyzing Halifax beach water quality data with AI-powered insights and visualizations.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Dash](https://img.shields.io/badge/Dash-2.17.1-green.svg)](https://dash.plotly.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🌊 Overview

This dashboard provides comprehensive analysis of Halifax Lakes water quality data, featuring interactive visualizations, compliance monitoring, and an AI-powered assistant for intelligent data exploration.

## ✨ Features

### 📊 **Multi-Page Dashboard**
- **Overview**: KPIs, trends, and city-wide water quality metrics
- **Beach Detail**: Interactive time series analysis for individual beaches
- **Compliance**: Regulatory compliance analysis with exceedance rates
- **AI Assistant**: Intelligent chatbot for data exploration and chart generation

### 🤖 **AI-Powered Analysis**
- **Chart Interpretation**: Ask questions about existing charts and get AI explanations
- **Dynamic Chart Creation**: Generate custom visualizations using natural language
- **Interactive Questions**: Clickable suggested follow-up questions
- **Data Insights**: Contextual analysis of water quality trends and patterns
- **Smart Query Processing**: Handles natural language queries about specific beaches, years, and metrics

### 📈 **Advanced Visualizations**
- Interactive time series charts
- Bar charts for exceedance rates and closure counts
- Trend analysis with year-over-year comparisons
- Responsive design with mobile support

### 🔧 **Robust Architecture**
- Production-ready with comprehensive error handling
- Configurable thresholds and parameters
- Flexible data import and processing
- Version tracking and change logging

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- OpenAI API key (for AI Assistant features)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/jpashami/halifax_lakes_water_quality.git
   cd halifax_lakes_water_quality
   ```

2. **Create a virtual environment (Recommended)**
   ```bash
   # Windows PowerShell
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   .\.venv\Scripts\python -m pip install --upgrade pip
   .\.venv\Scripts\pip install -r requirements.txt
   
   # Linux/Mac
   python3 -m venv .venv
   source .venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Configure OpenAI API**
   
   Create a `.env` file in the project root:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_MODEL=gpt-4o-mini  # Optional: defaults to gpt-4o-mini
   ```

4. **Run the application**
   ```bash
   python app.py
   ```
   
   Open your browser to `http://127.0.0.1:8050`

## 📁 Project Structure

```
halifax_lakes_water_quality/
├── app.py                 # Main Dash application
├── pages/                 # Dashboard pages
│   ├── overview.py       # KPIs and trends overview
│   ├── beach.py          # Beach detail analysis
│   ├── compliance.py     # Compliance monitoring
│   └── chatbot.py        # AI Assistant interface
├── src/                  # Core modules
│   ├── prep.py          # Data loading and preprocessing
│   ├── charts.py        # Plotly chart generation
│   ├── chatbot.py       # AI chatbot service
│   ├── chat_sidebar.py  # Chat UI components
│   └── callbacks.py     # Dash callbacks
├── assets/              # Static assets
│   └── custom.css       # Custom styling
├── config.yaml          # Configuration settings
├── requirements.txt     # Python dependencies
├── VERSION             # Semantic version
├── changes_history.md  # Change log
└── README.md          # This file
```

## 📊 Data Format

The application expects a CSV file with the following structure:

| Column | Description | Example |
|--------|-------------|---------|
| `BEACH_NAME` | Beach identifier | "Albro Lake Beach" |
| `BEACH_SAMPLE_NAME` | Sample identifier | "ALBRO_001" |
| `SAMPLING_DATE` | Date of sampling | "2024-06-15" |
| `YEAR` | Year of sampling | 2024 |
| `REPORT_VALUE` | Enterococci level | 45.2 |
| `UNITS` | Measurement units | "CFU/100mL" |
| `GEOMETRIC_MEAN_VALUE` | Geometric mean | 38.7 |
| `BEACH_CLOSURE_FLAG` | Closure status | 1 (closed) / 0 (open) |
| `CATEGORY_TYPE` | Sample category | "Routine" |

## ⚙️ Configuration

Edit `config.yaml` to customize:

```yaml
# Regulatory thresholds
single_sample_threshold: 70      # CFU/100mL
geometric_mean_threshold: 35     # CFU/100mL

# Geometric mean calculation
gm_window_samples: 5             # Number of samples
gm_window_days: 30               # Time window in days

# Swim season definition
swim_season_months: [5, 6, 7, 8, 9]  # May to September

# Column mappings
date_column: "SAMPLING_DATE"
beach_column: "BEACH_NAME"
closure_column: "BEACH_CLOSURE_FLAG"
```

## 🤖 AI Assistant Features

The AI Assistant provides intelligent analysis capabilities:

### **Natural Language Queries**
- "How many beach closures happened in 2024?"
- "What's the worst performing beach?"
- "Show me trends over time"
- "How many exceeded days in 2024 for Albro beach?"

### **Interactive Features**
- **Chart Display**: Visual charts embedded in chat responses
- **Suggested Questions**: Clickable follow-up questions
- **Contextual Analysis**: AI understands current chart context
- **Smart Matching**: Flexible beach name recognition

### **Example Interactions**

**User**: "How many exceeded days in 2024 for Albro beach?"
**AI Response**: 
- Summary: "For Albro Lake Beach in 2024: 62 total exceedance events occurring on 10 unique days"
- Chart: Bar chart showing exceedance rates
- Suggested Questions: 
  - "What's the exceedance rate for Albro Lake Beach?"
  - "Show me trends for Albro Lake Beach over time"
  - "Compare Albro Lake Beach to other beaches"

## 🔧 Advanced Features

### **Robust Error Handling**
- Graceful degradation when OpenAI API is unavailable
- Safe division by zero protection
- Flexible import handling for different environments
- Comprehensive logging and debugging

### **Performance Optimizations**
- Efficient data processing with pandas
- Cached chart generation
- Responsive UI with loading states
- Optimized query matching algorithms

### **Deployment Ready**
- Docker-friendly configuration
- Environment variable support
- Optional file logging
- Production-grade error handling

## 📈 Version History

- **v0.2.3**: Chart display, interactive questions, enhanced query matching
- **v0.2.2**: Robustness improvements, error handling, mathematical correctness
- **v0.2.1**: Persistent AI chat sidebar with contextual analysis
- **v0.2.0**: AI chatbot integration with OpenAI API
- **v0.1.0**: Initial dashboard with basic visualizations

See [changes_history.md](changes_history.md) for detailed changelog.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Halifax Regional Municipality for providing water quality data
- Plotly Dash team for the excellent framework
- OpenAI for AI capabilities
- The open-source community for various dependencies

## 📞 Support

For questions, issues, or contributions:
- Create an [Issue](https://github.com/jpashami/halifax_lakes_water_quality/issues)
- Check the [changelog](changes_history.md) for recent updates
- Review the configuration options in `config.yaml`

---

**Made with ❤️ for Halifax water quality monitoring**