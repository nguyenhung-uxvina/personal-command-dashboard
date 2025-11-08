# Personal Command Center 🎯

A unified command-line dashboard that integrates weather, news, price tracking, and GitHub stats with smart caching and context-aware display modes.

## Features

### 🎨 Context-Aware Modes
- **Morning** - Complete briefing: Weather + Top 3 news + Price alerts + GitHub
- **Work** - Productivity focus: GitHub stats + Tech news + Quick weather
- **Evening** - Tomorrow prep: Weather forecast + Price updates + News summary
- **Full** - Everything detailed: Complete data from all sources
- **Refresh** - Force refresh all caches
- **Config** - View current configuration

### 💡 Smart Features
- **Intelligent Caching**: Stores API responses with timestamps in `cache.json`
- **Configurable TTL**: Different cache durations for each data source
- **Graceful Degradation**: If one source fails, others continue working
- **YAML Configuration**: Easy-to-edit `config.yaml` file
- **Beautiful Output**: Color-coded sections with emojis
- **Multiple Integrations**: Weather, News, Prices, GitHub

## Installation

### Prerequisites
```bash
pip install pyyaml requests beautifulsoup4
```

### Quick Start

1. **Clone/download the files**
2. **Configure** `config.yaml` with your preferences
3. **Run your first mode:**
   ```bash
   python dashboard.py morning
   ```

That's it! The dashboard will automatically fetch and cache data.

## Usage

### Commands

```bash
# Morning briefing (weather + news + prices + GitHub)
python dashboard.py morning

# Work mode (GitHub stats + tech news + weather)
python dashboard.py work

# Evening summary (tomorrow's weather + prices + news)
python dashboard.py evening

# Full dashboard (everything, detailed)
python dashboard.py full

# Force refresh all caches (ignore TTL)
python dashboard.py morning --force

# Clear all caches
python dashboard.py refresh

# View configuration
python dashboard.py config
```

## Configuration

Edit `config.yaml` to customize your dashboard:

```yaml
# Location for weather
location: "Haiphong, Vietnam"

# News filtering
news_keywords:
  - "AI"
  - "python"
  - "tech"

news_min_score: 50          # Minimum Hacker News score
news_max_articles: 10       # Max articles to display

# Price alerts
price_alert_threshold: 10   # Alert if price drops > 10%

# GitHub settings
github:
  username: ""              # Your GitHub username
  token: ""                 # Optional: Personal access token

# Cache durations (in seconds)
cache_duration:
  weather: 3600             # 1 hour
  news: 1800                # 30 minutes
  prices: 7200              # 2 hours
  github: 3600              # 1 hour

# Display preferences
display:
  use_colors: true
  use_emojis: true
  compact_mode: false
```

### Configuration Options Explained

#### Location
- Any city name recognized by Open-Meteo
- Can include country: `"New York, USA"`

#### News Keywords
- **Empty list `[]`**: Show all news
- **With keywords**: Only show articles matching these terms
- Keywords are case-insensitive

#### Cache Duration
- **Shorter TTL**: More API calls, fresher data
- **Longer TTL**: Fewer API calls, faster response
- Recommended:
  - Fast-changing data (news): 30-60 min
  - Slow-changing data (prices): 2-4 hours

#### GitHub Token
- **Without token**: 60 requests/hour
- **With token**: 5,000 requests/hour
- Generate at: https://github.com/settings/tokens

## Architecture

### File Structure
```
Code Base/
├── dashboard.py          # Main application (800+ lines)
├── config.yaml           # User configuration
├── cache.json            # Cached data (auto-created)
│
├── Weather-Dashboard/
│   └── weather.py        # Weather module
│
├── News-Aggregator/
│   ├── news.py           # News module
│   └── articles.json     # Stored articles
│
└── price-tracker/
    ├── tracker.py        # Price tracking
    └── tracked_products.json  # Tracked products
```

### How It Works

1. **Configuration Loading** (`config.yaml`)
   - Loads user preferences
   - Sets cache TTL values
   - Configures display options

2. **Cache Check** (`cache.json`)
   - Checks if cached data exists
   - Validates timestamp against TTL
   - Returns cached data if valid

