"""
Configuration module for Binance Futures API.
Handles API credentials and base configuration.
"""
import os
from typing import Optional

class Config:
    """Configuration class for API credentials and settings."""
    
    # Binance Futures API endpoints
    BASE_URL = "https://fapi.binance.com"
    TESTNET_URL = "https://testnet.binancefuture.com"
    
    # API credentials (should be set via environment variables)
    API_KEY: Optional[str] = os.getenv("BINANCE_API_KEY")
    API_SECRET: Optional[str] = os.getenv("BINANCE_API_SECRET")
    
    # Use testnet by default for safety
    USE_TESTNET: bool = os.getenv("BINANCE_USE_TESTNET", "true").lower() == "true"
    
    # Logging configuration
    LOG_FILE = "bot.log"
    LOG_LEVEL = "INFO"
    
    @classmethod
    def get_base_url(cls) -> str:
        """Get the appropriate base URL based on testnet setting."""
        return cls.TESTNET_URL if cls.USE_TESTNET else cls.BASE_URL
    
    @classmethod
    def validate_credentials(cls) -> bool:
        """Validate that API credentials are set."""
        if not cls.API_KEY or not cls.API_SECRET:
            return False
        return True

