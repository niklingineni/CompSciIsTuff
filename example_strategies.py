#!/usr/bin/env python3
"""
Example Trading Strategies for Polymarket Bot

This file contains example strategies you can implement with the Polymarket bot.
Copy and modify these to create your own custom trading logic.
"""

from typing import Dict, List, Optional
from polymarket_bot import PolymarketBot


class SimpleValueStrategy:
    """
    A simple value betting strategy that looks for outcomes priced
    significantly different from a reference probability.
    """

    def __init__(self, bot: PolymarketBot, edge_threshold: float = 0.10):
        """
        Initialize the value strategy.

        Args:
            bot: PolymarketBot instance
            edge_threshold: Minimum edge required to place a bet (e.g., 0.10 = 10%)
        """
        self.bot = bot
        self.edge_threshold = edge_threshold

    def analyze(self, market: Dict, reference_prob: float) -> Optional[Dict]:
        """
        Analyze a market for value betting opportunities.

        Args:
            market: Market data from Polymarket
            reference_prob: Your estimated true probability (0-1)

        Returns:
            Trading signal if opportunity found, None otherwise
        """
        outcomes = market.get("outcomes", [])

        for outcome in outcomes:
            token_id = outcome.get("token_id")
            if not token_id:
                continue

            market_price = self.bot.get_midpoint_price(token_id)
            if market_price is None:
                continue

            # Calculate edge
            edge = reference_prob - market_price

            if abs(edge) > self.edge_threshold:
                return {
                    "market": market.get("question"),
                    "outcome": outcome.get("outcome"),
                    "market_price": market_price,
                    "fair_price": reference_prob,
                    "edge": edge,
                    "action": "BUY" if edge > 0 else "SELL",
                    "recommended_size": min(abs(edge) * 100, 50)  # Kelly-like sizing
                }

        return None


class ArbitrageStrategy:
    """
    Arbitrage strategy that looks for markets where YES + NO != 1.0
    due to spreads or inefficiencies.
    """

    def __init__(self, bot: PolymarketBot, min_profit: float = 0.02):
        """
        Initialize arbitrage strategy.

        Args:
            bot: PolymarketBot instance
            min_profit: Minimum profit margin to execute (e.g., 0.02 = 2%)
        """
        self.bot = bot
        self.min_profit = min_profit

    def analyze(self, market: Dict) -> Optional[Dict]:
        """
        Look for arbitrage opportunities in a binary market.

        Args:
            market: Market data

        Returns:
            Arbitrage signal if found
        """
        outcomes = market.get("outcomes", [])

        if len(outcomes) != 2:
            return None  # Only works for binary markets

        prices = []
        for outcome in outcomes:
            token_id = outcome.get("token_id")
            if not token_id:
                return None

            orderbook = self.bot.get_orderbook(token_id)
            if not orderbook:
                return None

            # Get best ask price (what we'd pay to buy)
            asks = orderbook.get("asks", [])
            if not asks:
                return None

            best_ask = float(asks[0]["price"])
            prices.append({
                "outcome": outcome.get("outcome"),
                "price": best_ask,
                "token_id": token_id
            })

        # Check if we can profit by buying both outcomes
        total_cost = sum(p["price"] for p in prices)

        if total_cost < 1.0 - self.min_profit:
            profit_margin = 1.0 - total_cost
            return {
                "market": market.get("question"),
                "type": "ARBITRAGE",
                "total_cost": total_cost,
                "profit_margin": profit_margin,
                "trades": [
                    {"outcome": p["outcome"], "action": "BUY", "price": p["price"]}
                    for p in prices
                ],
                "expected_profit": profit_margin * 100  # Assuming $100 per outcome
            }

        return None


