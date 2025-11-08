# Personal Command Center Dashboard

A unified command-line dashboard that integrates weather, news, price tracking, and GitHub stats into context-aware modes for different times of the day.

## Features

### Smart Integrations
- **Weather**: Real-time weather data from Open-Meteo API (no API key needed)
- **News**: Hacker News aggregation with keyword filtering
- **Price Tracking**: Monitor price drops on tracked products
- **GitHub Stats**: Repository and activity tracking

### Context-Aware Modes
- **Morning Mode**: Complete briefing (weather + news + prices + GitHub)
- **Work Mode**: Focus on productivity (GitHub + tech news + weather)
- **Evening Mode**: Tomorrow's prep (weather forecast + price alerts + news summary)

### Smart Features
- **Intelligent Caching**: API responses cached to avoid rate limits
- **Graceful Degradation**: If one source fails, others still display
- **Beautiful Output**: Color-coded, emoji-enhanced terminal display
- **Configurable**: JSON config file for all preferences

## Installation

### Prerequisites
```bash
pip install requests beautifulsoup4
```

### Project Structure
```
Code Base/
├── dashboard.py              # Main dashboard application
├── dashboard_config.json     # Configuration file
├── .dashboard_cache/         # Cache directory (auto-created)
├── Weather-Dashboard/
│   └── weather.py
├── News-Aggregator/
│   ├── news.py
│   └── articles.json
└── price-tracker/
    ├── tracker.py
    └── tracked_products.json
```

## Usage

### Quick Start

**Morning Briefing:**
```bash
python dashboard.py morning
```

**Work Mode:**
```bash
python dashboard.py work
```

**Evening Summary:**
```bash
python dashboard.py evening
```

**Refresh All Caches:**
```bash
python dashboard.py refresh
```

**View Configuration:**
```bash
python dashboard.py config
```

### Force Refresh (Ignore Cache)
```bash
python dashboard.py morning --force
python dashboard.py work --force
```

## Configuration

Edit `dashboard_config.json` to customize your dashboard:

```json
{
  "location": {
    "city": "New York",
    "save_preference": true
  },
  "news": {
    "sources": ["hacker_news"],
    "keywords": ["python", "AI", "machine learning", "web development"],
    "min_score": 50,
    "max_articles": 10
  },
  "price_tracker": {
    "alert_threshold": 10
  },
  "github": {
    "username": "your-username",
    "token": "optional-github-token"
  },
  "cache": {
    "weather_ttl": 1800,
    "news_ttl": 3600,
    "github_ttl": 1800,
    "prices_ttl": 3600
  },
  "display": {
    "use_colors": true,
    "use_emojis": true,
    "compact_mode": false
  }
}
```

### Configuration Options

#### Location
- `city`: Default city for weather
- `save_preference`: Remember location choice

#### News
- `keywords`: Filter news by keywords (empty array = show all)
- `min_score`: Minimum Hacker News score to display
- `max_articles`: Maximum number of articles to show

#### Price Tracker
- `alert_threshold`: Show alerts for price drops over this percentage

#### GitHub
- `username`: Your GitHub username
- `token`: Optional personal access token (for higher rate limits)

#### Cache TTL (Time To Live, in seconds)
- `weather_ttl`: 1800 (30 minutes)
- `news_ttl`: 3600 (1 hour)
- `github_ttl`: 1800 (30 minutes)
- `prices_ttl`: 3600 (1 hour)

## Modes Explained

### Morning Mode (`python dashboard.py morning`)
Perfect for starting your day:
- Current weather conditions
- Top news articles matching your interests
- Price drop alerts on tracked products
- GitHub activity summary

### Work Mode (`python dashboard.py work`)
Focus on productivity:
- Detailed GitHub statistics and recent repos
- Tech news filtered by your keywords
- Weather summary

### Evening Mode (`python dashboard.py evening`)
Prepare for tomorrow:
- Tomorrow's weather forecast
- Price drop alerts (good time to shop!)
- News summary of the day's top stories

## Caching System

The dashboard uses intelligent caching to:
- Reduce API calls and avoid rate limits
- Speed up repeated queries
- Work offline with recent data

**Cache locations:**
```
.dashboard_cache/
├── weather_new_york.cache
├── news_hn.cache
└── github_username.cache
```

**Clear cache:**
```bash
python dashboard.py refresh
```

## Integration with Existing Tools

The dashboard integrates your existing tools:

### Weather Module
Reuses `Weather-Dashboard/weather.py` geocoding and API logic

### News Module
Integrates with `News-Aggregator/news.py` Hacker News fetching

