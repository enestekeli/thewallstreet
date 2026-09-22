"""
Data fetchers for market data (Alpaca / US Equities)
"""
import logging
from typing import List, Dict, Any
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest, StockLatestQuoteRequest
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from datetime import datetime, timedelta
import pytz
from config import config

logger = logging.getLogger(__name__)

class AlpacaFetcher:
    """Alpaca API data fetcher for US Equities"""
    
    def __init__(self):
        self.data_client = StockHistoricalDataClient(
            api_key=config.alpaca_api_key,
            secret_key=config.alpaca_secret_key
        )

    def fetch_candles(self, symbol: str, timeframe: str = "1m", limit: int = 200) -> List[Dict[str, float]]:
        """
        Fetch candlestick data from Alpaca
        Returns a list of dicts consistent with expected downstream formatting
        """
        # Map simple timeframe strings to Alpaca TimeFrame objects
        tf_mapping = {
            "1m": TimeFrame(1, TimeFrameUnit.Minute),
            "5m": TimeFrame(5, TimeFrameUnit.Minute),
            "15m": TimeFrame(15, TimeFrameUnit.Minute),
            "1Hour": TimeFrame(1, TimeFrameUnit.Hour),
            "1Day": TimeFrame(1, TimeFrameUnit.Day)
        }
        
        alpaca_tf = tf_mapping.get(timeframe, TimeFrame(1, TimeFrameUnit.Minute))
        
        # Calculate start time based on limit and timeframe (roughly)
        # Adding buffer to ensure we get enough bars (weekends/holidays affect this)
        buffer_multiplier = 3 
        
        if timeframe.endswith('m'):
            mins = int(timeframe[:-1])
            start_time = datetime.now(pytz.UTC) - timedelta(minutes=limit * mins * buffer_multiplier)
        elif timeframe.endswith('Hour'):
            start_time = datetime.now(pytz.UTC) - timedelta(hours=limit * buffer_multiplier)
        else:
             start_time = datetime.now(pytz.UTC) - timedelta(days=limit * buffer_multiplier)

        request_params = StockBarsRequest(
            symbol_or_symbols=symbol,
            timeframe=alpaca_tf,
            start=start_time,
            limit=limit
        )

        try:
            bars = self.data_client.get_stock_bars(request_params)
            formatted_candles = []
            
            if symbol in bars.data:
                # Alpaca returns bars in chronological order automatically
                symbol_bars = bars.data[symbol]
                # Ensure we only return the requested limit
                symbol_bars = symbol_bars[-limit:]
                
                for bar in symbol_bars:
                    formatted_candles.append({
                        "timestamp": bar.timestamp,
                        "open": float(bar.open),
                        "high": float(bar.high),
                        "low": float(bar.low),
                        "close": float(bar.close),
                        "volume": float(bar.volume)
                    })
            return formatted_candles
        except Exception as e:
            logger.error(f"Error fetching candles for {symbol}: {e}")
            return []

    def fetch_latest_quote(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch latest bid/ask for a symbol (Replaces orderbook/ticker calls)
        """
        request_params = StockLatestQuoteRequest(symbol_or_symbols=symbol)
        
        try:
            quotes = self.data_client.get_stock_latest_quote(request_params)
            
            if symbol in quotes:
                quote = quotes[symbol]
                return {
                    "symbol": symbol,
                    "ask_price": float(quote.ask_price),
                    "ask_size": float(quote.ask_size),
                    "bid_price": float(quote.bid_price),
                    "bid_size": float(quote.bid_size)
                }
            return {}
        except Exception as e:
            logger.error(f"Error fetching quote for {symbol}: {e}")
            return {}

# We keep FearGreedFetcher as it's a general market sentiment tool
import httpx
class FearGreedFetcher:
    """Fear & Greed Index fetcher (CNN/General Market Sentiment proxy)"""
    
    URL = "https://api.alternative.me/fng/"
    
    @staticmethod
    def fetch_fear_greed() -> int:
        """
        Note: This is technically Crypto F&G, but often correlates with risk-on/off
        If you want pure stock market F&G, a different API is needed. Keeping for now.
        Returns: 0-100 value
        """
        try:
            response = httpx.get(FearGreedFetcher.URL, timeout=10)
            response.raise_for_status()
            data = response.json()
            if data.get('data'):
                return int(data['data'][0]['value'])
            return 50  
        except Exception as e:
            logger.error(f"Error fetching fear & greed: {e}")
            return 50
