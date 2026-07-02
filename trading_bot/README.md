# Trading Bot - Binance Futures Testnet

A production-ready Python trading bot for placing orders on Binance Futures Testnet (USDT-M). Includes both **CLI** and **web UI** interfaces with comprehensive logging, error handling, and input validation.

## ✨ Features

### Core Requirements ✅
- **Market Orders**: Place instant market orders
- **Limit Orders**: Place orders at specific prices
- **Stop-Limit Orders**: Advanced order type with stop and limit prices
- **Order Management**: Check status, cancel orders
- **CLI Interface**: Command-line interface with Click framework
- **Input Validation**: Comprehensive validation for all parameters
- **Structured Code**: Separate client/API layer and command/CLI layer
- **Logging**: Full logging to file and console with rotation
- **Error Handling**: Graceful error handling for all operations

### Bonus Features 🎁
- **Stop-Limit Orders**: Advanced trading strategy support
- **Enhanced CLI UX**: Interactive menus with validation
- **Web UI**: Beautiful Flask-based web interface for order placement
- **Account Info**: Check account balance and positions

## 📋 Project Structure

```
trading_bot/
├── bot/                          # Core trading bot package
│   ├── __init__.py              # Package initialization
│   ├── client.py                # Binance Futures REST API client
│   ├── orders.py                # Order management logic
│   ├── validators.py            # Input validation
│   └── logging_config.py        # Logging configuration
├── cli.py                        # CLI entry point
├── app.py                        # Flask web application
├── templates/
│   └── index.html               # Web UI template
├── logs/                         # Log files (auto-created)
│   ├── trading_bot.log          # All logs
│   └── errors.log               # Errors only
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
└── README.md                    # This file
```

## 🚀 Setup

### 1. Prerequisites
- Python 3.8+
- Binance Futures Testnet account
- API credentials from testnet

### 2. Get Binance Testnet Credentials

1. Go to: https://testnet.binancefuture.com
2. Register and verify your account
3. Create API key:
   - Enable Spot + Futures Trading
   - Set IP whitelist (recommend: unrestricted for testnet)
4. Copy API Key and Secret

### 3. Install Dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

Or with venv:

```bash
cd trading_bot
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API credentials
nano .env
```

Or set directly for CLI:

```bash
export BINANCE_API_KEY="your_key_here"
export BINANCE_API_SECRET="your_secret_here"
```

## 📖 Usage

### Option 1: Interactive CLI Menu

```bash
python cli.py interactive
```

This opens an interactive menu where you can:
- Setup API credentials
- Place market orders
- Place limit orders
- Place stop-limit orders
- Check order status
- Cancel orders

### Option 2: Direct CLI Commands

#### Setup credentials
```bash
python cli.py setup
# Follow prompts to enter API key and secret
```

#### Place Market Order
```bash
python cli.py market-order
# Symbol: BTCUSDT
# Side: BUY
# Quantity: 0.1
```

#### Place Limit Order
```bash
python cli.py limit-order
# Symbol: BTCUSDT
# Side: BUY
# Quantity: 0.1
# Price: 30000
# Time in Force: GTC
```

#### Place Stop-Limit Order
```bash
python cli.py stop-limit-order
# Symbol: BTCUSDT
# Side: SELL
# Quantity: 0.1
# Stop Price: 29000
# Limit Price: 28900
# Time in Force: GTC
```

#### Check Order Status
```bash
python cli.py status --symbol BTCUSDT --order-id 123456789
```

#### Cancel Order
```bash
python cli.py cancel --symbol BTCUSDT --order-id 123456789
```

### Option 3: Web UI

```bash
python app.py
```

Then open: http://localhost:5000

Features:
- 🔐 Setup API credentials (secure password fields)
- 📊 Place orders with tabbed interface
- 📈 Check order status
- ❌ Cancel orders
- 🎨 Beautiful responsive design

## 🧪 Example Commands

### Test Market Order
```bash
python cli.py setup
# Enter your credentials

python cli.py market-order
# Symbol: ETHUSDT
# Side: BUY
# Quantity: 0.01

# Check logs/trading_bot.log for detailed output
```

### Test Limit Order
```bash
python cli.py limit-order
# Symbol: BTCUSDT
# Side: SELL
# Quantity: 0.001
# Price: 999999
# Time in Force: GTC
# (This will likely not fill because price is very high)

# Status in logs: PENDING or NEW
```

### Test Stop-Limit Order
```bash
python cli.py stop-limit-order
# Symbol: BNBUSDT
# Side: BUY
# Quantity: 0.1
# Stop Price: 500
# Limit Price: 499
# Time in Force: GTC
```

## 📝 Logging

All operations are logged to:

1. **logs/trading_bot.log** - All logs (DEBUG and above)
2. **logs/errors.log** - Errors only
3. **Console** - INFO level and above

Log includes:
- API requests and responses
- Order details and confirmations
- Validation errors
- Network/API errors
- Timestamps and execution times

