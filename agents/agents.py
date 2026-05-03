import torch
import yfinance as yf

from functools import lru_cache
from typing import Dict, List
import warnings

from transformers import AutoTokenizer, AutoModelForSequenceClassification

try:
    from langchain_community.chat_models import ChatOllama
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    warnings.warn("LangChain packages not installed. Install with: pip install -r requirements.txt")

llm = None
_chains_initialized = False

def initialize_ollama():
    global llm
    if llm is not None:
        return True
    
    if not LANGCHAIN_AVAILABLE:
        warnings.warn("LangChain not available. Cannot initialize Ollama.")
        return False
    
    try:
        llm = ChatOllama(
            model="llama3",
            temperature=0,
            base_url="http://localhost:11434"
        )
        _ = llm.invoke("test")
        return True
    except Exception as e:
        warnings.warn(f"Ollama initialization failed: {e}\n"
                     f"Make sure Ollama is running: ollama serve\n"
                     f"Setup guide: See OLLAMA_SETUP.md")
        return False

@lru_cache(maxsize=1)
def load_finbert_model():
    tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
    model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")
    model.eval()
    return tokenizer, model


def analyze_sentiment(headlines: List[str]) -> Dict:
    tokenizer, model = load_finbert_model()

    negative_count = 0
    results = []

    for text in headlines:
        inputs = tokenizer(text, return_tensors="pt", truncation=True)

        with torch.no_grad():
            logits = model(**inputs).logits

        probs = torch.softmax(logits, dim=1).squeeze().tolist()

        labels = [model.config.id2label[i] for i in range(len(probs))]
        scores = dict(zip(labels, probs))

        is_negative = scores.get("negative", 0) > 0.5
        if is_negative:
            negative_count += 1

        results.append({
            "headline": text,
            "scores": scores,
            "is_negative": is_negative
        })

    total = len(results)
    neg_ratio = negative_count / total if total else 0

    if neg_ratio >= 0.3:
        decision = "SELL"
    elif neg_ratio <= 0.1:
        decision = "BUY"
    else:
        decision = "HOLD"

    return {
        "decision": decision,
        "negative_ratio": neg_ratio,
        "details": results
    }

def get_stock_data(ticker, period="1y"):
    stock = yf.Ticker(ticker)
    info = stock.info
    
    hist = stock.history(period=period)
    
    return {
        "price": info.get("currentPrice"),
        "pe": info.get("trailingPE"),
        "market_cap": info.get("marketCap"),
        "history": hist
    }

def get_news_headlines(ticker):
    return [
        f"{ticker} beats earnings expectations",
        f"{ticker} faces regulatory pressure",
        f"Analysts upgrade {ticker}",
        f"{ticker} stock falls after weak guidance"
    ]


def sentiment_tool(ticker):
    headlines = get_news_headlines(ticker)
    return analyze_sentiment(headlines)

output_parser = None
macro_chain = None
technical_chain = None
financial_chain = None
news_chain = None
manager_chain = None


def create_chain(system_prompt: str):
    if not LANGCHAIN_AVAILABLE or llm is None:
        return None
    
    if output_parser is None or True:
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}")
        ])
        return prompt | llm | StrOutputParser()
    return None


def initialize_chains():
    global macro_chain, technical_chain, financial_chain, news_chain, manager_chain, _chains_initialized
    
    if _chains_initialized or llm is None:
        return
    
    if not LANGCHAIN_AVAILABLE:
        warnings.warn("LangChain not available, chains cannot be initialized.")
        return
    
    try:
        macro_chain = create_chain(
            "You are a macroeconomic analyst. Analyze interest rates, inflation, GDP and market sentiment."
        )
        technical_chain = create_chain(
            "You are a technical analyst. Analyze trend, RSI, MACD, and support/resistance."
        )
        financial_chain = create_chain(
            "You are a fundamental analyst. Analyze valuation, profitability, and financial health."
        )
        news_chain = create_chain(
            "You are a sentiment analyst. Interpret FinBERT sentiment output and explain market impact."
        )
        manager_chain = create_chain(
            "You are a portfolio manager. Combine all analyses and give a final decision: BUY, HOLD, or SELL with reasoning."
        )
        _chains_initialized = True
    except Exception as e:
        warnings.warn(f"Failed to initialize chains: {e}")

