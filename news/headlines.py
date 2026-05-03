from datetime import datetime, timedelta
import finnhub
from typing import List, Dict


def format_datetime(timestamp):
    try:
        if not timestamp:
            return "N/A"
        dt = datetime.fromtimestamp(int(timestamp))
        return dt.strftime("%b %d, %Y")
    except (ValueError, TypeError):
        return "N/A"


FALLBACK_HEADLINES = [
    {
        "headline": "Market reaches new highs amid economic optimism",
        "source": "Financial Times",
        "sentiment": "bullish",
    },
    {
        "headline": "Tech stocks show resilience in volatile market",
        "source": "Reuters",
        "sentiment": "neutral",
    },
    {
        "headline": "Investors eye earnings season with cautious optimism",
        "source": "Bloomberg",
        "sentiment": "neutral",
    },
    {
        "headline": "Interest rate expectations shift market sentiment",
        "source": "MarketWatch",
        "sentiment": "bearish",
    },
    {
        "headline": "Corporate earnings beat forecasts in latest quarter",
        "source": "CNBC",
        "sentiment": "bullish",
    },
]


def fetch_headlines_finnhub(
    ticker: str, api_key: str, n_days=5, per_day: int = 1
) -> List[Dict]:
    try:
        client = finnhub.Client(api_key=api_key)

        today = datetime.today().strftime("%Y-%m-%d")
        beginning_day = (datetime.today() - timedelta(days=n_days)).strftime("%Y-%m-%d")
        data = client.company_news(ticker, _from=beginning_day, to=today)

        optimal_limit = int(n_days * per_day * 1.5)

        headlines = []
        for article in data[:optimal_limit]:
            headlines.append(
                {
                    "headline": article.get("headline", ""),
                    "source": article.get("source", "Unknown"),
                    "url": article.get("url", ""),
                    "datetime": article.get("datetime", ""),
                    "date": format_datetime(article.get("datetime", "")),
                }
            )

        daily_count = {}
        filtered_headlines = []
        for headline in headlines:
            date_key = headline["date"]
            if date_key not in daily_count:
                daily_count[date_key] = 0

            if daily_count[date_key] < per_day:
                headline["datetime"] = headline.pop("date")
                filtered_headlines.append(headline)
                daily_count[date_key] += 1

        return filtered_headlines
    except Exception as e:
        print(f"Error fetching headlines from finnhub: {e}")
        return get_fallback_headlines(ticker)


def get_fallback_headlines(ticker: str, limit: int = 5) -> List[Dict]:
    return FALLBACK_HEADLINES[:limit]


def get_headlines(
    ticker: str, api_key: str, n_days: int = 5, per_day: int = 1
) -> List[Dict]:
    if api_key:
        return fetch_headlines_finnhub(ticker, api_key, n_days=n_days, per_day=per_day)
    else:
        return get_fallback_headlines(ticker, limit=n_days * per_day)


def store_headlines_to_chromadb(
    headlines: List[Dict], ticker: str, db_path: str = "./chroma_db"
) -> None:
    pass
