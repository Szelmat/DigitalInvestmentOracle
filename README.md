# Digital Investment Oracle

A Streamlit-based web application for stock analysis and investment recommendations. This app combines real-time financial data from yfinance with multi-factor analysis using local Ollama models.

**Created by:** Máté Ködöböcz, Máté Széles

## Features

- **Search for stock tickers** (e.g., NVDA, AAPL)
- **View company information** including long name, current price, moving averages, and historical charts
- **Real-time stock price charts** with configurable timeframes (Last Week, Last Month, Last Year)
- **Fetch real financial headlines** via finnhub API
- **Sentiment analysis** using FinBERT for news sentiment scoring
- **Multi-agent AI analysis** powered by local Ollama LLM:
  - 📊 **Macro Agent** - Analyzes macroeconomic factors (interest rates, inflation, risk sentiment)
  - 📈 **Technical Agent** - Analyzes price trends, volatility, support/resistance levels
  - 💰 **Financial Agent** - Analyzes valuation, profitability, and financial health
  - 📰 **Sentiment Agent** - Interprets news sentiment and market impact
  - 🎯 **Manager Agent** - Synthesizes all analyses into final BUY/HOLD/SELL recommendations
- **Clean, responsive UI** built with Streamlit

## Prerequisites

- **Python 3.10 or higher**
- **pip** (Python package manager)
- **Ollama** (for running local LLM models)
  - Download from https://ollama.ai/
  - Requires llama3 model (pulled automatically on first use)

## Installation & Setup

### Step 1: Install Ollama

1. **Download Ollama** from https://ollama.ai/
2. **Install and start the Ollama service** according to your OS instructions
3. **Pull the llama3 model:**
   ```bash
   ollama pull llama3
   ```
4. **Start Ollama server** (usually runs in background):
   ```bash
   ollama serve
   ```
   The Ollama API will be available at `http://localhost:11434`

### Step 2: Setup Python Environment (Linux or Windows)

#### On Linux:

1. **Clone or navigate to the repository:**

   ```bash
   cd digital_investment_oracle
   ```

2. **Create a virtual environment:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**

   ```bash
   streamlit run main.py
   ```

   The app will be available at `http://localhost:8501`

#### On Windows:

1. **Clone or navigate to the repository:**

   ```cmd
   cd digital_investment_oracle
   ```

2. **Create a virtual environment:**

   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies:**

   ```cmd
   pip install -r requirements.txt
   ```

4. **Run the application:**

   ```cmd
   streamlit run main.py
   ```

   The app will be available at `http://localhost:8501`

## Project Structure

```
digital_investment_oracle/
├── main.py                 # Main Streamlit application
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── PROJECT_PLAN.md         # Project planning document
├── OLLAMA_SETUP.md         # Ollama setup guide
├── agents/
│   └── agents.py           # Multi-agent LLM analysis pipeline
├── market/
│   ├── lookup.py           # Stock ticker lookup module
│   └── ticker_table.py     # Ticker information and chart display
├── news/
│   ├── __init__.py
│   ├── headlines.py        # Finnhub news headlines module
│   └── sentiment.py        # Sentiment analysis tools
└── gui/
    └── sidebar.py          # Streamlit sidebar configuration
```

## Application Flow

The following diagram illustrates how the Digital Investment Oracle application works:

![Digital Investment Oracle Usage Flow](out/app_flowchart/Digital%20Investment%20Oracle%20Usage%20Flow.svg)

## Usage

1. **Ensure Ollama is running:**
   - In a terminal, run: `ollama serve`
   - Ollama must be running before using the agent analysis features

2. **Configure finnhub API key (Optional)**
   - In the Streamlit sidebar, enter your finnhub API key in the "Configuration" section
   - Get a free API key from https://finnhub.io/
   - Without an API key, the app will use fallback headlines
   - You can also set the `FINNHUB_API_KEY` environment variable to auto-load your key

3. **Enter a ticker symbol** in the "Stock Ticker" input field (e.g., NVDA, AAPL)

4. **View ticker information:**
   - Company name and current price
   - Moving averages and historical price data
   - Historical price chart with selectable timeframe

5. **Click the "Analyze" button** to run the full agent analysis pipeline:
   - **Macro Analysis** - Evaluates macroeconomic conditions
   - **Technical Analysis** - Analyzes price trends and technical indicators
   - **Financial Analysis** - Assesses company fundamentals
   - **Sentiment Analysis** - Scores news sentiment using FinBERT
   - **Final Recommendation** - Manager agent synthesizes all analyses into BUY/HOLD/SELL recommendation

6. **View recent headlines:**
   - Real financial news from finnhub (if API key is configured)
   - Sample headlines displayed if API key is not available

## Configuration

### finnhub API Key (Optional)

The app includes optional support for real financial headlines via the finnhub API:

**Getting an API Key:**

1. Visit https://finnhub.io/ and sign up for a free account
2. Copy your API key from the dashboard

