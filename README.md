# Service on Internet

This is a simple service deployed on Cloudflare Workers.

## Base URL
`https://service-on-internet.ruicao-mcp-test.workers.dev`

## Endpoints

### 1. Ping
Check if the service is running.

```bash
curl https://service-on-internet.ruicao-mcp-test.workers.dev/ping
```

**Response:**
```json
{
  "path": "/helloworld",
  "message": "Hello, World!"
}
```

### 2. Setup Connector
Store a `nonce` and `user_id` for a specific connector.

```bash
curl "https://service-on-internet.ruicao-mcp-test.workers.dev/setupConnector/YOUR_CONNECTOR_ID?nonce=YOUR_NONCE&user_id=YOUR_USER_ID"
```

**Example:**
```bash
curl "https://service-on-internet.ruicao-mcp-test.workers.dev/setupConnector/test_conn?nonce=123&user_id=user_456"
```

### 3. Validate User ID
Retrieve the stored `nonce` and `user_id` using the connector ID and provide a `consent_flow_state`.

```bash
curl "https://service-on-internet.ruicao-mcp-test.workers.dev/validateUserId/YOUR_CONNECTOR_ID?consent_flow_state=YOUR_STATE"
```

**Example:**
```bash
curl "https://service-on-internet.ruicao-mcp-test.workers.dev/validateUserId/test_conn?consent_flow_state=approved"
```

**Response:**
```json
{
  "url": "connectorcredentials.googleapis.com/v1/test_conn/credentials:finalize",
  "post_body": {
    "consent_flow_state": "approved",
    "user_id": "user_456",
    "nonce": "123"
  }
}
```

### 4. Test Outbound API Call
Verify that the service can make external API calls (POST to httpbin.org).

```bash
curl https://service-on-internet.ruicao-mcp-test.workers.dev/test-outbound
```

**Response:**
```
External API Success! Response from httpbin:
{
  "args": {}, 
  "data": "{\"message\": \"Hello from Cloudflare Worker!\", \"target\": \"connectorcredentials.googleapis.com\"}", 
  "files": {}, 
  "form": {}, 
  ...
}
```
