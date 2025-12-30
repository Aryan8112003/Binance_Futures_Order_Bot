# Binance USDT-M Futures Trading Bot

A comprehensive CLI-based trading bot for Binance USDT-M Futures that supports multiple order types with robust logging, validation, and documentation.

## Features

### Core Orders (Mandatory)
- **Market Orders**: Execute orders immediately at current market price
- **Limit Orders**: Place orders at a specific price

### Advanced Orders (Bonus)
- **Stop-Limit Orders**: Trigger a limit order when a stop price is hit
- **OCO (One-Cancels-the-Other)**: Place take-profit and stop-loss orders simultaneously
- **TWAP (Time-Weighted Average Price)**: Split large orders into smaller chunks over time
- **Grid Orders**: Automated buy-low/sell-high within a price range

## Project Structure

```
[project_root]/
│
├── /src/                    # All source code
│   ├── market_orders.py     # Market order logic
│   ├── limit_orders.py      # Limit order logic
│   ├── binance_client.py    # Binance API client wrapper
│   ├── config.py            # Configuration and API credentials
│   ├── utils.py             # Validation and logging utilities
│   └── advanced/            # Advanced order types
│       ├── stop_limit.py    # Stop-limit order logic
│       ├── oco.py           # OCO order logic
│       ├── twap.py          # TWAP strategy
│       └── grid_strategy.py # Grid trading strategy
│
├── bot.log                  # Logs (API calls, errors, executions)
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Setup

### Prerequisites

- Python 3.7 or higher
- Binance Futures API credentials (API Key and Secret)

### Installation

1. **Clone or download the project**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up API credentials**

   The bot uses environment variables for API credentials. Set them before running:

   ```bash
   export BINANCE_API_KEY="your_api_key_here"
   export BINANCE_API_SECRET="your_api_secret_here"
   export BINANCE_USE_TESTNET="true"  # Set to "false" for production
   ```

   **For Windows (PowerShell):**
   ```powershell
   $env:BINANCE_API_KEY="your_api_key_here"
   $env:BINANCE_API_SECRET="your_api_secret_here"
   $env:BINANCE_USE_TESTNET="true"
   ```

   **For Windows (CMD):**
   ```cmd
   set BINANCE_API_KEY=your_api_key_here
   set BINANCE_API_SECRET=your_api_secret_here
   set BINANCE_USE_TESTNET=true
   ```

   **Note:** By default, the bot uses Binance Testnet for safety. Set `BINANCE_USE_TESTNET="false"` to use the production API.

### Getting Binance API Credentials

1. **For Testnet (Recommended for testing):**
   - Visit: https://testnet.binancefuture.com/
   - Create an account and generate API keys

2. **For Production:**
   - Visit: https://www.binance.com/
   - Go to API Management
   - Create a new API key with Futures trading permissions
   - **Important:** Never share your API keys or commit them to version control

## Usage

All commands should be run from the project root directory.

### Market Orders

Execute orders immediately at current market price.

```bash
python src/market_orders.py <SYMBOL> <SIDE> <QUANTITY> [POSITION_SIDE]
```

**Examples:**
```bash
# Buy 0.01 BTCUSDT
python src/market_orders.py BTCUSDT BUY 0.01

# Sell 0.01 BTCUSDT with LONG position side
python src/market_orders.py BTCUSDT SELL 0.01 LONG
```

**Parameters:**
- `SYMBOL`: Trading symbol (e.g., BTCUSDT, ETHUSDT)
- `SIDE`: BUY or SELL
- `QUANTITY`: Order quantity
- `POSITION_SIDE`: (Optional) BOTH, LONG, or SHORT (default: BOTH)

### Limit Orders

Place orders at a specific price.

```bash
python src/limit_orders.py <SYMBOL> <SIDE> <QUANTITY> <PRICE> [TIME_IN_FORCE] [POSITION_SIDE]
```

**Examples:**
```bash
# Buy 0.01 BTCUSDT at 50000 USDT
python src/limit_orders.py BTCUSDT BUY 0.01 50000