def run_analysis_streaming(ticker: str, period: str = "1y"):
    ollama_available = initialize_ollama()
    if not ollama_available:
        yield ("error", "Ollama not available. Please start Ollama service and ensure llama3 model is pulled.")
        return
    
    initialize_chains()
    
    if macro_chain is None:
        yield ("error", "LangChain chains failed to initialize.")
        return

    stock = get_stock_data(ticker, period)
    sentiment = sentiment_tool(ticker)

    try:
        macro_output = ""
        for chunk in macro_chain.stream({
            "input": f"""
Analyze macro environment for {ticker}

DATA:
{stock}

Explain:
- interest rates
- inflation
- risk sentiment
- conclusion
"""
        }):
            macro_output += chunk
            yield ("macro", chunk)
    except Exception as e:
        macro_output = f"Error: {str(e)}"
        yield ("macro", macro_output)

    try:
        technical_output = ""
        for chunk in technical_chain.stream({
            "input": f"""
Analyze technicals for {ticker} over the last {period}

DATA:
Current Price: {stock.get('price')}
Historical Data Summary:
- Start Price: {stock['history'].iloc[0]['Close'] if not stock['history'].empty else 'N/A'}
- End Price: {stock['history'].iloc[-1]['Close'] if not stock['history'].empty else 'N/A'}
- Max Price: {stock['history']['High'].max() if not stock['history'].empty else 'N/A'}
- Min Price: {stock['history']['Low'].min() if not stock['history'].empty else 'N/A'}
- Average Volume: {stock['history']['Volume'].mean() if not stock['history'].empty else 'N/A'}

Explain:
- trend over the period
- volatility
- volume analysis
- support/resistance levels
"""
        }):
            technical_output += chunk
            yield ("technical", chunk)
    except Exception as e:
        technical_output = f"Error: {str(e)}"
        yield ("technical", technical_output)

    try:
        financial_output = ""
        for chunk in financial_chain.stream({
            "input": f"""
Analyze fundamentals for {ticker}

DATA:
{stock}

Explain:
- valuation
- profitability
- financial strength
"""
        }):
            financial_output += chunk
            yield ("financial", chunk)
    except Exception as e:
        financial_output = f"Error: {str(e)}"
        yield ("financial", financial_output)

    try:
        news_output = ""
        for chunk in news_chain.stream({
            "input": f"""
Analyze sentiment for {ticker}

DATA:
{sentiment}

Explain:
- sentiment direction
- market impact
"""
        }):
            news_output += chunk
            yield ("sentiment", chunk)
    except Exception as e:
        news_output = f"Error: {str(e)}"
        yield ("sentiment", news_output)

    try:
        final_output = ""
        for chunk in manager_chain.stream({
            "input": f"""
MACRO:
{macro_output}

TECHNICAL:
{technical_output}

FUNDAMENTAL:
{financial_output}

SENTIMENT:
{news_output}

Give final decision: BUY / HOLD / SELL with reasoning.
"""
        }):
            final_output += chunk
            yield ("final", chunk)
    except Exception as e:
        final_output = f"Error: {str(e)}"
        yield ("final", final_output)


def run_analysis(ticker: str, period: str = "1y"):
    ollama_available = initialize_ollama()
    if not ollama_available:
        return {
            "error": "Ollama not available. Please start Ollama service and ensure llama3 model is pulled.",
            "macro": "N/A - Ollama required",
            "technical": "N/A - Ollama required",
            "financial": "N/A - Ollama required",
            "sentiment": None,
            "final": "N/A - Ollama required"
        }
    
    initialize_chains()
    
    if macro_chain is None:
        return {
            "error": "LangChain chains failed to initialize.",
            "macro": "N/A",
            "technical": "N/A",
            "financial": "N/A",
            "sentiment": None,
            "final": "N/A"
        }
    
    stock = get_stock_data(ticker, period)
    sentiment = sentiment_tool(ticker)

    try:
        macro_output = macro_chain.invoke({
            "input": f"""
Analyze macro environment for {ticker}

DATA:
{stock}

Explain:
- interest rates
- inflation
- risk sentiment
- conclusion
"""
        })
    except Exception as e:
        macro_output = f"Error: {str(e)}"

    try:
        technical_output = technical_chain.invoke({
            "input": f"""
Analyze technicals for {ticker} over the last {period}

DATA:
Current Price: {stock.get('price')}
Historical Data Summary:
- Start Price: {stock['history'].iloc[0]['Close'] if not stock['history'].empty else 'N/A'}
- End Price: {stock['history'].iloc[-1]['Close'] if not stock['history'].empty else 'N/A'}
- Max Price: {stock['history']['High'].max() if not stock['history'].empty else 'N/A'}
- Min Price: {stock['history']['Low'].min() if not stock['history'].empty else 'N/A'}
- Average Volume: {stock['history']['Volume'].mean() if not stock['history'].empty else 'N/A'}

Explain:
- trend over the period
- volatility
- volume analysis
- support/resistance levels
"""
        })
    except Exception as e:
        technical_output = f"Error: {str(e)}"

    try:
        financial_output = financial_chain.invoke({
            "input": f"""
Analyze fundamentals for {ticker}

DATA:
{stock}

Explain:
- valuation
- profitability
- financial strength
"""
        })
    except Exception as e:
        financial_output = f"Error: {str(e)}"

    try:
        news_output = news_chain.invoke({
            "input": f"""
Analyze sentiment for {ticker}

DATA:
{sentiment}

Explain:
- sentiment direction
- market impact
"""
        })
    except Exception as e:
        news_output = f"Error: {str(e)}"

    try:
        final_output = manager_chain.invoke({
            "input": f"""
MACRO:
{macro_output}

TECHNICAL:
{technical_output}

FUNDAMENTAL:
{financial_output}

SENTIMENT:
{news_output}

Give final decision: BUY / HOLD / SELL with reasoning.
"""
        })
    except Exception as e:
        final_output = f"Error: {str(e)}"

    return {
        "macro": macro_output,
        "technical": technical_output,
        "financial": financial_output,
        "sentiment": news_output,
        "final": final_output
    }


