"""
Grid trading strategy implementation for Binance USDT-M Futures.
Automated buy-low/sell-high within a price range using limit orders.
"""
import sys
import os
import time
from typing import Optional, List, Tuple
from decimal import Decimal

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.binance_client import BinanceFuturesClient
from src.utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    log_order_placement, log_order_success, log_order_error,
    logger
)


def place_grid_orders(symbol: str, lower_price: str, upper_price: str,
                     grid_levels: int, quantity_per_grid: str,
                     side: str = "BOTH", position_side: str = "BOTH") -> List[dict]:
    """
    Place grid orders for automated trading within a price range.
    
    Creates a grid of limit orders:
    - Buy orders at lower prices
    - Sell orders at higher prices
    
    Args:
        symbol: Trading symbol (e.g., 'BTCUSDT')
        lower_price: Lower bound of price range
        upper_price: Upper bound of price range
        grid_levels: Number of grid levels
        quantity_per_grid: Quantity per grid level
        side: 'BOTH' (place both buy and sell), 'BUY' (only buy), 'SELL' (only sell)
        position_side: Position side ('BOTH', 'LONG', 'SHORT')
        
    Returns:
        List of order responses
    """
    # Validate inputs
    if not validate_symbol(symbol):
        return []
    
    lower_price_valid = validate_price(lower_price)
    if lower_price_valid is None:
        return []
    
    upper_price_valid = validate_price(upper_price)
    if upper_price_valid is None:
        return []
    
    if lower_price_valid >= upper_price_valid:
        logger.error(f"Lower price ({lower_price_valid}) must be < upper price ({upper_price_valid})")
        return []
    
    if grid_levels <= 0:
        logger.error(f"Grid levels must be positive: {grid_levels}")
        return []
    
    qty_per_grid = validate_quantity(quantity_per_grid)
    if qty_per_grid is None:
        return []
    
    side_upper = side.upper().strip()
    if side_upper not in ["BOTH", "BUY", "SELL"]:
        logger.error(f"Side must be BOTH, BUY, or SELL: {side}")
        return []
    
    # Calculate price step
    price_range = upper_price_valid - lower_price_valid
    price_step = price_range / Decimal(grid_levels - 1)
    
    logger.info(
        f"Grid Strategy - Symbol: {symbol}, "
        f"Price Range: {lower_price_valid} - {upper_price_valid}, "
        f"Grid Levels: {grid_levels}, Price Step: {price_step}, "
        f"Quantity per Grid: {qty_per_grid}, Side: {side_upper}"
    )
    
    client = BinanceFuturesClient()
    orders = []
    
    try:
        # Generate grid prices
        grid_prices = []
        for i in range(grid_levels):
            price = lower_price_valid + (price_step * Decimal(i))
            grid_prices.append(price)
        
        # Place buy orders (at lower prices)
        if side_upper in ["BOTH", "BUY"]:
            logger.info(f"Placing {len(grid_prices)} BUY grid orders...")
            for i, price in enumerate(grid_prices):
                try:
                    response = client.place_limit_order(
                        symbol=symbol.upper(),
                        side="BUY",
                        quantity=str(qty_per_grid),
                        price=str(price),
                        time_in_force="GTC",
                        position_side=position_side
                    )
                    orders.append(response)
                    logger.info(
                        f"BUY grid order {i+1}/{len(grid_prices)} placed - "
                        f"Price: {price}, Order ID: {response.get('orderId')}"
                    )
                    # Small delay to avoid rate limiting
                    time.sleep(0.1)
                except Exception as e:
                    logger.error(f"Failed to place BUY grid order at {price}: {str(e)}")
                    continue
        
        # Place sell orders (at higher prices)
        if side_upper in ["BOTH", "SELL"]:
            logger.info(f"Placing {len(grid_prices)} SELL grid orders...")
            for i, price in enumerate(grid_prices):
                try:
                    response = client.place_limit_order(
                        symbol=symbol.upper(),
                        side="SELL",
                        quantity=str(qty_per_grid),
                        price=str(price),
                        time_in_force="GTC",
                        position_side=position_side
                    )
                    orders.append(response)
                    logger.info(
                        f"SELL grid order {i+1}/{len(grid_prices)} placed - "
                        f"Price: {price}, Order ID: {response.get('orderId')}"
                    )
                    # Small delay to avoid rate limiting
                    time.sleep(0.1)
                except Exception as e:
                    logger.error(f"Failed to place SELL grid order at {price}: {str(e)}")
                    continue
        
        logger.info(f"Grid strategy complete - Total orders placed: {len(orders)}")
        return orders
    
    except Exception as e:
        log_order_error(str(e), "GRID", symbol)
        return orders


