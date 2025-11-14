# Notification Service (Module D)

## Overview
Multi-channel notification service that sends alerts via email, SMS, and in-app notifications.

## Features
- Email notifications
- SMS alerts
- Push notifications
- Notification preferences management
- Event-driven notification triggers

## Dependencies
- **Direct**: Auth Service (A), Payment Service (C)
- **Event Consumers**: Kafka topics from Payment and KYC services

## Cascade Impact

This service listens to events from upstream services:

1. **From Auth Service (A)**:
   - `user.created` - Send welcome notification
   - `user.kyc_updated` - Send KYC status update notification

2. **From Payment Service (C)**:
   - `payment.completed` - Send payment confirmation
   - `payment.failed` - Send failure alert

3. **From KYC Service (E)**:
   - Events about KYC verification

## Tech Stack
- Python 3.11+
- FastAPI
- Kafka (event streaming)
- httpx (service communication)

## Installation

```bash
pip install -r requirements.txt
```

## Configuration
Update `.env`:
- AUTH_SERVICE_URL
- PAYMENT_SERVICE_URL
- KAFKA_BOOTSTRAP_SERVERS

## Running the Service

### Option 1: Direct Python
```bash
python main.py
```

### Option 2: Docker Compose
```bash
docker-compose up -d
```

Runs on port 8004.

## API Endpoints

### Notifications
- `POST /api/notifications/send` - Send notification to user
- `GET /api/notifications/history` - Get notification history
- `POST /api/notifications/preferences` - Update notification preferences

### Health Check
- `GET /health` - Service health + dependency status

## Events Consumed

The service listens to Kafka topics:
- `user.created` - New user registration
- `user.kyc_updated` - KYC status changes
- `payment.completed` - Successful payments
- `payment.failed` - Failed payments

## Testing

```bash
# Send notification
curl -X POST http://localhost:8004/api/notifications/send \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "message": "Test notification",
    "notification_type": "email"
  }'
```

## Cascade Sensitivity

This service depends on upstream events and data schemas:

- If Auth Service (A) changes user fields → Update user profile lookups
- If Payment Service (C) changes payment status values → Update event handlers
- If KYC Service (E) changes verification process → Update notification templates

## Monitoring
- Health endpoint shows Auth and Payment service status
- Track notification delivery success rates
- Monitor event processing delays
- Alert on failed service dependencies
