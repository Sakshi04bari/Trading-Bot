import logging
import requests
import json
from typing import Dict, Optional, Any
from datetime import datetime
import hmac
import hashlib
from urllib.parse import urlencode
import time

logger = logging.getLogger("trading_bot")

class BinanceFuturesClient:
    """
    Binance Futures Testnet REST API Client
    """
    
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize Binance Futures client
        
        Args:
            api_key: Your Binance Futures API key
            api_secret: Your Binance Futures API secret
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret are required")
        
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "User-Agent": "TradingBot/1.0"
        })
        
        logger.info("Binance Futures client initialized")
    
    def _generate_signature(self, params: Dict) -> str:
        """Generate request signature for Binance API"""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        signed: bool = False
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query/body parameters
            signed: Whether request needs signature
            
        Returns:
            Response JSON as dict
            
        Raises:
            Exception: If API request fails
        """
        url = f"{self.BASE_URL}{endpoint}"
        
        if params is None:
            params = {}
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['signature'] = self._generate_signature(params)
        
        try:
            logger.debug(f"{method} {url} - Params: {params}")
            
            if method == "GET":
                response = self.session.get(url, params=params)
            elif method == "POST":
                response = self.session.post(url, params=params)
            elif method == "DELETE":
                response = self.session.delete(url, params=params)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            result = response.json()
            
            logger.debug(f"API Response: {json.dumps(result, indent=2)}")
            return result
            
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Network error connecting to Binance: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except requests.exceptions.Timeout as e:
            error_msg = f"Request timeout: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except requests.exceptions.HTTPError as e:
            try:
                error_data = e.response.json()
                error_msg = f"Binance API Error {e.response.status_code}: {error_data.get('msg', str(e))}"
            except:
                error_msg = f"HTTP Error {e.response.status_code}: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            order_type: MARKET, LIMIT, STOP_LOSS_LIMIT
            quantity: Order quantity
            price: Limit price (required for LIMIT orders)
            stop_price: Stop price (required for STOP_LOSS_LIMIT)
            time_in_force: GTC, IOC, or FOK
            
        Returns:
            Order response from Binance
        """
        params = {
            'symbol': symbol,
            'side': side,
            'type': order_type,
            'quantity': quantity,
        }
        
        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price required for LIMIT orders")
            params['price'] = price
            params['timeInForce'] = time_in_force
        
        elif order_type == "STOP_LOSS_LIMIT":
            if price is None or stop_price is None:
                raise ValueError("Price and stopPrice required for STOP_LOSS_LIMIT orders")
            params['price'] = price
            params['stopPrice'] = stop_price
            params['timeInForce'] = time_in_force
        
        logger.info(f"Placing {order_type} order: {symbol} {side} {quantity}")
        logger.info(f"Order params: {params}")
        
        response = self._make_request(
            "POST",
            "/fapi/v1/order",
            params=params,
            signed=True
        )
        
        logger.info(f"Order placed successfully. Order ID: {response.get('orderId')}")
        return response
    
    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Get order status"""
        params = {
            'symbol': symbol,
            'orderId': order_id
        }
        logger.info(f"Fetching order {order_id} for {symbol}")
        return self._make_request(
            "GET",
            "/fapi/v1/order",
            params=params,
            signed=True
        )
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an order"""
        params = {
            'symbol': symbol,
            'orderId': order_id
        }
        logger.info(f"Cancelling order {order_id} for {symbol}")
        return self._make_request(
            "DELETE",
            "/fapi/v1/order",
            params=params,
            signed=True
        )
    
    def get_account_balance(self) -> Dict[str, Any]:
        """Get account balance and positions"""
        logger.info("Fetching account balance")
        return self._make_request(
            "GET",
            "/fapi/v2/account",
            signed=True
        )
