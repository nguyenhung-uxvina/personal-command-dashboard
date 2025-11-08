# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Gold Price Tracker** - a real-time web dashboard for monitoring gold prices with historical data logging, price alerts, and trend analysis. Built with Flask, Flask-SocketIO, and SQLite.

## Development Commands

### Running the Application

**Windows:**
```bash
start.bat
```

**Linux/Mac:**
```bash
./start.sh
```

**Manual start:**
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

The application runs on `http://localhost:5000`

### Dependencies

Core dependencies (from requirements.txt):
- Flask 3.0.0 (web framework)
- flask-socketio 5.3.5 (WebSocket support)
- requests 2.31.0 (API calls)
- python-socketio 5.10.0
- eventlet 0.33.3

## Architecture

### Application Structure

```
gold-tracker/
├── app.py              # Main Flask application with API endpoints
├── templates/
│   └── index.html      # Frontend dashboard (single-page app)
├── gold_prices.db      # SQLite database (auto-created)
└── requirements.txt
```

### Core Components

**Backend (app.py):**

1. **Flask App & SocketIO Server** (lines 10-12)
   - Serves the dashboard and handles WebSocket connections
   - CORS enabled for real-time updates

2. **Database Layer** (lines 17-39)
   - SQLite database: `gold_prices.db`
   - Tables:
     - `price_history`: Stores timestamp, price, currency, unit
     - `price_alerts`: Stores alert_type, threshold, enabled status, last_triggered

3. **Price Fetching System** (lines 41-88)
   - Multi-API fallback strategy:
     1. GoldAPI.io (primary)
     2. Metals-API.com
     3. GoldPrice.org
     4. Simulated data (fallback when all APIs fail)
   - Returns price per troy ounce in USD

4. **Background Monitoring Thread** (lines 138-162)
   - Daemon thread that runs continuously
   - Fetches price every 30 seconds
   - Stores in database
   - Checks alerts
   - Broadcasts updates via WebSocket

5. **Alert System** (lines 99-136)
   - Supports "above" and "below" threshold alerts
   - 1-hour cooldown to prevent spam
   - Triggers broadcast notifications to all clients

**API Endpoints:**

- `GET /` - Serve dashboard
- `GET /api/current-price` - Latest price (line 169)
- `GET /api/history?hours=N` - Historical data (line 183)
- `GET /api/analysis` - Price change analysis for 1h, 24h, 7d (line 198)
- `GET /api/alerts` - List all alerts (line 255)
- `POST /api/alerts` - Create alert (line 268)
- `DELETE /api/alerts?id=X` - Delete alert (line 284)

**WebSocket Events:**

- `connect` - Client connects, receives immediate price update (line 295)
- `price_update` - Server broadcasts to all clients with price, timestamp, alerts (line 150)

**Frontend (templates/index.html):**

- Single-page application with real-time updates
- Uses Socket.IO client for WebSocket connection
- Chart.js for price history visualization
- Three main cards:
  1. Current Price Display
  2. Price Changes (1h, 24h, 7d)
  3. Price Alerts Management
- Interactive time-range chart (1H, 6H, 24H, 7D views)

### Key Implementation Details

**Threading Model:**
- Background daemon thread runs `price_monitor_thread()` continuously
- Updates are pushed to all connected clients via SocketIO
- Flask app runs with `debug=False` to prevent threading conflicts

**Data Flow:**
1. Background thread fetches price every 30 seconds
2. Price stored in SQLite database
3. Alerts checked against thresholds
4. WebSocket broadcast sent to all connected clients
5. Frontend updates UI in real-time

**Configuration Points:**

- Update frequency: `time.sleep(30)` in app.py:159
- Server port: app.py:326 (default: 5000)
- Alert cooldown: 1 hour (app.py:120)
- Secret key: app.py:11 (should be changed for production)

## Important Notes

- The application uses a **SQLite database** that is auto-created on first run
- **WebSocket connection** is critical for real-time updates
- The app runs with `debug=False` to prevent reloader from creating duplicate threads
- API keys shown are demo/free-tier keys; real APIs may require registration
- The fallback simulated data uses base price ~$2650 (approximate 2024 gold price)
