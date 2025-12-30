"""
Utility functions for validation, logging, and common operations.
"""
import logging
import sys
from datetime import datetime
from typing import Optional, Tuple
from decimal import Decimal, InvalidOperation

from src.config import Config

# Set up logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def validate_symbol(symbol: str) -> bool:
    """
    Validate trading symbol format.
    
    Args:
        symbol: Trading symbol (e.g., 'BTCUSDT')
        
    Returns:
        True if valid, False otherwise
    """
    if not symbol or not isinstance(symbol, str):
        logger.error(f"Invalid symbol type: {symbol}")
        return False
    
    symbol = symbol.upper().strip()
    if len(symbol) < 4:
        logger.error(f"Symbol too short: {symbol}")
        return False
    
    logger.info(f"Symbol validated: {symbol}")
    return True


def validate_quantity(quantity: str) -> Optional[Decimal]:
    """
    Validate and convert quantity to Decimal.
    
    Args:
        quantity: Quantity as string or number
        
    Returns:
        Decimal quantity if valid, None otherwise
    """
    try:
        qty = Decimal(str(quantity))
        if qty <= 0:
            logger.error(f"Quantity must be positive: {quantity}")
            return None
        logger.info(f"Quantity validated: {qty}")
        return qty
    except (InvalidOperation, ValueError) as e:
        logger.error(f"Invalid quantity format: {quantity} - {e}")
        return None


def validate_price(price: str) -> Optional[Decimal]:
    """
    Validate and convert price to Decimal.
    
    Args:
        price: Price as string or number
        
    Returns:
        Decimal price if valid, None otherwise
    """
    try:
        p = Decimal(str(price))
        if p <= 0:
            logger.error(f"Price must be positive: {price}")
            return None
        logger.info(f"Price validated: {p}")
        return p
    except (InvalidOperation, ValueError) as e:
        logger.error(f"Invalid price format: {price} - {e}")
        return None


def validate_side(side: str) -> Optional[str]:
    """
    Validate order side (BUY or SELL).
    
    Args:
        side: Order side
        
    Returns:
        Uppercase side if valid, None otherwise
    """
    side_upper = str(side).upper().strip()
    if side_upper not in ["BUY", "SELL"]:
        logger.error(f"Invalid side: {side}. Must be BUY or SELL")
        return None
    logger.info(f"Side validated: {side_upper}")
    return side_upper


def validate_time_in_force(time_in_force: str) -> Optional[str]:
    """
    Validate time in force parameter.
    
    Args:
        time_in_force: Time in force (GTC, IOC, FOK)
        
    Returns:
        Uppercase time_in_force if valid, None otherwise
    """
    valid_tif = ["GTC", "IOC", "FOK"]
    tif_upper = str(time_in_force).upper().strip()
    if tif_upper not in valid_tif:
        logger.error(f"Invalid time in force: {time_in_force}. Must be one of {valid_tif}")
        return None
    logger.info(f"Time in force validated: {tif_upper}")
    return tif_upper


def log_order_placement(order_type: str, symbol: str, side: str, **kwargs):
    """Log order placement attempt."""
    logger.info(f"Placing {order_type} order - Symbol: {symbol}, Side: {side}, Details: {kwargs}")


def log_order_success(order_id: int, order_type: str, symbol: str):
    """Log successful order placement."""
    logger.info(f"Order placed successfully - ID: {order_id}, Type: {order_type}, Symbol: {symbol}")


def log_order_error(error: str, order_type: str, symbol: str):
    """Log order placement error."""
    logger.error(f"Order placement failed - Type: {order_type}, Symbol: {symbol}, Error: {error}")


def format_response(response: dict) -> str:
    """Format API response for logging."""
    return f"Response: {response}"