**Setting Your API Key:**

**Option 1: Use the Streamlit Sidebar (Recommended)**

- Open the app and find the "⚙️ Configuration" section in the sidebar
- Paste your API key in the "Enter your finnhub API key" field
- The key will be stored in the session

**Option 2: Use Environment Variable**

- Create a `.env` file in the project directory:
  ```bash
  cp .env.example .env
  ```
- Edit `.env` and add your finnhub key:
  ```bash
  FINNHUB_API_KEY=your_api_key_here
  ```
- Source the file before running the app:
  ```bash
  source .env
  streamlit run main.py
  ```

**Option 3: Set Environment Variable Directly**

```bash
export FINNHUB_API_KEY=your_api_key_here
streamlit run main.py
```

**Fallback Behavior:**

- If no API key is provided, the app automatically displays sample headlines
- The app remains fully functional without an API key
- Real headlines are only fetched when a valid API key is configured

### Streamlit Configuration (Optional)

You can customize Streamlit behavior by setting environment variables:

```bash
export STREAMLIT_SERVER_HEADLESS=true
export STREAMLIT_SERVER_RUNONSAVE=true
```

## Troubleshooting

### Ollama Issues

- **Ollama service not running:** Make sure Ollama is running by executing `ollama serve` in a terminal
- **Connection refused:** Verify Ollama is listening on `http://localhost:11434`
- **Model not found:** Ensure llama3 model is pulled with `ollama pull llama3`
- **Agent analysis not working:** Check that both Ollama is running and LangChain packages are installed (`pip install -r requirements.txt`)

### Linux

- **Virtual environment not activating:** Make sure you're using `source venv/bin/activate` and you're in the project directory
- **Permission denied errors:** Ensure you have read/write permissions in the project directory

### Windows

- **Python not recognized:** Add Python to your PATH or use `python` instead of `python3`
- **Virtual environment issues:** Try running Command Prompt as Administrator
- **Ollama on Windows:** Ollama installs as a service; check taskbar or run `ollama serve` if not running

### Both Platforms

- **Port 8501 already in use:** Change the port with:
  ```bash
  streamlit run main.py --server.port 8502
  ```
- **Module not found errors:** Ensure all dependencies are installed: `pip install -r requirements.txt`
- **Sentiment analysis errors:** Make sure torch and transformers are properly installed for FinBERT

## Dependencies

Key dependencies include:

**Web Framework & UI:**

- **streamlit** - Interactive web app framework
- **pillow** - Image processing for charts

**Financial Data:**

- **yfinance** - Real-time financial data from Yahoo Finance
- **finnhub-python** - Financial news headlines from finnhub API
- **pandas** - Data manipulation and analysis

**AI & Machine Learning:**

- **torch** & **torchvision** - Deep learning framework
- **transformers** - Pre-trained models (FinBERT for sentiment analysis)
- **langchain-core** & **langchain-community** - LLM orchestration for agent pipelines

**Other:**

- **beautifulsoup4** - Web scraping
- **requests** - HTTP library
- Additional supporting libraries (see requirements.txt for complete list)

**External Services:**

- **Ollama** - Local LLM runtime for running llama3 model
- **finnhub API** - Financial news source (optional)

## Development Notes

- **Ollama Integration:** The app requires Ollama to be running for agent analysis features. See [OLLAMA_SETUP.md](OLLAMA_SETUP.md) for detailed setup
- **Session State:** Uses Streamlit's session state to persist selected ticker, analysis results, and API keys across reruns
- **Agent Architecture:** Multi-agent pipeline coordinated by the manager agent to synthesize analyses
  - Individual agents: macro, technical, financial, sentiment
  - Each agent receives specialized prompts and relevant data
  - Manager agent synthesizes outputs into final recommendation
- **Lazy Initialization:** Ollama connection and model chains are initialized on first use (lazy loading)
- **Sentiment Analysis:** Uses FinBERT (fine-tuned BERT for financial sentiment) for news headline analysis
- **Market Data:** Ticker lookups via yfinance, news via finnhub-python SDK with fallback support
- **Configuration:** Managed by config.py which reads environment variables

## Contributing

When making changes:

1. Test locally with Ollama running
2. Test agent analysis with different tickers and time periods
3. Ensure sentiment analysis works correctly
4. Update documentation if adding new features
5. Ensure dependencies are added to `requirements.txt`
6. Follow the agent-based architecture patterns when extending functionality

## Support

For issues or questions:

- Check the Streamlit documentation: https://docs.streamlit.io/
- Check yfinance documentation: https://github.com/ranaroussi/yfinance
- Check finnhub documentation: https://finnhub.io/docs/api
- Check Ollama documentation: https://ollama.ai/
- Check LangChain documentation: https://python.langchain.com/
- Check FinBERT documentation: https://github.com/ProsusAI/finBERT
- Ensure your Python version is 3.10 or higher
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Verify Ollama is running: `ollama serve`
