"""
Sinch Webhook Handler
A Flask application to receive and process Sinch webhooks
"""

import os
import json
import hmac
import hashlib
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load secret token from environment variable
SECRET_TOKEN = os.environ.get('SINCH_SECRET_TOKEN', '')


def verify_signature(payload, signature):
    """
    Verify the webhook signature using HMAC-SHA256
    """
    if not SECRET_TOKEN:
        print("WARNING: No secret token configured")
        return True
    
    expected_signature = hmac.new(
        SECRET_TOKEN.encode('utf-8'),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(signature, expected_signature)


@app.route('/webhook', methods=['POST'])
def webhook_handler():
    """
    Main webhook endpoint for Sinch
    Handles the following trigger types:
    - MESSAGE_DELIVERY
    - MESSAGE_INBOUND
    - MESSAGE_SUBMIT
    """
    try:
        # Get the raw payload
        payload = request.get_data()
        
        # Verify signature if present
        signature = request.headers.get('X-Sinch-Signature', '')
        if signature and not verify_signature(payload, signature):
            print("ERROR: Invalid signature")
            return jsonify({"error": "Invalid signature"}), 401
        
        # Parse JSON data
        data = request.get_json()
        
        # Print timestamp
        print(f"\n{'='*60}")
        print(f"Webhook received at: {datetime.now().isoformat()}")
        print(f"{'='*60}")
        
        # Print headers
        print("\n--- Headers ---")
        for header, value in request.headers.items():
            print(f"{header}: {value}")
        
        # Print the webhook data
        print("\n--- Webhook Data ---")
        print(json.dumps(data, indent=2))
        
        # Identify webhook type
        webhook_type = data.get('type', 'UNKNOWN')
        print(f"\n--- Webhook Type: {webhook_type} ---")
        
        # Process based on webhook type
        if webhook_type == 'MESSAGE_INBOUND':
            print("\n[MESSAGE_INBOUND] Incoming message received")
            message = data.get('message', {})
            print(f"From: {message.get('from', 'N/A')}")
            print(f"To: {message.get('to', 'N/A')}")
            print(f"Body: {message.get('body', 'N/A')}")
            
        elif webhook_type == 'MESSAGE_DELIVERY':
            print("\n[MESSAGE_DELIVERY] Delivery status update")
            status = data.get('status', 'N/A')
            message_id = data.get('message_id', 'N/A')
            print(f"Message ID: {message_id}")
            print(f"Status: {status}")
            
        elif webhook_type == 'MESSAGE_SUBMIT':
            print("\n[MESSAGE_SUBMIT] Message submitted")
            message_id = data.get('message_id', 'N/A')
            print(f"Message ID: {message_id}")
            
        else:
            print(f"\n[{webhook_type}] Webhook received")
        
        print(f"\n{'='*60}\n")
        
        # Return success response
        return jsonify({"status": "success", "message": "Webhook processed"}), 200
        
    except Exception as e:
        print(f"\nERROR processing webhook: {str(e)}")
        return jsonify({"error": str(e)}), 500


@app.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    """
    return jsonify({
        "status": "healthy",
        "service": "sinch-webhook-handler",
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/', methods=['GET'])
def index():
    """
    Root endpoint
    """
    return jsonify({
        "service": "Sinch Webhook Handler",
        "version": "1.0.0",
        "endpoints": {
            "webhook": "/webhook (POST)",
            "health": "/health (GET)"
        }
    }), 200


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print(f"Starting Sinch Webhook Handler on port {port}")
    print(f"Webhook endpoint: http://localhost:{port}/webhook")
    print(f"Health check: http://localhost:{port}/health")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