def get_current_price(symbol: str) -> Optional[Decimal]:
    """Get current market price for a symbol."""
    try:
        client = BinanceFuturesClient()
        price_str = client.get_current_price(symbol)
        return Decimal(price_str)
    except Exception as e:
        logger.error(f"Failed to get current price for {symbol}: {str(e)}")
        return None


def place_grid_around_current_price(symbol: str, price_range_percent: float,
                                    grid_levels: int, quantity_per_grid: str,
                                    side: str = "BOTH", position_side: str = "BOTH") -> List[dict]:
    """
    Place grid orders around current market price.
    
    Args:
        symbol: Trading symbol
        price_range_percent: Price range as percentage (e.g., 5.0 for ±5%)
        grid_levels: Number of grid levels
        quantity_per_grid: Quantity per grid level
        side: 'BOTH', 'BUY', or 'SELL'
        position_side: Position side
        
    Returns:
        List of order responses
    """
    current_price = get_current_price(symbol)
    if current_price is None:
        logger.error(f"Could not get current price for {symbol}")
        return []
    
    price_range_decimal = Decimal(str(price_range_percent)) / Decimal("100")
    lower_price = current_price * (Decimal("1") - price_range_decimal)
    upper_price = current_price * (Decimal("1") + price_range_decimal)
    
    logger.info(
        f"Current price: {current_price}, "
        f"Grid range: {lower_price} - {upper_price} (±{price_range_percent}%)"
    )
    
    return place_grid_orders(
        symbol, str(lower_price), str(upper_price),
        grid_levels, quantity_per_grid, side, position_side
    )


def main():
    """CLI entry point for grid orders."""
    if len(sys.argv) < 6:
        print("Usage: python grid_strategy.py <SYMBOL> <LOWER_PRICE> <UPPER_PRICE> <GRID_LEVELS> <QUANTITY_PER_GRID> [SIDE] [POSITION_SIDE]")
        print("Example: python grid_strategy.py BTCUSDT 48000 52000 10 0.01")
        print("  (Place grid orders between 48000-52000 with 10 levels, 0.01 per grid)")
        print("Example: python grid_strategy.py BTCUSDT 48000 52000 10 0.01 BUY")
        print("  (Place only BUY grid orders)")
        print("\nAlternative: Use current price with percentage range")
        print("Usage: python grid_strategy.py <SYMBOL> CURRENT <PRICE_RANGE_PERCENT> <GRID_LEVELS> <QUANTITY_PER_GRID> [SIDE] [POSITION_SIDE]")
        print("Example: python grid_strategy.py BTCUSDT CURRENT 5.0 10 0.01")
        print("  (Place grid orders ±5% around current price)")
        sys.exit(1)
    
    symbol = sys.argv[1]
    
    # Check if using current price mode
    if sys.argv[2].upper() == "CURRENT":
        price_range_percent = float(sys.argv[3])
        grid_levels = int(sys.argv[4])
        quantity_per_grid = sys.argv[5]
        side = sys.argv[6] if len(sys.argv) > 6 else "BOTH"
        position_side = sys.argv[7] if len(sys.argv) > 7 else "BOTH"
        
        results = place_grid_around_current_price(
            symbol, price_range_percent, grid_levels,
            quantity_per_grid, side, position_side
        )
    else:
        lower_price = sys.argv[2]
        upper_price = sys.argv[3]
        grid_levels = int(sys.argv[4])
        quantity_per_grid = sys.argv[5]
        side = sys.argv[6] if len(sys.argv) > 6 else "BOTH"
        position_side = sys.argv[7] if len(sys.argv) > 7 else "BOTH"
        
        results = place_grid_orders(
            symbol, lower_price, upper_price, grid_levels,
            quantity_per_grid, side, position_side
        )
    
    if results:
        print(f"\n✓ Grid orders placed successfully!")
        print(f"  Total orders: {len(results)}")
        
        buy_orders = [o for o in results if o.get('side') == 'BUY']
        sell_orders = [o for o in results if o.get('side') == 'SELL']
        
        if buy_orders:
            print(f"  BUY orders: {len(buy_orders)}")
        if sell_orders:
            print(f"  SELL orders: {len(sell_orders)}")
        
        print(f"\n  Sample orders (first 5):")
        for i, result in enumerate(results[:5], 1):
            print(f"    Order {i}: ID={result.get('orderId')}, "
                  f"Side={result.get('side')}, Price={result.get('price')}, "
                  f"Qty={result.get('origQty')}")
    else:
        print("✗ Failed to place grid orders. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()

