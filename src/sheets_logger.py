"""
Google Sheets logger for trade history
"""
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class SheetsLogger:
    """Google Sheets trade logger"""
    
    def __init__(self, credentials_path: str, spreadsheet_id: str):
        self.credentials_path = credentials_path
        self.spreadsheet_id = spreadsheet_id
        self.client = None
        self.worksheet = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        try:
            scope = [
                'https://spreadsheets.google.com/feeds',
                'https://www.googleapis.com/auth/drive'
            ]
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                self.credentials_path, scope
            )
            self.client = gspread.authorize(creds)
            spreadsheet = self.client.open_by_key(self.spreadsheet_id)
            self.worksheet = spreadsheet.get_worksheet(0)  # First sheet
            logger.info("Google Sheets authenticated successfully")
        except Exception as e:
            logger.error(f"Error authenticating Google Sheets: {e}")
    
    def log_trade(self, trade_data: Dict) -> bool:
        """
        Log trade to Google Sheets
        n8n node: 'Google Sheets'
        
        Columns: Coin, Karar, Giriş, TP%, SL%, TP Fiyat, SL Fiyat, Tarih, Saat, Status
        """
        if not self.worksheet:
            logger.warning("Google Sheets not configured")
            return False
        
        try:
            now = datetime.now()
            row = [
                "BTC",  # Coin
                trade_data.get('action', ''),  # Karar
                str(trade_data.get('entry_price', '')),  # Giriş
                f"%{trade_data.get('tp_percent', '')}",  # TP%
                f"%{trade_data.get('sl_percent', '')}",  # SL%
                str(trade_data.get('tp_price', '')),  # TP Fiyat
                str(trade_data.get('sl_price', '')),  # SL Fiyat
                now.strftime("%d.%m.%Y"),  # Tarih
                now.strftime("%H:%M:%S"),  # Saat
                "Open"  # Status
            ]
            
            self.worksheet.append_row(row)
            logger.info(f"Trade logged to Google Sheets: {trade_data['action']}")
            return True
        except Exception as e:
            logger.error(f"Error logging to Google Sheets: {e}")
            return False
