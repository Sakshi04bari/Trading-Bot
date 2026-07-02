#!/usr/bin/env python3
"""
Trading Bot CLI - Interactive command-line interface for Binance Futures trading
"""

import os
import click
from typing import Optional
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

class Config:
    """Global configuration"""
    api_key: Optional[str] = None
    api_secret: Optional[str] = None
    client: Optional[BinanceFuturesClient] = None
    manager: Optional[OrderManager] = None

pass_config = click.make_pass_decorator(Config)

@click.group()
@click.pass_context
def cli(ctx):
    """Trading Bot - Place orders on Binance Futures Testnet"""
    ctx.ensure_object(Config)

@cli.command()
@click.option('--api-key', prompt='API Key', hide_input=True, help='Binance Futures API Key')
@click.option('--api-secret', prompt='API Secret', hide_input=True, help='Binance Futures API Secret')
@pass_config
def setup(config: Config, api_key: str, api_secret: str):
    """Setup API credentials"""
    try:
        config.api_key = api_key
        config.api_secret = api_secret
        config.client = BinanceFuturesClient(api_key, api_secret)
        config.manager = OrderManager(config.client)
        click.secho("✓ API credentials configured successfully!", fg='green')
        logger.info("API credentials configured")
    except Exception as e:
        click.secho(f"✗ Setup failed: {str(e)}", fg='red')
        logger.error(f"Setup failed: {str(e)}")

@cli.command()
@pass_config
def market_order(config: Config):
    """Place a MARKET order"""
    if not config.manager:
        click.secho("✗ Please run 'setup' first", fg='red')
        return
    
    try:
        symbol = click.prompt('Symbol (e.g., BTCUSDT)', type=str).upper()
        side = click.prompt('Side (BUY/SELL)', type=click.Choice(['BUY', 'SELL'], case_sensitive=False)).upper()
        quantity = click.prompt('Quantity', type=float)
        
        request = OrderRequest(
            symbol=symbol,
            side=side,
            order_type="MARKET",
            quantity=quantity
        )
        
        response = config.manager.place_order(request)
        
        click.echo("\n")
        click.secho("Order Details:", fg='cyan', bold=True)
        click.echo(f"  Order ID: {response.get('orderId')}")
        click.echo(f"  Status: {response.get('status')}")
        click.echo(f"  Executed: {response.get('executedQty')} {symbol}")
        if response.get('avgPrice'):
            click.echo(f"  Average Price: {response.get('avgPrice')}")
        
    except ValidationError as e:
        click.secho(f"✗ Validation error: {str(e)}", fg='red')
    except Exception as e:
        click.secho(f"✗ Error: {str(e)}", fg='red')
        logger.error(f"Market order error: {str(e)}")

@cli.command()
@pass_config
def limit_order(config: Config):
    """Place a LIMIT order"""
    if not config.manager:
        click.secho("✗ Please run 'setup' first", fg='red')
        return
    
    try:
        symbol = click.prompt('Symbol (e.g., BTCUSDT)', type=str).upper()
        side = click.prompt('Side (BUY/SELL)', type=click.Choice(['BUY', 'SELL'], case_sensitive=False)).upper()
        quantity = click.prompt('Quantity', type=float)
        price = click.prompt('Price', type=float)
        time_in_force = click.prompt(
            'Time in Force (GTC/IOC/FOK)',
            type=click.Choice(['GTC', 'IOC', 'FOK'], case_sensitive=False),
            default='GTC'
        ).upper()
        
        request = OrderRequest(
            symbol=symbol,
            side=side,
            order_type="LIMIT",
            quantity=quantity,
            price=price,
            time_in_force=time_in_force
        )
        
        response = config.manager.place_order(request)
        
        click.echo("\n")
        click.secho("Order Details:", fg='cyan', bold=True)
        click.echo(f"  Order ID: {response.get('orderId')}")
        click.echo(f"  Status: {response.get('status')}")
        click.echo(f"  Quantity: {response.get('origQty')} {symbol}")
        click.echo(f"  Price: {response.get('price')}")
        click.echo(f"  Executed: {response.get('executedQty')} {symbol}")
        
    except ValidationError as e:
        click.secho(f"✗ Validation error: {str(e)}", fg='red')
    except Exception as e:
        click.secho(f"✗ Error: {str(e)}", fg='red')
        logger.error(f"Limit order error: {str(e)}")

