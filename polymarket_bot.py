#!/usr/bin/env python3
"""
Polymarket Trading Bot
A bot for automated trading on Polymarket prediction markets.
"""

import os
import json
import time
import requests
from typing import Dict, List, Optional
from datetime import datetime
from web3 import Web3
from eth_account import Account
from dotenv import load_dotenv

load_dotenv()


class PolymarketBot:
    """
    Main bot class for interacting with Polymarket.
    """

    def __init__(self, private_key: Optional[str] = None, rpc_url: Optional[str] = None):
        """
        Initialize the Polymarket bot.

        Args:
            private_key: Ethereum private key for signing transactions
            rpc_url: RPC URL for Polygon network (default: Polygon mainnet)
        """
        self.api_base = "https://clob.polymarket.com"
        self.gamma_api = "https://gamma-api.polymarket.com"

        # Initialize Web3 connection
        self.rpc_url = rpc_url or os.getenv("RPC_URL", "https://polygon-rpc.com")
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))

        # Initialize account if private key provided
        self.private_key = private_key or os.getenv("PRIVATE_KEY")
        self.account = None
        if self.private_key:
            self.account = Account.from_key(self.private_key)
            print(f"Initialized bot with address: {self.account.address}")

    def get_markets(self, limit: int = 10, offset: int = 0) -> List[Dict]:
        """
        Fetch active markets from Polymarket.

        Args:
            limit: Number of markets to fetch
            offset: Offset for pagination

        Returns:
            List of market dictionaries
        """
        try:
            url = f"{self.gamma_api}/markets"
            params = {
                "limit": limit,
                "offset": offset,
                "active": True
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching markets: {e}")
            return []

    def get_market_details(self, condition_id: str) -> Optional[Dict]:
        """
        Get detailed information about a specific market.

        Args:
            condition_id: The condition ID of the market

        Returns:
            Market details dictionary
        """
        try:
            url = f"{self.gamma_api}/markets/{condition_id}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching market details: {e}")
            return None

    def get_orderbook(self, token_id: str) -> Optional[Dict]:
        """
        Get the orderbook for a specific outcome token.

        Args:
            token_id: The token ID for the outcome

        Returns:
            Orderbook data with bids and asks
        """
        try:
            url = f"{self.api_base}/book"
            params = {"token_id": token_id}
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching orderbook: {e}")
            return None

    def get_midpoint_price(self, token_id: str) -> Optional[float]:
        """
        Calculate the midpoint price from the orderbook.

        Args:
            token_id: The token ID for the outcome

        Returns:
            Midpoint price as a float
        """
        orderbook = self.get_orderbook(token_id)
        if not orderbook:
            return None

        bids = orderbook.get("bids", [])
        asks = orderbook.get("asks", [])

        if not bids or not asks:
            return None

        best_bid = float(bids[0]["price"]) if bids else 0
        best_ask = float(asks[0]["price"]) if asks else 1

        return (best_bid + best_ask) / 2

    def analyze_market_opportunity(self, market: Dict, threshold: float = 0.05) -> Dict:
        """
        Analyze a market for trading opportunities.

        Args:
            market: Market data dictionary
            threshold: Minimum edge required to consider opportunity

        Returns:
            Analysis results
        """
        analysis = {
            "market_slug": market.get("slug", "unknown"),
            "question": market.get("question", ""),
            "opportunities": []
        }

        # Check each outcome
        outcomes = market.get("outcomes", [])
        for outcome in outcomes:
            token_id = outcome.get("token_id")
            if not token_id:
                continue

            price = self.get_midpoint_price(token_id)
            if price is None:
                continue

            # Simple strategy: look for mispriced outcomes
            # This is a placeholder - implement your own strategy here
            analysis["opportunities"].append({
                "outcome": outcome.get("outcome"),
                "token_id": token_id,
                "current_price": price,
                "suggested_action": "HOLD"  # Replace with actual strategy
            })

        return analysis

    def monitor_markets(self, interval: int = 60, max_iterations: int = None):
        """
        Continuously monitor markets for trading opportunities.

        Args:
            interval: Time in seconds between market checks
            max_iterations: Maximum number of iterations (None for infinite)
        """
        iteration = 0
        print(f"Starting market monitoring (checking every {interval}s)...")

        while max_iterations is None or iteration < max_iterations:
            try:
                print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Checking markets...")

                markets = self.get_markets(limit=5)

                for market in markets:
                    analysis = self.analyze_market_opportunity(market)

                    if analysis["opportunities"]:
                        print(f"\nMarket: {analysis['question'][:80]}...")
                        for opp in analysis["opportunities"]:
                            print(f"  {opp['outcome']}: ${opp['current_price']:.3f} - {opp['suggested_action']}")

                iteration += 1

                if max_iterations is None or iteration < max_iterations:
                    time.sleep(interval)

            except KeyboardInterrupt:
                print("\n\nStopping market monitoring...")
                break
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
                time.sleep(interval)

    def get_account_balance(self) -> Optional[float]:
        """
        Get the USDC balance for the bot's account.

        Returns:
            USDC balance as float
        """
        if not self.account:
            print("No account configured")
            return None

        # USDC contract on Polygon
        usdc_address = "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174"
        usdc_abi = [
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "decimals",
                "outputs": [{"name": "", "type": "uint8"}],
                "type": "function"
            }
        ]

        try:
            contract = self.w3.eth.contract(address=usdc_address, abi=usdc_abi)
            balance = contract.functions.balanceOf(self.account.address).call()
            decimals = contract.functions.decimals().call()
            return balance / (10 ** decimals)
        except Exception as e:
            print(f"Error fetching balance: {e}")
            return None

    def display_summary(self):
        """
        Display a summary of bot status and configuration.
        """
        print("=" * 60)
        print("Polymarket Bot Summary")
        print("=" * 60)

        if self.account:
            print(f"Account Address: {self.account.address}")
            balance = self.get_account_balance()
            if balance is not None:
                print(f"USDC Balance: ${balance:.2f}")
        else:
            print("Account: Not configured (read-only mode)")

        print(f"RPC URL: {self.rpc_url}")
        print(f"API Base: {self.api_base}")

        # Fetch and display a few markets
        print("\nTop 5 Active Markets:")
        markets = self.get_markets(limit=5)
        for i, market in enumerate(markets, 1):
            question = market.get("question", "Unknown")[:70]
            print(f"  {i}. {question}...")

        print("=" * 60)


def main():
    """
    Main entry point for the bot.
    """
    print("Polymarket Trading Bot")
    print("=" * 60)

    # Initialize bot
    bot = PolymarketBot()

    # Display summary
    bot.display_summary()

    # Start monitoring markets
    print("\nStarting market monitor...")
    bot.monitor_markets(interval=30, max_iterations=5)


if __name__ == "__main__":
    main()
