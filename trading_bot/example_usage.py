#!/usr/bin/env python3
"""
Example usage of the Trading Bot programmatically
Shows how to use the bot in your own Python applications
"""

import os
from dotenv import load_dotenv

from bot import (
    BinanceFuturesClient,
    OrderManager,
    OrderRequest,
    setup_logging,
    ValidationError
)

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logging()

def main():
    """Example usage of the trading bot"""
    
    # Get API credentials from environment
    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')
    
    if not api_key or not api_secret:
        print("❌ Please set BINANCE_API_KEY and BINANCE_API_SECRET in .env or environment")
        return
    
    try:
        # Initialize client
        print("\n1. Initializing Binance client...")
        client = BinanceFuturesClient(api_key, api_secret)
        manager = OrderManager(client)
        print("✓ Client initialized successfully")
        
        # Example 1: Get account info
        print("\n2. Fetching account information...")
        try:
            account = client.get_account_balance()
            print(f"✓ Account fetched. Total wallet balance: {account.get('totalWalletBalance')} USDT")
        except Exception as e:
            print(f"⚠ Could not fetch account (might need higher API permission): {str(e)}")
        
        # Example 2: Place a MARKET order
        print("\n3. Placing MARKET order...")
        try:
            market_request = OrderRequest(
                symbol="BTCUSDT",
                side="BUY",
                order_type="MARKET",
                quantity=0.001  # Small amount for testnet
            )
            
            print(f"   Request: {market_request.symbol} {market_request.side} {market_request.quantity}")
            
            market_response = manager.place_order(market_request)
            print(f"✓ Market order placed! Order ID: {market_response.get('orderId')}")
            market_order_id = market_response.get('orderId')
            
        except ValidationError as e:
            print(f"⚠ Validation error: {str(e)}")
            market_order_id = None
        except Exception as e:
            print(f"⚠ Error placing market order: {str(e)}")
            market_order_id = None
        
        # Example 3: Place a LIMIT order
        print("\n4. Placing LIMIT order...")
        try:
            limit_request = OrderRequest(
                symbol="ETHUSDT",
                side="BUY",
                order_type="LIMIT",
                quantity=0.1,
                price=1000,  # Very low price so it doesn't fill immediately
                time_in_force="GTC"
            )
            
            print(f"   Request: {limit_request.symbol} {limit_request.side} {limit_request.quantity} @ {limit_request.price}")
            
            limit_response = manager.place_order(limit_request)
            print(f"✓ Limit order placed! Order ID: {limit_response.get('orderId')}")
            limit_order_id = limit_response.get('orderId')
            
        except ValidationError as e:
            print(f"⚠ Validation error: {str(e)}")
            limit_order_id = None
        except Exception as e:
            print(f"⚠ Error placing limit order: {str(e)}")
            limit_order_id = None
        
        # Example 4: Place a STOP-LIMIT order
        print("\n5. Placing STOP-LIMIT order...")
        try:
            stop_limit_request = OrderRequest(
                symbol="BNBUSDT",
                side="SELL",
                order_type="STOP_LOSS_LIMIT",
                quantity=1,
                stop_price=500,
                price=499,
                time_in_force="GTC"
            )
            
            print(f"   Request: {stop_limit_request.symbol} {stop_limit_request.side} {stop_limit_request.quantity}")
            print(f"   Stop: {stop_limit_request.stop_price}, Limit: {stop_limit_request.price}")
            
            stop_limit_response = manager.place_order(stop_limit_request)
            print(f"✓ Stop-limit order placed! Order ID: {stop_limit_response.get('orderId')}")
            stop_limit_order_id = stop_limit_response.get('orderId')
            
        except ValidationError as e:
            print(f"⚠ Validation error: {str(e)}")
            stop_limit_order_id = None
        except Exception as e:
            print(f"⚠ Error placing stop-limit order: {str(e)}")
            stop_limit_order_id = None
        
        # Example 5: Check order status
        if market_order_id:
            print(f"\n6. Checking status of market order {market_order_id}...")
            try:
                status = manager.get_order_status("BTCUSDT", market_order_id)
                print(f"✓ Status: {status.get('status')}")
                print(f"  Executed: {status.get('executedQty')} BTC")
                print(f"  Average Price: {status.get('avgPrice')}")
            except Exception as e:
                print(f"⚠ Error checking status: {str(e)}")
        
        # Example 6: Cancel a limit order
        if limit_order_id:
            print(f"\n7. Cancelling limit order {limit_order_id}...")
            try:
                cancel_response = manager.cancel_order("ETHUSDT", limit_order_id)
                print(f"✓ Order cancelled successfully")
                print(f"  Final status: {cancel_response.get('status')}")
            except Exception as e:
                print(f"⚠ Error cancelling order: {str(e)}")
        
        # Example 7: Error handling - Invalid input
        print("\n8. Testing input validation...")
        try:
            bad_request = OrderRequest(
                symbol="INVALID",  # This will fail validation
                side="BUY",
                order_type="MARKET",
                quantity=0.1
            )
            manager.place_order(bad_request)
        except ValidationError as e:
            print(f"✓ Validation caught error as expected: {str(e)}")
        except Exception as e:
            print(f"⚠ Unexpected error: {str(e)}")
        
        print("\n" + "=" * 60)
        print("✓ All examples completed!")
        print("=" * 60)
        print("\nCheck logs/trading_bot.log for detailed operation logs")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        logger.error(f"Fatal error in example: {str(e)}")

if __name__ == "__main__":
    main()
