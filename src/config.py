"""
Configuration loader for BTC Trading Orchestrator
"""
import os
import yaml
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration manager"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.config = self._load_yaml()
        
    def _load_yaml(self) -> Dict[str, Any]:
        """Load YAML configuration"""
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    # Alpaca Credentials
    @property
    def alpaca_api_key(self) -> str:
        return os.getenv('ALPACA_API_KEY', '')
    
    @property
    def alpaca_secret_key(self) -> str:
        return os.getenv('ALPACA_SECRET_KEY', '')
    
    @property
    def alpaca_base_url(self) -> str:
        return os.getenv('ALPACA_BASE_URL', 'https://paper-api.alpaca.markets/v2')
    
    # OpenAI
    @property
    def openai_api_key(self) -> str:
        return os.getenv('OPENAI_API_KEY', '')
    
    # Telegram
    @property
    def telegram_bot_token(self) -> str:
        return os.getenv('TELEGRAM_BOT_TOKEN', '')
    
    @property
    def telegram_chat_id(self) -> str:
        return os.getenv('TELEGRAM_CHAT_ID', '')
    
    # Google Sheets
    @property
    def google_sheets_credentials_path(self) -> str:
        return os.getenv('GOOGLE_SHEETS_CREDENTIALS_PATH', './config/google_credentials.json')
    
    @property
    def google_sheets_spreadsheet_id(self) -> str:
        return os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID', '')
    
    # Trading
    @property
    def trade_amount_usd(self) -> float:
        return float(os.getenv('TRADE_AMOUNT_USD', '5'))
    
    @property
    def enable_live_trading(self) -> bool:
        return os.getenv('ENABLE_LIVE_TRADING', 'false').lower() == 'true'
    
    @property
    def symbol(self) -> str:
        return os.getenv('SYMBOL', 'NVDA')
        
    @property
    def inverse_symbol(self) -> str:
        return os.getenv('INVERSE_SYMBOL', 'NVDD')
    
    @property
    def trade_mode(self) -> str:
        return os.getenv('TRADE_MODE', 'cash')
    
    # Config file values
    @property
    def schedule_interval_minutes(self) -> int:
        return self.config['orchestrator']['schedule_interval_minutes']
    
    @property
    def indicators(self) -> Dict:
        return self.config['indicators']
    
    @property
    def decision(self) -> Dict:
        return self.config['decision']
    
    @property
    def risk_filters(self) -> Dict:
        return self.config['risk_filters']
    
    @property
    def fear_greed(self) -> Dict:
        return self.config['fear_greed']
    
    @property
    def funding_rate(self) -> Dict:
        return self.config['funding_rate']


# Global config instance
config = Config()