3. **Data Fetching** (if cache miss/expired)
   - Fetches from APIs
   - Stores in cache with timestamp
   - Returns fresh data

4. **Display** (mode-specific)
   - Formats data based on selected mode
   - Color-codes information
   - Handles errors gracefully

### Cache System

The `cache.json` file stores data like this:

```json
{
  "weather_haiphong_vietnam": {
    "data": { ... },
    "timestamp": "2025-11-08T15:56:32"
  },
  "news_hn": {
    "data": [ ... ],
    "timestamp": "2025-11-08T15:57:04"
  },
  "prices": {
    "data": { ... },
    "timestamp": "2025-11-08T15:57:04"
  }
}
```

**Cache Logic:**
- Check age: `current_time - timestamp`
- If `age < TTL`: Use cached data
- If `age >= TTL`: Fetch fresh data
- Auto-cleanup: Expired entries removed on next access

## Data Sources

### 1. Weather (Open-Meteo API)
- **Source**: Free weather API, no key required
- **Data**: Current conditions, 3-day forecast
- **Update**: Hourly recommended
- **Displays**:
  - Current temperature & feels-like
  - Humidity, wind speed
  - Tomorrow's high/low
  - Weather emoji indicators

### 2. News (Hacker News)
- **Source**: Hacker News API
- **Data**: Top stories with scores
- **Filtering**: By keywords and minimum score
- **Displays**:
  - Article title (truncated)
  - Score (color-coded)
  - Author and time

### 3. Price Tracker
- **Source**: Your `tracked_products.json`
- **Data**: Price history, trends
- **Alerts**: Price drops > threshold
- **Displays**:
  - Current price
  - Trend (rising/falling/stable)
  - Price drop alerts

### 4. GitHub Stats
- **Source**: GitHub REST API
- **Data**: User profile, repositories
- **Displays**:
  - Repo count, followers
  - Recent repository activity
  - Star counts

## Mode Comparison

| Mode     | Weather | News  | Prices | GitHub |
|----------|---------|-------|--------|--------|
| morning  | Current | Top 3 | Alerts | Summary|
| work     | Quick   | Top 5 | -      | Detailed|
| evening  | Tomorrow| Summary| All   | -      |
| full     | Detailed| Top 10| All    | Detailed|

## Adding Tracked Products

To track product prices:

```bash
cd price-tracker
python tracker.py add "https://example.com/product" "Product Name"
python tracker.py check  # Update prices
```

Then price alerts will appear in your dashboard!

## Customization

### Change Location
Edit `config.yaml`:
```yaml
location: "Your City, Country"
```

### Adjust News Filters
```yaml
news_keywords:
  - "your"
  - "interests"

news_min_score: 100  # Only highly-voted posts
```

### Modify Cache Duration
```yaml
cache_duration:
  weather: 900    # 15 minutes (more frequent)
  news: 7200      # 2 hours (less frequent)
```

### Add GitHub Integration
```yaml
github:
  username: "your-username"
  token: "ghp_your_token_here"  # Optional but recommended
```

## Troubleshooting

### Weather not loading
- Check internet connection
- Verify location name in config
- Try more specific location: "City, Country"

### News not showing
- **Empty keywords**: Will show all news matching min_score
- **Too strict filters**: Lower `news_min_score` or remove keywords
- **API issue**: Wait a few minutes and retry

### Price tracker empty
- Add products: `cd price-tracker && python tracker.py add`
- Check `tracked_products.json` exists
- Run `python tracker.py list` to verify

### GitHub stats unavailable
- Set `github.username` in config.yaml
- Verify username is correct
- Add token if hitting rate limits

### Cache not working
- Check `cache.json` was created
- Run `python dashboard.py refresh` to clear
- Verify file permissions

### Colors not showing (Windows)
- Requires Windows 10+
- Set `use_colors: false` in config if issues persist

## Examples

### Daily Routine

**Morning (7 AM)**
```bash
python dashboard.py morning
```
Output:
- Today's weather
- Top 3 tech news
- Any price drops overnight
- GitHub activity summary

**Work Time (9 AM)**
```bash
python dashboard.py work
```
Output:
- GitHub stats for standup
- Latest tech news
- Quick weather check

