"""
TWAP (Time-Weighted Average Price) order implementation for Binance USDT-M Futures.
Splits large orders into smaller chunks executed over a specified time period.
"""
import sys
import os
import time
from datetime import datetime, timedelta
from typing import Optional, List
from decimal import Decimal

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.binance_client import BinanceFuturesClient
from src.utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    log_order_placement, log_order_success, log_order_error,
    logger
)


def place_twap_order(symbol: str, side: str, total_quantity: str, duration_minutes: int,
                    num_slices: int = 10, order_type: str = "MARKET",
                    limit_price: Optional[str] = None, position_side: str = "BOTH") -> List[dict]:
    """
    Place a TWAP (Time-Weighted Average Price) order.
    
    Splits a large order into smaller chunks and executes them evenly over time.
    
    Args:
        symbol: Trading symbol (e.g., 'BTCUSDT')
        side: Order side ('BUY' or 'SELL')
        total_quantity: Total order quantity
        duration_minutes: Duration in minutes to spread the order
        num_slices: Number of slices to split the order into
        order_type: 'MARKET' or 'LIMIT'
        limit_price: Limit price (required if order_type is 'LIMIT')
        position_side: Position side ('BOTH', 'LONG', 'SHORT')
        
    Returns:
        List of order responses
    """
    # Validate inputs
    if not validate_symbol(symbol):
        return []
    
    side_valid = validate_side(side)
    if not side_valid:
        return []
    
    total_qty = validate_quantity(total_quantity)
    if total_qty is None:
        return []
    
    if duration_minutes <= 0:
        logger.error(f"Duration must be positive: {duration_minutes}")
        return []
    
    if num_slices <= 0:
        logger.error(f"Number of slices must be positive: {num_slices}")
        return []
    
    if order_type.upper() == "LIMIT" and limit_price is None:
        logger.error("Limit price required for LIMIT order type")
        return []
    
    if limit_price:
        price_valid = validate_price(limit_price)
        if price_valid is None:
            return []
    
    # Calculate slice quantity
    slice_quantity = total_qty / Decimal(num_slices)
    slice_interval = duration_minutes * 60 / num_slices  # seconds
    
    # Log TWAP order placement
    logger.info(
        f"TWAP Order - Symbol: {symbol}, Side: {side_valid}, "
        f"Total Qty: {total_qty}, Slices: {num_slices}, "
        f"Duration: {duration_minutes} minutes, Interval: {slice_interval:.2f} seconds"
    )
    
    client = BinanceFuturesClient()
    orders = []
    start_time = datetime.now()
    end_time = start_time + timedelta(minutes=duration_minutes)
    
    try:
        for i in range(num_slices):
            # Calculate remaining time
            current_time = datetime.now()
            if current_time >= end_time:
                logger.warning(f"TWAP duration exceeded, stopping at slice {i+1}/{num_slices}")
                break
            
            # Calculate remaining quantity
            remaining_slices = num_slices - i
            remaining_time = (end_time - current_time).total_seconds()
            
            # Adjust slice quantity for last slice to account for rounding
            if i == num_slices - 1:
                # Last slice: use remaining quantity
                executed_qty = sum(Decimal(str(o.get('executedQty', 0))) for o in orders)
                slice_qty = total_qty - executed_qty
            else:
                slice_qty = slice_quantity
            
            if slice_qty <= 0:
                logger.warning(f"Slice quantity is zero or negative, skipping slice {i+1}")
                continue
            
            # Log slice placement
            logger.info(
                f"TWAP Slice {i+1}/{num_slices} - Quantity: {slice_qty}, "
                f"Remaining time: {remaining_time:.2f}s"
            )
            
            # Place order
            try:
                if order_type.upper() == "MARKET":
                    response = client.place_market_order(
                        symbol=symbol.upper(),
                        side=side_valid,
                        quantity=str(slice_qty),
                        position_side=position_side
                    )
                else:  # LIMIT
                    response = client.place_limit_order(
                        symbol=symbol.upper(),
                        side=side_valid,
                        quantity=str(slice_qty),
                        price=str(price_valid),
                        time_in_force="GTC",
                        position_side=position_side
                    )
                
                orders.append(response)
                order_id = response.get('orderId')
                logger.info(f"TWAP slice {i+1} placed - Order ID: {order_id}")
                
            except Exception as e:
                logger.error(f"Failed to place TWAP slice {i+1}: {str(e)}")
                # Continue with next slice even if one fails
                continue
            
            # Wait before next slice (except for last slice)
            if i < num_slices - 1:
                sleep_time = min(slice_interval, remaining_time)
                if sleep_time > 0:
                    logger.info(f"Waiting {sleep_time:.2f} seconds before next slice...")
                    time.sleep(sleep_time)
        
        # Log summary
        total_executed = sum(Decimal(str(o.get('executedQty', 0))) for o in orders)
        logger.info(
            f"TWAP Order Complete - Total slices: {len(orders)}, "
            f"Total executed: {total_executed}/{total_qty}"
        )
        
        return orders
    
    except Exception as e:
        log_order_error(str(e), "TWAP", symbol)
        return orders


def main():
    """CLI entry point for TWAP orders."""
    if len(sys.argv) < 5:
        print("Usage: python twap.py <SYMBOL> <SIDE> <TOTAL_QUANTITY> <DURATION_MINUTES> [NUM_SLICES] [ORDER_TYPE] [LIMIT_PRICE] [POSITION_SIDE]")
        print("Example: python twap.py BTCUSDT BUY 0.1 60")
        print("  (Buy 0.1 BTC over 60 minutes, split into 10 slices)")
        print("Example: python twap.py BTCUSDT SELL 0.1 30 20 LIMIT 50000")
        print("  (Sell 0.1 BTC over 30 minutes, split into 20 limit orders at 50000)")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    total_quantity = sys.argv[3]
    duration_minutes = int(sys.argv[4])
    num_slices = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    order_type = sys.argv[6] if len(sys.argv) > 6 else "MARKET"
    limit_price = sys.argv[7] if len(sys.argv) > 7 else None
    position_side = sys.argv[8] if len(sys.argv) > 8 else "BOTH"
    
    print(f"Starting TWAP order:")
    print(f"  Symbol: {symbol}")
    print(f"  Side: {side}")
    print(f"  Total Quantity: {total_quantity}")
    print(f"  Duration: {duration_minutes} minutes")
    print(f"  Slices: {num_slices}")
    print(f"  Order Type: {order_type}")
    if limit_price:
        print(f"  Limit Price: {limit_price}")
    print()
    
    results = place_twap_order(
        symbol, side, total_quantity, duration_minutes,
        num_slices, order_type, limit_price, position_side
    )
    
    if results:
        print(f"\n✓ TWAP order completed!")
        print(f"  Total slices executed: {len(results)}")
        total_executed = sum(float(r.get('executedQty', 0)) for r in results)
        print(f"  Total quantity executed: {total_executed}")
        print(f"\n  Order IDs:")
        for i, result in enumerate(results, 1):
            print(f"    Slice {i}: Order ID {result.get('orderId')}, "
                  f"Status: {result.get('status')}, "
                  f"Executed: {result.get('executedQty', 0)}")
    else:
        print("✗ Failed to place TWAP order. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()

