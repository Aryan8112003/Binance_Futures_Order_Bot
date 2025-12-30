# Quick Start Guide

## 1. Setup (One-time)

```bash
# Install dependencies
pip install -r requirements.txt

# Set API credentials (Linux/Mac)
export BINANCE_API_KEY="your_api_key"
export BINANCE_API_SECRET="your_api_secret"
export BINANCE_USE_TESTNET="true"  # Use testnet for safety
```

## 2. Test with Market Order

```bash
# Buy 0.01 BTCUSDT (testnet)
python src/market_orders.py BTCUSDT BUY 0.01
```

## 3. Common Commands

### Market Order
```bash
python src/market_orders.py BTCUSDT BUY 0.01
```

### Limit Order
```bash
python src/limit_orders.py BTCUSDT BUY 0.01 50000
```

### Stop-Limit Order
```bash
python src/advanced/stop_limit.py BTCUSDT BUY 0.01 50000 49500
```

### OCO Order
```bash
python src/advanced/oco.py BTCUSDT BUY 0.01 52000 48000 47500
```

### TWAP Order
```bash
python src/advanced/twap.py BTCUSDT BUY 0.1 60
```

### Grid Order
```bash
python src/advanced/grid_strategy.py BTCUSDT 48000 52000 10 0.01
```

## 4. Check Logs

```bash
tail -f bot.log
```

## Notes

- All orders are logged to `bot.log`
- Testnet is enabled by default (set `BINANCE_USE_TESTNET="false"` for production)
- See `README.md` for detailed documentation

