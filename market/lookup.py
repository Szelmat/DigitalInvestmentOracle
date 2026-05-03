import yfinance


def lookup_ticker(ticker: str, period: str = "1y"):
    tick = yfinance.Ticker(ticker=ticker)
    if not tick:
        return {}
    else:
        return {
            "long_name": tick.info["longName"],
            "current_price": tick.info["currentPrice"],
            "50_day_moving_average": tick.info["fiftyDayAverage"],
            "history": tick.history(period=period),
        }
