# Sinch Webhook Handler

A Python Flask application for receiving and processing Sinch webhooks.

## Requirements

- Python 3.9.16
- Flask
- pip

## Installation

1. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your Sinch secret token
   ```

## Running the Application

### Development Mode
```bash
python app.py
```

### Production Mode (with Gunicorn)
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Endpoints

- **POST /webhook** - Main webhook endpoint for Sinch
- **GET /health** - Health check endpoint
- **GET /** - Service information

## Sinch Webhook Configuration

Configure your Sinch webhook with the following settings:

### Basic Settings
- **Target Type:** HTTP
- **Target URL:** `http://your-hostname:5000/webhook` (replace with your actual hostname)
- **Secret Token:** Generate a secure token and add it to your `.env` file as `SINCH_SECRET_TOKEN`
- **Request Type:** Basic
- **Response Type:** JSON

### Webhook Triggers
Enable the following triggers in your Sinch dashboard:
1. **MESSAGE_INBOUND** - Incoming messages
2. **MESSAGE_DELIVERY** - Message delivery status updates
3. **MESSAGE_SUBMIT** - Message submission confirmations

### Authentication (OAuth - Optional)
If authentication is enabled:
- **Client ID:** Your Sinch OAuth client ID
- **Client Secret:** Your Sinch OAuth client secret
- **Token Endpoint:** Your OAuth token endpoint URL

> **Note:** Add these to your `.env` file if using OAuth authentication.

## Webhook Event Types

The application handles the following Sinch webhook event types:

### MESSAGE_INBOUND
Triggered when a message is received.
```json
{
  "type": "MESSAGE_INBOUND",
  "message": {
    "from": "sender_number",
    "to": "recipient_number",
    "body": "message content"
  }
}
```

### MESSAGE_DELIVERY
Triggered when message delivery status changes.
```json
{
  "type": "MESSAGE_DELIVERY",
  "message_id": "unique_message_id",
  "status": "delivered"
}
```

### MESSAGE_SUBMIT
Triggered when a message is submitted.
```json
{
  "type": "MESSAGE_SUBMIT",
  "message_id": "unique_message_id"
}
```

## Security

- The application verifies webhook signatures using HMAC-SHA256
- Always use HTTPS in production
- Keep your secret token secure and never commit it to version control
- The `.env` file is excluded from git via `.gitignore`

## Testing

Test the webhook endpoint:
```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{"type": "MESSAGE_INBOUND", "message": {"from": "123", "to": "456", "body": "test"}}'
```

Check health status:
```bash
curl http://localhost:5000/health
```

## Logs

All webhook events are printed to the console with:
- Timestamp
- Request headers
- Full webhook payload
- Parsed event details

## Production Deployment

For production deployment:
1. Use a production WSGI server (Gunicorn is included)
2. Set up a reverse proxy (nginx/Apache)
3. Enable HTTPS
4. Set `DEBUG=False` in your `.env` file
5. Use environment variables for sensitive data
6. Monitor logs and set up proper logging infrastructure

## Troubleshooting

- **Port already in use:** Change the `PORT` in `.env` file
- **Signature verification fails:** Ensure `SINCH_SECRET_TOKEN` matches the token in Sinch dashboard
- **Webhook not receiving data:** Check firewall settings and ensure your hostname is publicly accessible

## License

MIT
