# Personal Command Center - Quick Reference

## Commands Cheat Sheet

```bash
# MODES
python dashboard.py morning     # ☀️  Weather + Top 3 news + Alerts + GitHub
python dashboard.py work        # 💼 GitHub + Tech news + Weather
python dashboard.py evening     # 🌙 Tomorrow + Prices + News summary
python dashboard.py full        # 📊 Everything detailed

# UTILITIES
python dashboard.py refresh     # ♻️  Clear all caches
python dashboard.py config      # ⚙️  View configuration
python dashboard.py <mode> --force  # Force fresh data (ignore cache)
```

## Windows Quick Launch

Double-click batch files:
- `morning.bat` - Morning briefing
- `work.bat` - Work mode
- `evening.bat` - Evening summary
- `full.bat` - Full dashboard

## Configuration Quick Edits

Edit `config.yaml`:

```yaml
# Change location
location: "Your City"

# Filter news
news_keywords: ["AI", "python"]  # or [] for all
news_min_score: 50               # minimum score

# Price alerts
price_alert_threshold: 10        # % drop to alert

# GitHub (optional)
github:
  username: "your-username"
  token: ""  # optional

# Cache times (seconds)
cache_duration:
  weather: 3600   # 1 hour
  news: 1800      # 30 min
  prices: 7200    # 2 hours
  github: 3600    # 1 hour
```

## File Locations

- **Config**: `config.yaml` - Edit your preferences
- **Cache**: `cache.json` - Auto-managed, don't edit
- **Data**: `price-tracker/tracked_products.json` - Your tracked products

## Mode Comparison

| Mode    | Best For                  | Shows                          |
|---------|---------------------------|--------------------------------|
| morning | Start of day              | Everything except details      |
| work    | Before meetings           | GitHub + News (5) + Weather    |
| evening | End of day                | Tomorrow + Prices + Summary    |
| full    | Weekend/detailed review   | All data, detailed             |

## Cache Behavior

**First run**: Fetches fresh data, stores in cache
**Subsequent runs**: Uses cache if not expired
**Expired cache**: Auto-refreshes and updates cache
**Force refresh**: `--force` flag ignores cache

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| No weather | Check `location` in config.yaml |
| No news | Remove `news_keywords` or lower `news_min_score` |
| No prices | Add products: `cd price-tracker && python tracker.py add` |
| No GitHub | Set `github.username` in config.yaml |
| Stale data | Run `python dashboard.py refresh` |
| Want fresh data | Use `--force` flag |

## Adding Tracked Products

```bash
cd price-tracker
python tracker.py add "URL" "Product Name"
python tracker.py check
python tracker.py list
```

## Daily Workflow Examples

### Developer Routine
```bash
# Morning coffee ☕
python dashboard.py morning

# Before standup 💼
python dashboard.py work

# End of day 🌙
python dashboard.py evening
```

### Weekly Review
```bash
# Saturday morning
python dashboard.py full --force
```

## Cache Duration Recommendations

**Fast internet / Want fresh data:**
```yaml
weather: 900    # 15 min
news: 1800      # 30 min
```

**Slow internet / Prefer speed:**
```yaml
weather: 7200   # 2 hours
news: 10800     # 3 hours
```

**Balanced (default):**
```yaml
weather: 3600   # 1 hour
news: 1800      # 30 min
prices: 7200    # 2 hours
github: 3600    # 1 hour
```

## Color Coding

- **🟢 Green** - Good news (price drops, falling trends)
- **🟡 Yellow** - Normal info, moderate values
- **🔴 Red** - Alerts, rising prices
- **🔵 Cyan** - Section headers, neutral info

## Data Sources

- **Weather**: Open-Meteo (free, no key)
- **News**: Hacker News (free)
- **Prices**: Your tracked_products.json
- **GitHub**: GitHub API (optional token)

## Performance Tips

1. **Longer cache = faster response**
2. **Use `--force` sparingly** (causes API calls)
3. **GitHub token** avoids rate limits (60 → 5000/hour)
4. **Remove keywords** to see more news
5. **Schedule runs** for automatic updates

## Keyboard Shortcuts (Windows)

Create shortcuts to batch files on desktop:
- Right-click batch file → Send to → Desktop (create shortcut)
- Right-click shortcut → Properties → Change icon
- Assign shortcut key (e.g., Ctrl+Alt+M for morning)

## Integration with Other Tools

### Price Tracker
```bash
python tracker.py add "URL" "Name"  # Add product
python tracker.py check             # Update prices
python tracker.py list              # View all
```

### Weather (standalone)
```bash
cd Weather-Dashboard
python weather.py "City Name"
```

### News (standalone)
```bash
cd News-Aggregator
python news.py fetch                # Get new articles
python news.py list                 # View all
python news.py search "keyword"     # Search
```

## API Rate Limits

| Source | Without Token | With Token |
|--------|---------------|------------|
| Weather | Unlimited | Unlimited |
| News | Unlimited | Unlimited |
| GitHub | 60/hour | 5000/hour |

## File Sizes

- `config.yaml`: < 1 KB
- `cache.json`: 20-50 KB (typical)
- `dashboard.py`: ~25 KB

## Environment

- **Python**: 3.7+
- **Dependencies**: pyyaml, requests, beautifulsoup4
- **Platform**: Windows, Linux, Mac
- **Internet**: Required for fresh data, optional if cached

---

**Quick start**: `python dashboard.py morning`

**Full docs**: See `README.md`

**Issues?**: Run `python dashboard.py refresh` then try again
