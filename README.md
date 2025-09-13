# Halifax Lakes Water Quality Dashboard

A comprehensive, interactive Dash application for analyzing Halifax Lakes water quality data with AI-powered insights and visualizations.

![Version](https://img.shields.io/badge/version-0.2.3-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

## 🌊 Overview

This dashboard provides a complete solution for analyzing Halifax Lakes water quality data, featuring interactive visualizations, compliance monitoring, and an AI-powered assistant for intelligent data exploration.

## ✨ Features

### 📊 **Interactive Dashboard Pages**
- **Overview**: Key performance indicators, city-wide trends, and summary statistics
- **Beach Detail**: Interactive time series analysis for individual beaches
- **Compliance**: Regulatory compliance analysis with exceedance rates and closure tracking
- **AI Assistant**: Intelligent chatbot for data exploration and chart generation

### 🤖 **AI-Powered Analysis**
- **Natural Language Queries**: Ask questions in plain English
- **Chart Interpretation**: Get AI explanations of existing visualizations
- **Dynamic Chart Creation**: Generate custom charts through conversation
- **Interactive Suggestions**: Clickable follow-up questions for seamless exploration
- **Contextual Insights**: Smart analysis based on current chart context

### 📈 **Advanced Visualizations**
- **Time Series Charts**: Track water quality trends over time
- **Compliance Metrics**: Visualize exceedance rates and regulatory thresholds
- **Beach Comparisons**: Compare performance across different locations
- **Seasonal Analysis**: Understand seasonal patterns in water quality
- **Interactive Charts**: Zoom, pan, and explore data points

### 🔧 **Robust Data Processing**
- **Flexible Data Loading**: Handles various CSV formats and column names
- **Automatic Data Validation**: Ensures data integrity and consistency
- **Derived Metrics**: Calculates exceedance rates, closure days, and safety metrics
- **Error Handling**: Graceful handling of missing or invalid data

## 🚀 Quick Start

### 1. **Installation**

#### Option A: Virtual Environment (Recommended)
```bash
# Create virtual environment
py -3 -m venv .venv

# Activate virtual environment
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Windows Command Prompt:
.\.venv\Scripts\activate.bat
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
```

#### Option B: User Installation
```bash
py -m pip install --user -r requirements.txt
```

### 2. **Configure AI Assistant (Optional)**

Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini  # Optional: specify model (default: gpt-4o-mini)
```

**Note**: The AI Assistant works without an API key using built-in data querying, but provides enhanced responses with OpenAI integration.

### 3. **Run the Application**
```bash
python app.py
```

Open your browser to `http://127.0.0.1:8050`

## 📁 Project Structure

```
halifax_lakes_water_quality/
├── app.py                          # Main Dash application
├── requirements.txt                # Python dependencies
├── config.yaml                     # Configuration settings
├── VERSION                         # Application version
├── changes_history.md              # Detailed change log
├── .env                           # Environment variables (create this)
├── .gitignore                     # Git ignore rules
├── README.md                      # This file
├── Beach_Water_Quality_*.csv      # Data file (place in root)
├── pages/                         # Dashboard pages
│   ├── overview.py                # Overview dashboard
│   ├── beach.py                   # Beach detail analysis
│   ├── compliance.py              # Compliance monitoring
│   └── chatbot.py                 # AI Assistant page
├── src/                          # Core modules
│   ├── prep.py                   # Data preparation and loading
│   ├── charts.py                 # Chart generation functions
│   ├── chatbot.py                # AI chatbot service
│   ├── chat_sidebar.py           # Chat sidebar component
│   └── callbacks.py              # Dash callbacks
└── assets/                       # Static assets
    └── custom.css                # Custom styling
```

## 🎯 AI Assistant Capabilities

### **Natural Language Queries**
Ask questions in plain English and get intelligent responses:

- **Specific Queries**: "How many beach closures happened in 2024?"
- **Beach Analysis**: "What's the exceedance rate for Albro Lake Beach?"
- **Trend Analysis**: "Show me water quality trends over time"
- **Comparisons**: "Which beaches have the highest closure rates?"
- **Year-Specific**: "How many exceeded days in 2023 for Kearney Lake?"

### **Interactive Features**
- **Chart Display**: See generated charts directly in the chat
- **Suggested Questions**: Click pre-generated follow-up questions
- **Context Awareness**: AI understands current chart context
- **Smart Matching**: Flexible beach name matching (e.g., "Albro beach" → "Albro Lake Beach")

### **Example Conversations**
```
User: "How many exceeded days in 2024 for Albro beach?"
AI: "For Albro Lake Beach in 2024: 62 total exceedance events (samples > 70 CFU/100mL) occurring on 10 unique days."
[Chart displayed showing exceedance rates]
[Suggested questions appear]

User: "Which beaches are most problematic?"
AI: "Based on the data, Albro Lake Beach has the highest exceedance rate at 68.7%, followed by Kearney Lake Beach at 53.2%."
[Chart displayed showing beach rankings]
```

## 📊 Data Requirements

### **CSV File Format**
Place your data file in the project root with the following expected columns:

| Column | Description | Example |
|--------|-------------|---------|
| `BEACH_NAME` | Beach identifier | "Albro Lake Beach" |
| `BEACH_SAMPLE_NAME` | Sample identifier | "ALBRO_001" |
| `SAMPLING_DATE` | Date of sampling | "2024-06-15" |
| `YEAR` | Year of sampling | 2024 |
| `REPORT_VALUE` | Enterococci level | 45.2 |
| `UNITS` | Measurement units | "CFU/100mL" |
| `GEOMETRIC_MEAN_VALUE` | Geometric mean | 38.7 |
| `BEACH_CLOSURE_FLAG` | Closure indicator | 1 or 0 |
| `CATEGORY_TYPE` | Sample category | "Routine" |

### **Data Processing**
The application automatically:
- Converts dates to proper datetime format
- Calculates derived metrics (exceedance flags, safety days)
- Handles missing or invalid data gracefully
- Creates temporal features (year, month, season)

## ⚙️ Configuration

### **config.yaml**
```yaml
# Regulatory thresholds
single_sample_threshold: 70      # CFU/100mL
geometric_mean_threshold: 35     # CFU/100mL

# Geometric mean calculation
gm_window_samples: 5             # Number of samples
gm_window_days: 30               # Time window in days

# Swim season definition
swim_season_months: [5, 6, 7, 8, 9]  # May through September

# Column mappings
date_column: "SAMPLING_DATE"
beach_column: "BEACH_NAME"
closure_column: "BEACH_CLOSURE_FLAG"
```

### **Environment Variables**
```env
# OpenAI Configuration
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini

# Optional: Custom model settings
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=1000
```

## 🔧 Technical Details

### **Dependencies**
- **Dash**: Web application framework
- **Plotly**: Interactive visualizations
- **Pandas**: Data manipulation and analysis
- **OpenAI**: AI-powered analysis (optional)
- **Python-dotenv**: Environment variable management

### **Architecture**
- **Modular Design**: Separate modules for data, charts, and AI
- **Responsive UI**: Bootstrap-based responsive design
- **Error Handling**: Comprehensive error handling and logging
- **Performance**: Optimized data processing and caching

### **Browser Compatibility**
- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## 🐛 Troubleshooting

### **Common Issues**

#### **Charts Not Displaying**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check browser console for JavaScript errors
- Verify data file is in the correct location

#### **AI Assistant Not Working**
- Check if `.env` file exists with valid `OPENAI_API_KEY`
- Verify API key has sufficient credits
- Check terminal for error messages

#### **Data Loading Errors**
- Verify CSV file format and column names
- Check `config.yaml` column mappings
- Ensure data file is in project root directory

#### **Performance Issues**
- Use virtual environment for better performance
- Close other applications to free up memory
- Consider reducing dataset size for testing

### **Getting Help**
1. Check the terminal output for error messages
2. Review the `changes_history.md` for recent updates
3. Ensure all dependencies are up to date
4. Verify data file format matches requirements

## 📈 Version History

### **v0.2.3** (Current)
- ✅ Chart display in chat sidebar
- ✅ Interactive suggested questions
- ✅ Enhanced beach query matching
- ✅ Flexible beach name recognition
- ✅ Improved error handling

### **v0.2.2**
- ✅ Robustness improvements
- ✅ Division by zero protection
- ✅ Configurable OpenAI model
- ✅ Safe import handling
- ✅ Enhanced logging

### **v0.2.1**
- ✅ Persistent AI chat sidebar
- ✅ Contextual chart analysis
- ✅ Global chart context management

### **v0.2.0**
- ✅ AI Assistant integration
- ✅ OpenAI API support
- ✅ Natural language queries

### **v0.1.0**
- ✅ Initial dashboard implementation
- ✅ Multi-page navigation
- ✅ Basic visualizations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes
4. Update tests and documentation
5. Commit your changes: `git commit -m 'Add feature'`
6. Push to the branch: `git push origin feature-name`
7. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Halifax Regional Municipality for providing water quality data
- OpenAI for AI capabilities
- Plotly for interactive visualizations
- Dash community for framework support

## 📞 Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the change log for recent updates

---

**Made with ❤️ for Halifax water quality monitoring**