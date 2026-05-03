import os
from dotenv import load_dotenv

load_dotenv()


def get_finnhub_key():
    return os.getenv("FINNHUB_API_KEY")


def validate_finnhub_key(key: str) -> bool:
    return bool(key and key.strip())