# Sell 0.01 BTCUSDT at 51000 USDT with IOC time in force
python src/limit_orders.py BTCUSDT SELL 0.01 51000 IOC LONG
```

**Parameters:**
- `SYMBOL`: Trading symbol
- `SIDE`: BUY or SELL
- `QUANTITY`: Order quantity
- `PRICE`: Limit price
- `TIME_IN_FORCE`: (Optional) GTC, IOC, or FOK (default: GTC)
- `POSITION_SIDE`: (Optional) BOTH, LONG, or SHORT (default: BOTH)

### Stop-Limit Orders

Trigger a limit order when a stop price is reached.

```bash
python src/advanced/stop_limit.py <SYMBOL> <SIDE> <QUANTITY> <PRICE> <STOP_PRICE> [TIME_IN_FORCE] [POSITION_SIDE]
```

**Examples:**
```bash
# Buy when price drops to 49500, execute limit order at 50000
python src/advanced/stop_limit.py BTCUSDT BUY 0.01 50000 49500

# Sell when price rises to 51500, execute limit order at 51000
python src/advanced/stop_limit.py BTCUSDT SELL 0.01 51000 51500
```

**Parameters:**
- `SYMBOL`: Trading symbol
- `SIDE`: BUY or SELL
- `QUANTITY`: Order quantity
- `PRICE`: Limit price (execution price)
- `STOP_PRICE`: Stop price (trigger price)
- `TIME_IN_FORCE`: (Optional) GTC, IOC, or FOK (default: GTC)
- `POSITION_SIDE`: (Optional) BOTH, LONG, or SHORT (default: BOTH)

**Note:** 
- For BUY: stop_price must be < limit_price
- For SELL: stop_price must be > limit_price

### OCO Orders

Place take-profit and stop-loss orders simultaneously. When one executes, the other is cancelled.

```bash
python src/advanced/oco.py <SYMBOL> <SIDE> <QUANTITY> <PRICE> <STOP_PRICE> <STOP_LIMIT_PRICE> [STOP_LIMIT_TIF] [POSITION_SIDE]
```

**Examples:**
```bash
# Buy with take profit at 52000, stop loss triggered at 48000, executed at 47500
python src/advanced/oco.py BTCUSDT BUY 0.01 52000 48000 47500

# Sell with take profit at 48000, stop loss triggered at 52000, executed at 52500
python src/advanced/oco.py BTCUSDT SELL 0.01 48000 52000 52500
```

**Parameters:**
- `SYMBOL`: Trading symbol
- `SIDE`: BUY or SELL
- `QUANTITY`: Order quantity
- `PRICE`: Limit price (take profit)
- `STOP_PRICE`: Stop price (trigger for stop loss)
- `STOP_LIMIT_PRICE`: Stop limit price (execution price for stop loss)
- `STOP_LIMIT_TIF`: (Optional) Time in force for stop limit order (default: GTC)
- `POSITION_SIDE`: (Optional) BOTH, LONG, or SHORT (default: BOTH)

### TWAP Orders

Split large orders into smaller chunks executed evenly over time.

```bash
python src/advanced/twap.py <SYMBOL> <SIDE> <TOTAL_QUANTITY> <DURATION_MINUTES> [NUM_SLICES] [ORDER_TYPE] [LIMIT_PRICE] [POSITION_SIDE]
```

**Examples:**
```bash
# Buy 0.1 BTCUSDT over 60 minutes, split into 10 slices (default)
python src/advanced/twap.py BTCUSDT BUY 0.1 60

