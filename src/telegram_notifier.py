"""
Telegram notification bot
"""
from typing import Dict
from telegram import Bot
from telegram.error import TelegramError
import logging
import asyncio

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Telegram notification sender"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.bot = Bot(token=bot_token) if bot_token else None
    
    def send_message(self, message: str) -> bool:
        """Send message to Telegram"""
        if not self.bot:
            logger.warning("Telegram bot not configured")
            return False
        
        try:
            # Run async function in sync context
            asyncio.run(self._send_async(message))
            logger.info(f"Telegram message sent: {message[:50]}...")
            return True
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            return False
    
    async def _send_async(self, message: str):
        """Async message send"""
        await self.bot.send_message(chat_id=self.chat_id, text=message)
    
    def format_trade_message(self, trade_data: Dict) -> str:
        """
        Format trade notification message
        n8n node: 'Telegram Mesajı Hazırla (BTC + ETH)'
        """
        message = f"""📢 [BTC İşlemi]
💡 Karar: {trade_data['action']}
🎯 Giriş: {trade_data['entry_price']}
📈 TP: %{trade_data['tp_percent']} → {trade_data['tp_price']}
🔻 SL: %{trade_data['sl_percent']} → {trade_data['sl_price']}
"""
        return message