class MomentumStrategy:
    """
    Simple momentum strategy that follows recent price movements.
    """

    def __init__(self, bot: PolymarketBot, lookback_minutes: int = 30):
        """
        Initialize momentum strategy.

        Args:
            bot: PolymarketBot instance
            lookback_minutes: Time window to measure momentum
        """
        self.bot = bot
        self.lookback_minutes = lookback_minutes
        self.price_history = {}  # Store price history

    def update_history(self, token_id: str, price: float):
        """Update price history for a token."""
        if token_id not in self.price_history:
            self.price_history[token_id] = []

        import time
        self.price_history[token_id].append({
            "timestamp": time.time(),
            "price": price
        })

        # Clean old data
        cutoff = time.time() - (self.lookback_minutes * 60)
        self.price_history[token_id] = [
            p for p in self.price_history[token_id]
            if p["timestamp"] > cutoff
        ]

    def analyze(self, market: Dict) -> Optional[Dict]:
        """
        Analyze momentum for trading signals.

        Args:
            market: Market data

        Returns:
            Momentum signal if detected
        """
        outcomes = market.get("outcomes", [])

        for outcome in outcomes:
            token_id = outcome.get("token_id")
            if not token_id:
                continue

            current_price = self.bot.get_midpoint_price(token_id)
            if current_price is None:
                continue

            self.update_history(token_id, current_price)

            # Need at least 2 data points
            if len(self.price_history.get(token_id, [])) < 2:
                continue

            # Calculate momentum
            history = self.price_history[token_id]
            oldest_price = history[0]["price"]
            momentum = (current_price - oldest_price) / oldest_price

            # Signal if strong momentum
            if abs(momentum) > 0.05:  # 5% move
                return {
                    "market": market.get("question"),
                    "outcome": outcome.get("outcome"),
                    "current_price": current_price,
                    "momentum": momentum,
                    "action": "BUY" if momentum > 0 else "SELL",
                    "confidence": min(abs(momentum) * 10, 1.0)
                }

        return None


class MarketMakingStrategy:
    """
    Market making strategy that provides liquidity and profits from the spread.
    """

    def __init__(self, bot: PolymarketBot, spread_target: float = 0.02):
        """
        Initialize market making strategy.

        Args:
            bot: PolymarketBot instance
            spread_target: Target spread to maintain
        """
        self.bot = bot
        self.spread_target = spread_target

    def analyze(self, market: Dict) -> Optional[Dict]:
        """
        Generate market making quotes.

        Args:
            market: Market data

        Returns:
            Quote prices for both sides
        """
        outcomes = market.get("outcomes", [])

        quotes = []
        for outcome in outcomes:
            token_id = outcome.get("token_id")
            if not token_id:
                continue

            mid_price = self.bot.get_midpoint_price(token_id)
            if mid_price is None:
                continue

            # Generate two-sided quotes
            half_spread = self.spread_target / 2

            quotes.append({
                "outcome": outcome.get("outcome"),
                "token_id": token_id,
                "bid": max(0.01, mid_price - half_spread),
                "ask": min(0.99, mid_price + half_spread),
                "mid": mid_price
            })

        if quotes:
            return {
                "market": market.get("question"),
                "type": "MARKET_MAKING",
                "quotes": quotes
            }

        return None


def main():
    """
    Example usage of different strategies.
    """
    from polymarket_bot import PolymarketBot

    # Initialize bot
    bot = PolymarketBot()

    # Get some markets
    markets = bot.get_markets(limit=3)

    if not markets:
        print("No markets found")
        return

    print("Testing Different Strategies\n")
    print("=" * 60)

    # Test Value Strategy
    print("\n1. VALUE BETTING STRATEGY")
    value_strategy = SimpleValueStrategy(bot, edge_threshold=0.08)

    for market in markets[:1]:
        # Example: You think the true probability is 60%
        signal = value_strategy.analyze(market, reference_prob=0.60)
        if signal:
            print(f"Found value opportunity:")
            print(f"  Market: {signal['market'][:60]}...")
            print(f"  Outcome: {signal['outcome']}")
            print(f"  Market Price: {signal['market_price']:.3f}")
            print(f"  Fair Price: {signal['fair_price']:.3f}")
            print(f"  Edge: {signal['edge']:.3f}")
            print(f"  Action: {signal['action']}")

    # Test Arbitrage Strategy
    print("\n2. ARBITRAGE STRATEGY")
    arb_strategy = ArbitrageStrategy(bot, min_profit=0.02)

    for market in markets[:1]:
        signal = arb_strategy.analyze(market)
        if signal:
            print(f"Found arbitrage opportunity:")
            print(f"  Market: {signal['market'][:60]}...")
            print(f"  Total Cost: ${signal['total_cost']:.3f}")
            print(f"  Profit Margin: {signal['profit_margin']:.3f}")
            print(f"  Expected Profit: ${signal['expected_profit']:.2f}")

    # Test Market Making Strategy
    print("\n3. MARKET MAKING STRATEGY")
    mm_strategy = MarketMakingStrategy(bot, spread_target=0.02)

    for market in markets[:1]:
        signal = mm_strategy.analyze(market)
        if signal:
            print(f"Market making quotes:")
            print(f"  Market: {signal['market'][:60]}...")
            for quote in signal['quotes']:
                print(f"    {quote['outcome']}: Bid ${quote['bid']:.3f} | Ask ${quote['ask']:.3f}")

    print("\n" + "=" * 60)
    print("Strategy testing complete!")


if __name__ == "__main__":
    main()
