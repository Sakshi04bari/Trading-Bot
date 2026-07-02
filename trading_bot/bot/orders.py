import logging
from typing import Dict, Optional, Any
from dataclasses import dataclass
from datetime import datetime

from .client import BinanceFuturesClient
from .validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
    validate_time_in_force,
    ValidationError
)

logger = logging.getLogger("trading_bot")

@dataclass
class OrderRequest:
    """Represents an order request"""
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None
    time_in_force: str = "GTC"

class OrderManager:
    """Manages order placement and tracking"""
    
    def __init__(self, client: BinanceFuturesClient):
        """
        Initialize OrderManager
        
        Args:
            client: BinanceFuturesClient instance
        """
        self.client = client
        logger.info("OrderManager initialized")
    
    def validate_order_request(self, request: OrderRequest) -> bool:
        """
        Validate all order parameters
        
        Args:
            request: OrderRequest object
            
        Returns:
            True if valid
            
        Raises:
            ValidationError: If any validation fails
        """
        try:
            validate_symbol(request.symbol)
            validate_side(request.side)
            validate_order_type(request.order_type)
            validate_quantity(str(request.quantity))
            
            if request.order_type != "MARKET":
                validate_price(str(request.price) if request.price else None, request.order_type)
            
            if request.order_type == "STOP_LOSS_LIMIT":
                validate_stop_price(str(request.stop_price) if request.stop_price else None, request.order_type)
            
            validate_time_in_force(request.time_in_force)
            
            logger.info("Order request validation passed")
            return True
            
        except ValidationError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
    
    def place_order(self, request: OrderRequest) -> Dict[str, Any]:
        """
        Place an order after validation
        
        Args:
            request: OrderRequest object
            
        Returns:
            Order response from API
            
        Raises:
            Exception: If order placement fails
        """
        logger.info("=" * 60)
        logger.info("ORDER REQUEST SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Symbol: {request.symbol}")
        logger.info(f"Side: {request.side}")
        logger.info(f"Type: {request.order_type}")
        logger.info(f"Quantity: {request.quantity}")
        if request.price:
            logger.info(f"Price: {request.price}")
        if request.stop_price:
            logger.info(f"Stop Price: {request.stop_price}")
        logger.info(f"Time in Force: {request.time_in_force}")
        logger.info("=" * 60)
        
        # Validate
        self.validate_order_request(request)
        
        # Place order
        try:
            response = self.client.place_order(
                symbol=request.symbol,
                side=request.side,
                order_type=request.order_type,
                quantity=request.quantity,
                price=request.price,
                stop_price=request.stop_price,
                time_in_force=request.time_in_force
            )
            
            # Log response
            logger.info("=" * 60)
            logger.info("ORDER RESPONSE DETAILS")
            logger.info("=" * 60)
            logger.info(f"Order ID: {response.get('orderId')}")
            logger.info(f"Symbol: {response.get('symbol')}")
            logger.info(f"Status: {response.get('status')}")
            logger.info(f"Side: {response.get('side')}")
            logger.info(f"Type: {response.get('type')}")
            logger.info(f"Quantity: {response.get('origQty')}")
            logger.info(f"Executed Quantity: {response.get('executedQty')}")
            if response.get('avgPrice'):
                logger.info(f"Average Price: {response.get('avgPrice')}")
            if response.get('price'):
                logger.info(f"Price: {response.get('price')}")
            logger.info(f"Timestamp: {datetime.fromtimestamp(response.get('time')/1000)}")
            logger.info("=" * 60)
            logger.info("✓ ORDER PLACED SUCCESSFULLY")
            logger.info("=" * 60)
            
            return response
            
        except Exception as e:
            logger.error(f"✗ ORDER PLACEMENT FAILED: {str(e)}")
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get the status of an existing order
        
        Args:
            symbol: Trading pair
            order_id: Order ID
            
        Returns:
            Order details
        """
        try:
            order = self.client.get_order(symbol, order_id)
            logger.info(f"Order {order_id} status: {order.get('status')}")
            return order
        except Exception as e:
            logger.error(f"Failed to get order status: {str(e)}")
            raise
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an existing order
        
        Args:
            symbol: Trading pair
            order_id: Order ID
            
        Returns:
            Cancellation response
        """
        try:
            response = self.client.cancel_order(symbol, order_id)
            logger.info(f"Order {order_id} cancelled successfully")
            return response
        except Exception as e:
            logger.error(f"Failed to cancel order: {str(e)}")
            raise