# Sell 0.1 BTCUSDT over 30 minutes, split into 20 limit orders at 50000
python src/advanced/twap.py BTCUSDT SELL 0.1 30 20 LIMIT 50000
```

**Parameters:**
- `SYMBOL`: Trading symbol
- `SIDE`: BUY or SELL
- `TOTAL_QUANTITY`: Total order quantity
- `DURATION_MINUTES`: Duration in minutes to spread the order
- `NUM_SLICES`: (Optional) Number of slices (default: 10)
- `ORDER_TYPE`: (Optional) MARKET or LIMIT (default: MARKET)
- `LIMIT_PRICE`: (Optional) Limit price (required if ORDER_TYPE is LIMIT)
- `POSITION_SIDE`: (Optional) BOTH, LONG, or SHORT (default: BOTH)

### Grid Orders

Automated buy-low/sell-high within a price range.

```bash
python src/advanced/grid_strategy.py <SYMBOL> <LOWER_PRICE> <UPPER_PRICE> <GRID_LEVELS> <QUANTITY_PER_GRID> [SIDE] [POSITION_SIDE]
```

**Examples:**
```bash
# Place grid orders between 48000-52000 with 10 levels, 0.01 per grid
python src/advanced/grid_strategy.py BTCUSDT 48000 52000 10 0.01

# Place only BUY grid orders
python src/advanced/grid_strategy.py BTCUSDT 48000 52000 10 0.01 BUY

# Place grid orders ±5% around current price
python src/advanced/grid_strategy.py BTCUSDT CURRENT 5.0 10 0.01
```

**Parameters:**
- `SYMBOL`: Trading symbol
- `LOWER_PRICE`: Lower bound of price range (or "CURRENT" for current price mode)
- `UPPER_PRICE`: Upper bound of price range (or price range percentage if LOWER_PRICE is "CURRENT")
- `GRID_LEVELS`: Number of grid levels
- `QUANTITY_PER_GRID`: Quantity per grid level
- `SIDE`: (Optional) BOTH, BUY, or SELL (default: BOTH)
- `POSITION_SIDE`: (Optional) BOTH, LONG, or SHORT (default: BOTH)

**Current Price Mode:**
- Use `CURRENT` as the first price parameter
- Second parameter becomes the price range percentage (e.g., 5.0 for ±5%)

## Logging

All actions are logged to `bot.log` in the project root directory. The log includes:
- Order placement attempts
- Successful order executions
- Errors and exceptions
- API responses
- Validation results

Logs are also printed to stdout for real-time monitoring.

## Validation

The bot includes comprehensive input validation:
- **Symbol validation**: Ensures valid trading symbol format
- **Quantity validation**: Checks for positive, valid numeric values
- **Price validation**: Validates price format and positivity
- **Side validation**: Ensures BUY or SELL
- **Time in force validation**: Validates GTC, IOC, or FOK
- **Order logic validation**: Validates stop-limit and OCO order price relationships

## Error Handling

- All API errors are caught and logged
- Invalid inputs are validated before API calls
- Failed orders are logged with detailed error messages
- The bot continues execution even if individual slices (TWAP) or grid orders fail

## Safety Features

- **Testnet by default**: Uses Binance Testnet for testing (set `BINANCE_USE_TESTNET="false"` for production)
- **Input validation**: All inputs are validated before API calls
- **Error logging**: Comprehensive error logging for debugging
- **Rate limiting**: Built-in delays for TWAP and Grid orders to avoid rate limits

## API Documentation

For detailed API documentation, refer to:
- [Binance Futures API Docs](https://binance-docs.github.io/apidocs/futures/en/)

## Troubleshooting

### Common Issues

1. **Import errors**: Make sure you're running commands from the project root directory
2. **API key errors**: Verify your API credentials are set correctly in environment variables
3. **Rate limiting**: If you encounter rate limit errors, reduce the frequency of orders or increase delays
4. **Insufficient balance**: Ensure you have sufficient balance in your Futures account
5. **Invalid symbol**: Check that the trading symbol exists and is available on Binance Futures

### Checking Logs

View the log file for detailed error information:
```bash
tail -f bot.log
```

## Disclaimer

This trading bot is for educational purposes. Trading cryptocurrencies involves substantial risk. Always:
- Test thoroughly on testnet before using real funds
- Start with small amounts
- Understand the risks involved
- Never invest more than you can afford to lose

The authors are not responsible for any financial losses incurred from using this bot.

## License

This project is provided as-is for educational purposes.