@cli.command()
@pass_config
def stop_limit_order(config: Config):
    """Place a STOP-LIMIT order"""
    if not config.manager:
        click.secho("✗ Please run 'setup' first", fg='red')
        return
    
    try:
        symbol = click.prompt('Symbol (e.g., BTCUSDT)', type=str).upper()
        side = click.prompt('Side (BUY/SELL)', type=click.Choice(['BUY', 'SELL'], case_sensitive=False)).upper()
        quantity = click.prompt('Quantity', type=float)
        stop_price = click.prompt('Stop Price', type=float)
        price = click.prompt('Limit Price', type=float)
        time_in_force = click.prompt(
            'Time in Force (GTC/IOC/FOK)',
            type=click.Choice(['GTC', 'IOC', 'FOK'], case_sensitive=False),
            default='GTC'
        ).upper()
        
        request = OrderRequest(
            symbol=symbol,
            side=side,
            order_type="STOP_LOSS_LIMIT",
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=time_in_force
        )
        
        response = config.manager.place_order(request)
        
        click.echo("\n")
        click.secho("Order Details:", fg='cyan', bold=True)
        click.echo(f"  Order ID: {response.get('orderId')}")
        click.echo(f"  Status: {response.get('status')}")
        click.echo(f"  Quantity: {response.get('origQty')} {symbol}")
        click.echo(f"  Stop Price: {response.get('stopPrice')}")
        click.echo(f"  Limit Price: {response.get('price')}")
        
    except ValidationError as e:
        click.secho(f"✗ Validation error: {str(e)}", fg='red')
    except Exception as e:
        click.secho(f"✗ Error: {str(e)}", fg='red')
        logger.error(f"Stop-limit order error: {str(e)}")

@cli.command()
@click.option('--symbol', prompt='Symbol', type=str, help='Trading symbol')
@click.option('--order-id', prompt='Order ID', type=int, help='Order ID to cancel')
@pass_config
def cancel(config: Config, symbol: str, order_id: int):
    """Cancel an existing order"""
    if not config.manager:
        click.secho("✗ Please run 'setup' first", fg='red')
        return
    
    try:
        response = config.manager.cancel_order(symbol.upper(), order_id)
        click.secho(f"✓ Order {order_id} cancelled successfully", fg='green')
        logger.info(f"Order {order_id} cancelled")
    except Exception as e:
        click.secho(f"✗ Error: {str(e)}", fg='red')

@cli.command()
@click.option('--symbol', prompt='Symbol', type=str, help='Trading symbol')
@click.option('--order-id', prompt='Order ID', type=int, help='Order ID')
@pass_config
def status(config: Config, symbol: str, order_id: int):
    """Check order status"""
    if not config.manager:
        click.secho("✗ Please run 'setup' first", fg='red')
        return
    
    try:
        order = config.manager.get_order_status(symbol.upper(), order_id)
        
        click.echo("\n")
        click.secho("Order Status:", fg='cyan', bold=True)
        click.echo(f"  Order ID: {order.get('orderId')}")
        click.echo(f"  Symbol: {order.get('symbol')}")
        click.echo(f"  Status: {order.get('status')}")
        click.echo(f"  Side: {order.get('side')}")
        click.echo(f"  Type: {order.get('type')}")
        click.echo(f"  Quantity: {order.get('origQty')}")
        click.echo(f"  Executed: {order.get('executedQty')}")
        if order.get('avgPrice'):
            click.echo(f"  Average Price: {order.get('avgPrice')}")
        
    except Exception as e:
        click.secho(f"✗ Error: {str(e)}", fg='red')

@cli.command()
@pass_config
def interactive(config: Config):
    """Interactive menu-driven trading"""
    if not config.manager:
        click.secho("✗ Please run 'setup' first", fg='red')
        return
    
    while True:
        click.echo("\n" + "=" * 50)
        click.secho("Trading Bot Menu", fg='cyan', bold=True)
        click.echo("=" * 50)
        click.echo("1. Place MARKET order")
        click.echo("2. Place LIMIT order")
        click.echo("3. Place STOP-LIMIT order")
        click.echo("4. Check order status")
        click.echo("5. Cancel order")
        click.echo("6. Exit")
        
        choice = click.prompt("Select option", type=click.Choice(['1', '2', '3', '4', '5', '6']))
        
        if choice == '1':
            ctx = click.Context(market_order)
            ctx.obj = config
            market_order.invoke(ctx)
        elif choice == '2':
            ctx = click.Context(limit_order)
            ctx.obj = config
            limit_order.invoke(ctx)
        elif choice == '3':
            ctx = click.Context(stop_limit_order)
            ctx.obj = config
            stop_limit_order.invoke(ctx)
        elif choice == '4':
            symbol = click.prompt('Symbol')
            order_id = click.prompt('Order ID', type=int)
            ctx = click.Context(status)
            ctx.obj = config
            ctx.params = {'symbol': symbol, 'order_id': order_id}
            status.invoke(ctx)
        elif choice == '5':
            symbol = click.prompt('Symbol')
            order_id = click.prompt('Order ID', type=int)
            ctx = click.Context(cancel)
            ctx.obj = config
            ctx.params = {'symbol': symbol, 'order_id': order_id}
            cancel.invoke(ctx)
        elif choice == '6':
            click.secho("Goodbye!", fg='green')
            break

if __name__ == '__main__':
    cli(obj=Config())