**Evening (6 PM)**
```bash
python dashboard.py evening
```
Output:
- Tomorrow's weather (plan outfit!)
- Product price updates
- Day's news summary

### Weekend Check

```bash
python dashboard.py full
```
Complete overview of everything!

## Advanced Usage

### Automation (Windows Task Scheduler)

1. Create `morning.bat`:
```batch
@echo off
cd "D:\UxV\Claude AI\Code Base"
python dashboard.py morning
pause
```

2. Schedule in Task Scheduler:
   - Trigger: Daily at 7:00 AM
   - Action: Run `morning.bat`

### Automation (Linux/Mac cron)

```bash
# Edit crontab
crontab -e

# Add line:
0 7 * * * cd /path/to/dashboard && python dashboard.py morning
```

### Custom Modes

Edit `dashboard.py` to add your own mode:

```python
elif mode == 'quick':
    self._quick_mode(force)

def _quick_mode(self, force: bool):
    """Quick check: Weather + Price alerts only"""
    print(f"{C.BOLD}{C.CYAN}⚡ QUICK CHECK{C.END}\n")
    self._show_weather_summary(force)
    self._show_price_alerts(force)
```

## Performance

### Speed Benchmarks
- **Cold start** (no cache): 2-4 seconds
- **Warm start** (cached): <0.5 seconds
- **Force refresh**: 3-5 seconds

### API Calls (without cache)
- Morning mode: ~5 calls
- Work mode: ~4 calls
- Evening mode: ~3 calls
- Full mode: ~6 calls

### With Cache (30-60 min TTL)
- All modes: **0 API calls** until cache expires
- Instant response!
- Bandwidth saved

## Error Handling

The dashboard handles errors gracefully:

- **Network errors**: Shows "unavailable" message, other sources continue
- **API failures**: Cached data used if available
- **Missing config**: Uses sensible defaults
- **Invalid cache**: Auto-rebuilds on next fetch
- **Missing products**: Shows friendly "no products" message

## FAQ

**Q: Do I need API keys?**
A: No! Weather (Open-Meteo) and News (Hacker News) are free. GitHub is optional.

**Q: How often does cache update?**
A: Based on your `cache_duration` settings. Default: 30-60 minutes.

**Q: Can I use this offline?**
A: Yes, if cache is populated. Data will be outdated but accessible.

**Q: How do I force fresh data?**
A: Use `--force` flag: `python dashboard.py morning --force`

**Q: Can I track prices from any website?**
A: Yes, but accuracy depends on website structure. Amazon works best.

**Q: What if I don't have any tracked products?**
A: Price section will show "No tracked products" - still works fine!

**Q: Can I customize colors?**
A: Edit the `C` class in dashboard.py to change color codes.

**Q: How do I add more news sources?**
A: Extend the `NewsSource` class to fetch from additional APIs.

## Tips & Tricks

1. **Schedule daily runs** for automatic briefings
2. **Lower `news_min_score`** to see more articles
3. **Use `--force`** before important meetings for fresh data
4. **Track frequently-bought items** for price alerts
5. **Add GitHub token** to avoid rate limits
6. **Longer cache TTL** for slower internet connections

## Contributing Ideas

Want to extend the dashboard? Ideas:

- Add more news sources (Reddit, Dev.to)
- Cryptocurrency prices
- Stock market data
- Calendar integration
- Email notifications for alerts
- Export to PDF/HTML
- Web dashboard version

## License

This dashboard integrates multiple tools:
- Weather: Open-Meteo API (CC BY 4.0)
- News: Hacker News API (free to use)
- GitHub: GitHub REST API

## Support

Having issues?

1. Check `config.yaml` syntax
2. Run `python dashboard.py config` to verify settings
3. Try `python dashboard.py refresh` to clear cache
4. Test individual modules (weather.py, news.py, tracker.py)
5. Check network connectivity

---

**Built with ❤️ - Enjoy your Personal Command Center!** 🎯

Quick Commands Reminder:
```bash
python dashboard.py morning   # Start your day!
python dashboard.py work      # Before meetings
python dashboard.py evening   # Plan tomorrow
python dashboard.py full      # Complete overview
python dashboard.py refresh   # Clear caches
```
