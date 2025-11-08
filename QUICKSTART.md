# Quick Start Guide - Personal Command Center

## Installation (One-Time Setup)

```bash
# Install required packages
pip install requests beautifulsoup4

# You're ready to go!
```

## Daily Usage

### Option 1: Command Line

```bash
# Morning briefing
python dashboard.py morning

# Work mode
python dashboard.py work

# Evening summary
python dashboard.py evening
```

### Option 2: Double-Click (Windows)

Just double-click:
- `morning.bat` - Morning briefing
- `work.bat` - Work mode
- `evening.bat` - Evening summary

## First-Time Configuration

1. Open `dashboard_config.json`
2. Change these settings:

```json
{
  "location": {
    "city": "Your City"  👈 Change this
  },
  "news": {
    "keywords": ["your", "interests"]  👈 Add your topics
  },
  "github": {
    "username": "your-username"  👈 Optional: Add your GitHub
  }
}
```

3. Save and run again!

## What Each Mode Shows

### Morning Mode
- ☀️ Current weather
- 📰 Top news articles
- 💰 Price drop alerts
- 👤 GitHub activity

### Work Mode
- 💼 Detailed GitHub stats
- 📰 Tech news
- 🌤️ Weather summary

### Evening Mode
- 🌙 Tomorrow's weather
- 💰 Price drops (shopping time!)
- 📰 News summary

## Adding Price Tracking

```bash
cd price-tracker
python tracker.py add "https://amazon.com/product" "Product Name"
python tracker.py check
```

Now price drops will show in your dashboard!

## Troubleshooting

**No news showing?**
- Remove keywords from config to see all news
- Lower `min_score` in config

**GitHub not working?**
- Add your username to config
- GitHub stats are optional

**Want fresh data?**
```bash
python dashboard.py morning --force
```

## Pro Tips

### Schedule Morning Briefing

**Windows Task Scheduler:**
1. Open Task Scheduler
2. Create Task
3. Trigger: Daily at 7:00 AM
4. Action: Run `morning.bat`

**Result:** Automatic morning briefing! ☕

### Customize News

Edit `dashboard_config.json`:

```json
"news": {
  "keywords": ["AI", "Python", "JavaScript"],
  "min_score": 100,  // Only highly-voted posts
  "max_articles": 5  // Show fewer articles
}
```

### Change Cache Duration

Make data refresh more/less often:

```json
"cache": {
  "weather_ttl": 900,   // 15 min (was 30 min)
  "news_ttl": 7200      // 2 hours (was 1 hour)
}
```

## Commands Cheat Sheet

```bash
python dashboard.py morning         # Morning briefing
python dashboard.py work           # Work mode
python dashboard.py evening        # Evening summary
python dashboard.py refresh        # Clear all caches
python dashboard.py config         # View settings
python dashboard.py morning --force # Force fresh data
```

That's it! Enjoy your command center! 🎯

---

**Full documentation:** See `DASHBOARD_README.md`