Example log output:
```
2024-07-02 10:30:45 - trading_bot - INFO - Placing MARKET order: BTCUSDT BUY 0.1
2024-07-02 10:30:45 - trading_bot - DEBUG - Order params: {'symbol': 'BTCUSDT', ...}
2024-07-02 10:30:46 - trading_bot - INFO - Order placed successfully. Order ID: 123456789
2024-07-02 10:30:46 - trading_bot - INFO - ============================================================
2024-07-02 10:30:46 - trading_bot - INFO - ORDER RESPONSE DETAILS
2024-07-02 10:30:46 - trading_bot - INFO - ============================================================
2024-07-02 10:30:46 - trading_bot - INFO - Order ID: 123456789
2024-07-02 10:30:46 - trading_bot - INFO - Symbol: BTCUSDT
2024-07-02 10:30:46 - trading_bot - INFO - Status: FILLED
2024-07-02 10:30:46 - trading_bot - INFO - Side: BUY
2024-07-02 10:30:46 - trading_bot - INFO - Type: MARKET
2024-07-02 10:30:46 - trading_bot - INFO - Quantity: 0.1
2024-07-02 10:30:46 - trading_bot - INFO - Executed Quantity: 0.1
2024-07-02 10:30:46 - trading_bot - INFO - Average Price: 43500.50
```

## 🔒 Input Validation

All inputs are validated:

- **Symbol**: Must be in format like BTCUSDT, ETHUSDT, etc.
- **Side**: Only BUY or SELL allowed
- **Order Type**: MARKET, LIMIT, STOP_LOSS_LIMIT supported
- **Quantity**: Must be positive number
- **Price**: Required for LIMIT/STOP_LOSS_LIMIT, must be positive
- **Stop Price**: Required for STOP_LOSS_LIMIT orders
- **Time in Force**: GTC (Good-Till-Cancel), IOC (Immediate-Or-Cancel), FOK (Fill-Or-Kill)

Example error:
```
❌ Validation error: Invalid symbol: INVALID. Expected format like BTCUSDT
```

## ⚠️ Error Handling

The bot handles:
- Invalid API credentials
- Network timeouts and connection errors
- API rate limits
- Invalid order parameters
- Insufficient balance
- Invalid order format
- Server errors

All errors are logged with context for debugging.

## 🔐 Security Notes

- API secrets are never logged
- Use environment variables or secure input
- For production: use environment-specific secrets
- Keep .env file in gitignore
- Testnet credentials are low-risk, but still protect them

## 📚 API Documentation

### BinanceFuturesClient

```python
from bot import BinanceFuturesClient

client = BinanceFuturesClient(api_key, api_secret)

# Place order
response = client.place_order(
    symbol="BTCUSDT",
    side="BUY",
    order_type="MARKET",
    quantity=0.1
)

# Get order status
order = client.get_order("BTCUSDT", order_id=123456789)

# Cancel order
response = client.cancel_order("BTCUSDT", order_id=123456789)

# Get account
account = client.get_account_balance()
```

### OrderManager

```python
from bot import OrderManager, OrderRequest

manager = OrderManager(client)

# Validate and place order
request = OrderRequest(
    symbol="BTCUSDT",
    side="BUY",
    order_type="LIMIT",
    quantity=0.1,
    price=30000
)

response = manager.place_order(request)
```

## 🧩 Architecture

### Client Layer (bot/client.py)
- Low-level Binance REST API communication
- Request signing and authentication
- Error handling and retries

### Order Layer (bot/orders.py)
- Order request validation
- Order placement workflow
- Order status tracking
- Comprehensive logging

### Validators (bot/validators.py)
- Input validation and sanitization
- Business logic validation
- Clear error messages

### CLI Layer (cli.py)
- User-friendly command-line interface
- Interactive menus
- Input prompting

### Web Layer (app.py + templates/)
- RESTful API endpoints
- Flask web server
- Beautiful responsive UI

## 🐛 Troubleshooting

### "Invalid API key"
- Check your API key is correct
- Ensure API is enabled in Binance account
- Testnet credentials != mainnet credentials

### "Insufficient balance"
- Add USDT to your testnet account
- Use testnet faucet for test coins
- Check account balance with `status` command

### "Network timeout"
- Check internet connection
- Verify Binance status page
- Check firewall/proxy settings

### "Order not found"
- Verify order ID is correct
- Order may have expired
- Check symbol matches original order

### Logs not generating
- Ensure `logs/` directory is writable
- Check file permissions
- Verify Python path includes bot module

## 🎯 Next Steps

1. **Test on Testnet First**: Always test with testnet before production
2. **Monitor Logs**: Check logs/ directory after each operation
3. **Implement Strategies**: Use this as foundation for trading strategies
4. **Add Alerts**: Integrate with Discord/Telegram for notifications
5. **Automate**: Use cron/scheduler for recurring tasks

## 📞 Support

For issues:
1. Check logs/ directory for detailed error messages
2. Verify API credentials are correct
3. Check Binance API status
4. Review error handling in bot/client.py

## 📜 License

This trading bot is provided as-is for educational purposes.

## ⚠️ Disclaimer

- This is a testnet trading bot. Do not use on mainnet without thorough testing.
- Trading involves risk. Start with small amounts.
- Past performance does not guarantee future results.
- Always use stop-loss orders to manage risk.

## ✅ Acceptance Criteria Met

- [x] Places Market orders on Binance Futures Testnet
- [x] Places Limit orders on Binance Futures Testnet
- [x] Accepts user input via CLI (symbol, side, type, quantity, price)
- [x] Prints clear order request summaries
- [x] Prints clear order response details
- [x] Structured code with separate client/API and CLI layers
- [x] Comprehensive logging to log files
- [x] Exception handling for all error cases
- [x] README with setup steps and examples
- [x] requirements.txt with all dependencies
- [x] Bonus: Stop-Limit order support
- [x] Bonus: Enhanced CLI UX with interactive menus
- [x] Bonus: Web UI for order placement
