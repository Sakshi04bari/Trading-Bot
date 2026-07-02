import logging
from typing import Tuple, Optional

logger = logging.getLogger("trading_bot")

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

def validate_symbol(symbol: str) -> str:
    """
    Validate trading symbol format (e.g., BTCUSDT)
    """
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    symbol = symbol.upper().strip()
    
    if len(symbol) < 6:
        raise ValidationError(f"Invalid symbol: {symbol}. Expected format like BTCUSDT")
    
    if not symbol.replace("USDT", "").isalpha():
        raise ValidationError(f"Invalid symbol: {symbol}. Must contain only letters")
    
    logger.debug(f"Symbol validated: {symbol}")
    return symbol

def validate_side(side: str) -> str:
    """
    Validate order side (BUY or SELL)
    """
    if not side:
        raise ValidationError("Side cannot be empty")
    
    side = side.upper().strip()
    
    if side not in ["BUY", "SELL"]:
        raise ValidationError(f"Invalid side: {side}. Must be BUY or SELL")
    
    logger.debug(f"Side validated: {side}")
    return side

def validate_order_type(order_type: str) -> str:
    """
    Validate order type (MARKET, LIMIT, STOP_LOSS_LIMIT, etc.)
    """
    if not order_type:
        raise ValidationError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    valid_types = ["MARKET", "LIMIT", "STOP_LOSS_LIMIT", "TAKE_PROFIT_LIMIT"]
    
    if order_type not in valid_types:
        raise ValidationError(
            f"Invalid order type: {order_type}. "
            f"Supported types: {', '.join(valid_types)}"
        )
    
    logger.debug(f"Order type validated: {order_type}")
    return order_type

def validate_quantity(quantity: str) -> float:
    """
    Validate order quantity
    """
    if not quantity:
        raise ValidationError("Quantity cannot be empty")
    
    try:
        qty = float(quantity)
    except ValueError:
        raise ValidationError(f"Invalid quantity: {quantity}. Must be a number")
    
    if qty <= 0:
        raise ValidationError(f"Quantity must be positive, got: {qty}")
    
    logger.debug(f"Quantity validated: {qty}")
    return qty

def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate order price.
    Required for LIMIT orders, optional for MARKET orders.
    """
    if order_type == "MARKET":
        return None
    
    if not price:
        raise ValidationError(f"Price is required for {order_type} orders")
    
    try:
        p = float(price)
    except ValueError:
        raise ValidationError(f"Invalid price: {price}. Must be a number")
    
    if p <= 0:
        raise ValidationError(f"Price must be positive, got: {p}")
    
    logger.debug(f"Price validated: {p}")
    return p

def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate stop price for Stop-Limit orders.
    """
    if order_type != "STOP_LOSS_LIMIT":
        return None
    
    if not stop_price:
        raise ValidationError("Stop price is required for STOP_LOSS_LIMIT orders")
    
    try:
        sp = float(stop_price)
    except ValueError:
        raise ValidationError(f"Invalid stop price: {stop_price}. Must be a number")
    
    if sp <= 0:
        raise ValidationError(f"Stop price must be positive, got: {sp}")
    
    logger.debug(f"Stop price validated: {sp}")
    return sp

def validate_time_in_force(time_in_force: str) -> str:
    """
    Validate time in force (GTC, IOC, FOK)
    """
    if not time_in_force:
        return "GTC"  # Default
    
    tif = time_in_force.upper().strip()
    valid_values = ["GTC", "IOC", "FOK"]
    
    if tif not in valid_values:
        raise ValidationError(
            f"Invalid timeInForce: {tif}. "
            f"Supported values: {', '.join(valid_values)}"
        )
    
    logger.debug(f"Time in force validated: {tif}")
    return tif