### Price Tracker
Reads from `price-tracker/tracked_products.json`

**To track products:**
```bash
cd price-tracker
python tracker.py add "https://example.com/product" "Product Name"
python tracker.py check  # Update prices
```

### GitHub Stats
Fetches repository and user statistics via GitHub API

## Error Handling

The dashboard gracefully handles failures:
- If weather API fails, other sections still display
- If GitHub token is invalid, section shows "unavailable"
- If price tracker has no data, shows friendly message
- Network errors don't crash the entire dashboard

## Tips & Tricks

### Daily Automation
**Windows (Task Scheduler):**
1. Create batch file `morning_briefing.bat`:
   ```batch
   @echo off
   cd "D:\UxV\Claude AI\Code Base"
   python dashboard.py morning
   pause
   ```

**Linux/Mac (cron):**
```bash
# Run morning briefing at 7 AM every day
0 7 * * * cd /path/to/dashboard && python dashboard.py morning
```

### Customization Ideas

**Create custom modes:**
Modify `dashboard.py` to add new modes like:
- `quick`: Just weather and price alerts
- `tech`: GitHub + news only
- `travel`: Extended weather forecast

**Add more news sources:**
Extend `NewsModule` to fetch from:
- Reddit
- Dev.to
- Product Hunt

**Add more integrations:**
- Cryptocurrency prices
- Stock market data
- Calendar events
- Email notifications

### GitHub Token Setup

For higher GitHub API rate limits:

1. Go to https://github.com/settings/tokens
2. Generate new token (classic)
3. Select scopes: `public_repo`, `read:user`
4. Copy token to `dashboard_config.json`

**Rate limits:**
- Without token: 60 requests/hour
- With token: 5,000 requests/hour

## Troubleshooting

### Weather not loading
```bash
# Test the weather module directly
cd Weather-Dashboard
python weather.py "New York"
```

### News not appearing
- Check `news.keywords` in config (empty array shows all)
- Lower `news.min_score` if filtering too aggressively
- Test: `cd News-Aggregator && python news.py fetch`

### Price alerts not showing
```bash
# Verify tracked products exist
cd price-tracker
python tracker.py list
```

### GitHub stats unavailable
- Set `github.username` in config
- Optionally add `github.token` for higher limits

### Colors not displaying (Windows)
Windows 10+ supports ANSI colors by default. If colors don't work:
```json
{
  "display": {
    "use_colors": false
  }
}
```

## Architecture

### Component Diagram
```
dashboard.py
├── ConfigManager (JSON config)
├── CacheManager (Smart caching)
├── WeatherModule (Open-Meteo API)
├── NewsModule (Hacker News API)
├── PriceTrackerModule (Reads tracker data)
└── GitHubModule (GitHub API)
```

### Data Flow
1. User runs mode command
2. Dashboard checks cache for each module
3. If cache expired, fetch fresh data from APIs
4. Cache the new data
5. Display formatted output
6. Gracefully handle any errors

## Contributing

Want to extend the dashboard? Here's how:

### Adding a New Module

1. Create module class:
```python
class CustomModule:
    def __init__(self, cache: CacheManager, config: ConfigManager):
        self.cache = cache
        self.config = config

    def get_data(self, force_refresh: bool = False):
        # Implementation
        pass
```

2. Initialize in Dashboard:
```python
self.custom = CustomModule(self.cache, self.config)
```

3. Add display method:
```python
def _display_custom(self, force_refresh: bool):
    data = self.custom.get_data(force_refresh)
    # Format and print
```

4. Use in modes:
```python
def _morning_mode(self, force_refresh: bool):
    self._display_custom(force_refresh)
```

### Adding a New Mode

```python
elif mode == 'custom':
    self._custom_mode(force_refresh)

def _custom_mode(self, force_refresh: bool):
    print(f"{Colors.BOLD}{Colors.BLUE}🎨 CUSTOM MODE{Colors.END}\n")
    # Add your displays here
```

## License

This dashboard integrates multiple tools. Refer to individual module licenses:
- Weather: Open-Meteo API (CC BY 4.0)
- News: Hacker News API (free to use)
- GitHub: GitHub REST API

## Credits

Built by combining:
- Weather Dashboard (Open-Meteo API)
- News Aggregator (Hacker News)
- Price Tracker (web scraping)
- GitHub Stats (GitHub API)

## Support

For issues or feature requests:
1. Check configuration in `dashboard_config.json`
2. Test individual modules (weather.py, news.py, tracker.py)
3. Clear cache: `python dashboard.py refresh`
4. Check network connectivity

---

**Enjoy your unified command center!** 🎯
