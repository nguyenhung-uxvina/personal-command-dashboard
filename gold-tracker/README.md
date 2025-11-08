# Gold Price Tracker

A real-time web dashboard for tracking gold prices with historical data, price alerts, and trend analysis.

## Features

- **Real-time Price Monitoring**: Live gold price updates every 30 seconds via WebSocket
- **Price Alerts**: Set custom alerts for when gold price goes above or below specific thresholds
- **Historical Data Logging**: Automatic storage of all price data in SQLite database
- **Price Change Analysis**: View price changes over 1 hour, 24 hours, and 7 days with percentage calculations
- **Interactive Charts**: Visualize gold price trends with adjustable time ranges (1H, 6H, 24H, 7D)
- **Beautiful Dashboard**: Modern, responsive UI with real-time updates

## Installation

1. Make sure you have Python 3.7+ installed

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

1. Start the server:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

3. The dashboard will load and start receiving real-time gold price updates!

## How It Works

### Backend
- **Flask**: Web framework for serving the dashboard and API endpoints
- **Flask-SocketIO**: Enables real-time bidirectional communication between server and clients
- **SQLite**: Stores historical price data and alert configurations
- **Background Thread**: Continuously fetches gold prices every 30 seconds

### API Endpoints
- `GET /api/current-price`: Get the most recent gold price
- `GET /api/history?hours=24`: Get historical price data for specified hours
- `GET /api/analysis`: Get price change analysis (1h, 24h, 7d)
- `GET /api/alerts`: List all price alerts
- `POST /api/alerts`: Create a new price alert
- `DELETE /api/alerts?id=X`: Delete a specific alert

### Data Sources
The application uses free gold price APIs:
1. Primary: metals.live API
2. Fallback: metalpriceapi.com (demo mode)

## Usage

### Setting Price Alerts
1. Select alert type (Above/Below)
2. Enter price threshold in USD
3. Click "Add Alert"
4. You'll receive notifications when the price crosses your threshold

### Viewing Price History
- Click the time range buttons (1H, 6H, 24H, 7D) to adjust the chart view
- Hover over the chart to see specific price points
- Chart updates automatically every minute

### Price Change Analysis
The dashboard shows:
- Absolute price change (in USD)
- Percentage change
- Color-coded positive (green) and negative (red) changes

## Database

The application creates a SQLite database file `gold_prices.db` with two tables:

1. **price_history**: Stores all historical price data
   - id, timestamp, price, currency, unit

2. **price_alerts**: Stores user-configured alerts
   - id, alert_type, threshold, enabled, last_triggered

## Customization

### Change Update Frequency
Edit the sleep time in `app.py` line 123:
```python
time.sleep(30)  # Change 30 to desired seconds
```

### Change Port
Edit the last line in `app.py`:
```python
socketio.run(app, debug=True, host='0.0.0.0', port=5000)  # Change 5000 to desired port
```

### Add More APIs
Add additional fallback APIs in the `get_gold_price()` function in `app.py`

## Troubleshooting

**Problem**: No price data showing
- **Solution**: Check your internet connection. The app requires API access to fetch gold prices.

**Problem**: Charts not updating
- **Solution**: Check the browser console for errors. Ensure WebSocket connection is established.

**Problem**: Alerts not triggering
- **Solution**: Alerts have a 1-hour cooldown to prevent spam. Wait an hour or delete and recreate the alert.

## Technical Stack

- **Backend**: Python, Flask, Flask-SocketIO
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Database**: SQLite
- **Charting**: Chart.js
- **Real-time Communication**: Socket.IO

## License

This project is open source and available for educational purposes.

## Future Enhancements

- Add support for multiple precious metals (silver, platinum, palladium)
- Email/SMS notifications for alerts
- User authentication and personalized dashboards
- Export data to CSV/Excel
- Mobile app version
- Predictive price analysis using machine learning
