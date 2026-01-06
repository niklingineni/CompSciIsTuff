# Polymarket Trading Bot

A Python-based automated trading bot for Polymarket prediction markets. This bot can monitor markets, analyze opportunities, and execute trades on the Polymarket platform.

## Features

- **Market Monitoring**: Continuously monitor active Polymarket prediction markets
- **Price Analysis**: Fetch and analyze orderbook data and market prices
- **Account Management**: Check USDC balances and manage your trading account
- **Extensible Strategy Framework**: Easy to implement custom trading strategies
- **Web3 Integration**: Direct interaction with Polygon blockchain for on-chain operations

## Prerequisites

- Python 3.8 or higher
- A Polygon wallet with USDC for trading (optional for read-only mode)
- RPC endpoint for Polygon network (public or private like Alchemy/Infura)

## Installation

1. **Clone the repository and navigate to the directory**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**:
```bash
cp .env.example .env
```

Edit `.env` and add your configuration:
- `PRIVATE_KEY`: Your Ethereum private key (required for trading, optional for monitoring)
- `RPC_URL`: Your Polygon RPC endpoint

## Usage

### Basic Usage

Run the bot in monitoring mode:

```bash
python polymarket_bot.py
```

This will:
1. Display your account summary and balance
2. Show the top 5 active markets
3. Monitor markets for opportunities (checks every 30 seconds, runs 5 iterations)

### Using the Bot in Your Own Scripts

```python
from polymarket_bot import PolymarketBot

# Initialize bot (read-only mode)
bot = PolymarketBot()

# Get active markets
markets = bot.get_markets(limit=10)

# Analyze a specific market
if markets:
    analysis = bot.analyze_market_opportunity(markets[0])
    print(analysis)

# Monitor markets continuously
bot.monitor_markets(interval=60)  # Check every 60 seconds
```

### With Trading Account

```python
from polymarket_bot import PolymarketBot

# Initialize with private key
bot = PolymarketBot(
    private_key="your_private_key_here",
    rpc_url="https://polygon-rpc.com"
)

# Check your balance
balance = bot.get_account_balance()
print(f"USDC Balance: ${balance:.2f}")

# Get market details
market_details = bot.get_market_details("condition_id_here")
```

## Bot Components

### Core Functions

- **`get_markets()`**: Fetch active markets from Polymarket
- **`get_market_details()`**: Get detailed information about a specific market
- **`get_orderbook()`**: Retrieve the orderbook for an outcome token
- **`get_midpoint_price()`**: Calculate the midpoint price from orderbook data
- **`analyze_market_opportunity()`**: Analyze markets for trading opportunities
- **`monitor_markets()`**: Continuously monitor markets
- **`get_account_balance()`**: Check your USDC balance on Polygon

## Implementing Custom Trading Strategies

The bot provides a framework for implementing your own trading strategies. Modify the `analyze_market_opportunity()` method to add your logic:

```python
def analyze_market_opportunity(self, market: Dict, threshold: float = 0.05) -> Dict:
    # Your custom strategy logic here
    # Examples:
    # - Arbitrage detection
    # - Value betting based on external data
    # - Momentum trading
    # - Mean reversion strategies

    # Return trading signals
    return {
        "market_slug": market.get("slug"),
        "opportunities": [
            {
                "outcome": "YES",
                "suggested_action": "BUY",
                "target_price": 0.55,
                "confidence": 0.75
            }
        ]
    }
```

## Strategy Ideas

Here are some strategy ideas you can implement:

1. **Arbitrage Detection**: Find price discrepancies across correlated markets
2. **News-Based Trading**: Monitor news feeds and trade on breaking news
3. **Statistical Arbitrage**: Use historical data to find mispriced outcomes
4. **Market Making**: Provide liquidity and profit from the spread
5. **Event-Driven**: Trade around specific events (elections, sports, etc.)
6. **Machine Learning**: Use ML models to predict market movements

## API Endpoints

The bot uses these Polymarket APIs:

- **CLOB API**: `https://clob.polymarket.com` - Orderbook and trading
- **Gamma API**: `https://gamma-api.polymarket.com` - Market data and information

## Security Considerations

⚠️ **IMPORTANT SECURITY NOTES**:

- **NEVER** commit your `.env` file or expose your private key
- Use environment variables for sensitive data
- Consider using a dedicated trading wallet with limited funds
- Test thoroughly on testnet before using real funds
- Implement proper error handling and risk management
- Use rate limiting to avoid API bans
- Monitor your bot's activity regularly

## Risk Disclaimer

**USE AT YOUR OWN RISK**:

- Prediction markets involve financial risk
- Past performance does not guarantee future results
- Automated trading can lead to rapid losses
- Always test strategies with small amounts first
- Ensure you understand the markets you're trading
- This bot is for educational purposes

## Troubleshooting

### Common Issues

**Bot can't connect to Polygon**:
- Check your RPC_URL is correct
- Try using a different RPC provider (Alchemy, Infura, QuickNode)

**"Insufficient funds" error**:
- Ensure you have USDC in your Polygon wallet
- Check gas fees (need MATIC for transactions)

**Markets not loading**:
- Check your internet connection
- Verify Polymarket API is not down
- Check for rate limiting

### Getting Help

- Review the code comments in `polymarket_bot.py`
- Check Polymarket documentation: https://docs.polymarket.com
- Polygon documentation: https://docs.polygon.technology

## Development

### Project Structure

```
.
├── polymarket_bot.py      # Main bot implementation
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variable template
├── .gitignore            # Git ignore file
└── POLYMARKET_BOT_README.md  # This file
```

### Future Enhancements

- [ ] Implement actual order placement
- [ ] Add backtesting framework
- [ ] Support for limit orders and advanced order types
- [ ] Portfolio management and position tracking
- [ ] Risk management and stop-loss features
- [ ] Multi-market arbitrage detection
- [ ] Telegram/Discord notifications
- [ ] Web dashboard for monitoring
- [ ] Historical data analysis tools
- [ ] Machine learning integration

## Contributing

Feel free to fork and submit pull requests. Some areas that need work:

- Additional trading strategies
- Better error handling
- Performance optimizations
- Unit tests
- Documentation improvements

## License

This project is provided as-is for educational purposes.

## Acknowledgments

- Polymarket for providing the prediction market platform
- Web3.py for Ethereum integration
- The DeFi and prediction market communities

---

**Happy Trading! 📈**

Remember: Always do your own research and never risk more than you can afford to lose.
