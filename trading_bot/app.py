#!/usr/bin/env python3
"""
Trading Bot Web UI - Flask application for trading bot
"""

import logging
from flask import Flask, render_template, request, jsonify, session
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

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'your-secret-key-change-this')

# Global clients (in production, use proper session management)
clients = {}

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/api/setup', methods=['POST'])
def api_setup():
    """Setup API credentials"""
    try:
        data = request.get_json()
        api_key = data.get('api_key', '').strip()
        api_secret = data.get('api_secret', '').strip()
        
        if not api_key or not api_secret:
            return jsonify({'success': False, 'error': 'API key and secret are required'}), 400
        
        # Initialize client
        client = BinanceFuturesClient(api_key, api_secret)
        manager = OrderManager(client)
        
        # Store in session
        session_id = request.sid if hasattr(request, 'sid') else 'default'
        clients[session_id] = {'client': client, 'manager': manager}
        
        logger.info("API credentials setup via web interface")
        return jsonify({'success': True, 'message': 'API credentials configured'})
    
    except Exception as e:
        logger.error(f"Setup error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/place-order', methods=['POST'])
def api_place_order():
    """Place an order"""
    try:
        data = request.get_json()
        session_id = request.sid if hasattr(request, 'sid') else 'default'
        
        if session_id not in clients:
            return jsonify({'success': False, 'error': 'Please setup API credentials first'}), 400
        
        manager = clients[session_id]['manager']
        
        # Extract data
        symbol = data.get('symbol', '').upper()
        side = data.get('side', '').upper()
        order_type = data.get('order_type', '').upper()
        quantity = float(data.get('quantity', 0))
        price = float(data.get('price', 0)) if data.get('price') else None
        stop_price = float(data.get('stop_price', 0)) if data.get('stop_price') else None
        time_in_force = data.get('time_in_force', 'GTC').upper()
        
        # Create request
        request_obj = OrderRequest(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=time_in_force
        )
        
        # Place order
        response = manager.place_order(request_obj)
        
        logger.info(f"Order placed via web: {response.get('orderId')}")
        
        return jsonify({
            'success': True,
            'order_id': response.get('orderId'),
            'status': response.get('status'),
            'executed_qty': response.get('executedQty'),
            'avg_price': response.get('avgPrice'),
            'response': response
        })
    
    except ValidationError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify({'success': False, 'error': f'Validation error: {str(e)}'}), 400
    except Exception as e:
        logger.error(f"Order placement error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/order-status', methods=['POST'])
def api_order_status():
    """Get order status"""
    try:
        data = request.get_json()
        session_id = request.sid if hasattr(request, 'sid') else 'default'
        
        if session_id not in clients:
            return jsonify({'success': False, 'error': 'Please setup API credentials first'}), 400
        
        manager = clients[session_id]['manager']
        
        symbol = data.get('symbol', '').upper()
        order_id = int(data.get('order_id', 0))
        
        order = manager.get_order_status(symbol, order_id)
        
        return jsonify({
            'success': True,
            'order': order
        })
    
    except Exception as e:
        logger.error(f"Get order status error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/cancel-order', methods=['POST'])
def api_cancel_order():
    """Cancel an order"""
    try:
        data = request.get_json()
        session_id = request.sid if hasattr(request, 'sid') else 'default'
        
        if session_id not in clients:
            return jsonify({'success': False, 'error': 'Please setup API credentials first'}), 400
        
        manager = clients[session_id]['manager']
        
        symbol = data.get('symbol', '').upper()
        order_id = int(data.get('order_id', 0))
        
        response = manager.cancel_order(symbol, order_id)
        
        logger.info(f"Order cancelled via web: {order_id}")
        
        return jsonify({
            'success': True,
            'message': f'Order {order_id} cancelled',
            'response': response
        })
    
    except Exception as e:
        logger.error(f"Cancel order error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def api_health():
    """Health check"""
    return jsonify({'status': 'ok', 'version': '1.0.0'})

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')
