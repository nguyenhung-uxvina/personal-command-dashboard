#!/usr/bin/env python3
"""
Personal Command Center Dashboard
Integrates: Weather, News, Price Tracker, and GitHub Stats
"""

import sys
import os
import json
import yaml
import argparse
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any

# Fix encoding for Windows
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'ignore')
    os.system('')  # Enable ANSI colors

# Paths
BASE_DIR = Path(__file__).parent
CONFIG_FILE = BASE_DIR / "config.yaml"
CACHE_FILE = BASE_DIR / "cache.json"

# Add module paths
sys.path.insert(0, str(BASE_DIR / "Weather-Dashboard"))
sys.path.insert(0, str(BASE_DIR / "News-Aggregator"))
sys.path.insert(0, str(BASE_DIR / "price-tracker"))

# Colors
class C:
    """Color codes for terminal output"""
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    MAGENTA = '\033[95m'
    BOLD = '\033[1m'
    GRAY = '\033[90m'
    END = '\033[0m'

    @staticmethod
    def disable():
        """Disable all colors"""
        for attr in dir(C):
            if not attr.startswith('_') and attr != 'disable':
                setattr(C, attr, '')


class Cache:
    """Smart caching system with JSON storage"""

    def __init__(self, cache_file: Path):
        self.cache_file = cache_file
        self.cache = self._load()

    def _load(self) -> Dict:
        """Load cache from JSON file"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save(self):
        """Save cache to JSON file"""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            print(f"{C.YELLOW}Warning: Could not save cache: {e}{C.END}")

    def get(self, key: str, ttl: int) -> Optional[Any]:
        """Get cached data if not expired"""
        if key not in self.cache:
            return None

        entry = self.cache[key]
        timestamp = datetime.fromisoformat(entry['timestamp'])

        if datetime.now() - timestamp < timedelta(seconds=ttl):
            return entry['data']

        # Expired - remove it
        del self.cache[key]
        self._save()
        return None

    def set(self, key: str, data: Any):
        """Set cached data with current timestamp"""
        self.cache[key] = {
            'data': data,
            'timestamp': datetime.now().isoformat()
        }
        self._save()

    def clear(self):
        """Clear all cached data"""
        self.cache = {}
        self._save()

    def info(self) -> Dict:
        """Get cache information"""
        info = {}
        for key, entry in self.cache.items():
            timestamp = datetime.fromisoformat(entry['timestamp'])
            age = (datetime.now() - timestamp).total_seconds()
            info[key] = {
                'age_seconds': int(age),
                'cached_at': timestamp.strftime('%Y-%m-%d %H:%M:%S')
            }
        return info


class Config:
    """Configuration manager using YAML"""

    def __init__(self, config_file: Path):
        self.config_file = config_file
        self.config = self._load()

    def _load(self) -> Dict:
        """Load configuration from YAML file"""
        if not self.config_file.exists():
            return self._default_config()

        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or self._default_config()
        except Exception as e:
            print(f"{C.YELLOW}Warning: Could not load config: {e}{C.END}")
            return self._default_config()

    def _default_config(self) -> Dict:
        """Get default configuration"""
        return {
            'location': 'Haiphong, Vietnam',
            'news_keywords': ['AI', 'python', 'tech'],
            'news_min_score': 50,
            'news_max_articles': 10,
            'price_alert_threshold': 10,
            'github': {'username': '', 'token': ''},
            'cache_duration': {
                'weather': 3600,
                'news': 1800,
                'prices': 7200,
                'github': 3600
            },
            'display': {
                'use_colors': True,
                'use_emojis': True,
                'compact_mode': False
            }
        }

    def get(self, key: str, default=None):
        """Get configuration value using dot notation"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def show(self):
        """Display current configuration"""
        print(f"\n{C.BOLD}{C.CYAN}━━━ CONFIGURATION ━━━{C.END}\n")
        print(f"Config file: {C.YELLOW}{self.config_file}{C.END}\n")
        print(yaml.dump(self.config, default_flow_style=False, allow_unicode=True))


class WeatherSource:
    """Weather data integration"""

    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, cache: Cache, config: Config):
        self.cache = cache
        self.config = config

    def fetch(self, force: bool = False) -> Optional[Dict]:
        """Fetch weather data (cached or fresh)"""
        location = self.config.get('location', 'Haiphong, Vietnam')
        cache_key = f"weather_{location.lower().replace(' ', '_').replace(',', '')}"
        ttl = self.config.get('cache_duration.weather', 3600)

        # Try cache first
        if not force:
            cached = self.cache.get(cache_key, ttl)
            if cached:
                return cached

        # Fetch fresh data
        try:
            # Geocode
            geo = self._geocode(location)
            if not geo:
                return None

            # Get weather
            params = {
                'latitude': geo['latitude'],
                'longitude': geo['longitude'],
                'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m',
                'daily': 'weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum',
                'timezone': geo.get('timezone', 'UTC'),
                'forecast_days': 3
            }

            response = requests.get(self.WEATHER_URL, params=params, timeout=10)
            response.raise_for_status()
            weather = response.json()

            result = {
                'location': geo,
                'current': weather['current'],
                'daily': weather['daily']
            }

            # Cache it
            self.cache.set(cache_key, result)
            return result

        except Exception as e:
            print(f"{C.RED}✗ Weather error: {e}{C.END}")
            return None

    def _geocode(self, city: str) -> Optional[Dict]:
        """Geocode city name"""
        try:
            params = {'name': city, 'count': 1, 'language': 'en', 'format': 'json'}
            response = requests.get(self.GEOCODING_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if 'results' not in data or len(data['results']) == 0:
                return None

            result = data['results'][0]
            return {
                'name': result['name'],
                'country': result.get('country', ''),
                'latitude': result['latitude'],
                'longitude': result['longitude'],
                'timezone': result.get('timezone', 'UTC')
            }
        except Exception:
            return None

    @staticmethod
    def weather_emoji(code: int) -> str:
        """Get emoji for weather code"""
        emojis = {
            0: '☀️', 1: '🌤️', 2: '⛅', 3: '☁️', 45: '🌫️', 48: '🌫️',
            51: '🌦️', 53: '🌦️', 55: '🌧️', 61: '🌧️', 63: '🌧️', 65: '🌧️',
            71: '❄️', 73: '❄️', 75: '❄️', 80: '🌦️', 81: '🌧️', 82: '🌧️',
            95: '⛈️', 96: '⛈️', 99: '⛈️'
        }
        return emojis.get(code, '🌡️')


class NewsSource:
    """News aggregation from Hacker News"""

    HN_TOP_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
    HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"

    def __init__(self, cache: Cache, config: Config):
        self.cache = cache
        self.config = config

    def fetch(self, force: bool = False) -> List[Dict]:
        """Fetch news articles (cached or fresh)"""
        cache_key = "news_hn"
        ttl = self.config.get('cache_duration.news', 1800)

        # Try cache first
        if not force:
            cached = self.cache.get(cache_key, ttl)
            if cached:
                return cached

        # Fetch fresh data
        try:
            response = requests.get(self.HN_TOP_URL, timeout=10)
            response.raise_for_status()
            story_ids = response.json()[:30]

            articles = []
            max_articles = self.config.get('news_max_articles', 10)
            min_score = self.config.get('news_min_score', 50)
            keywords = self.config.get('news_keywords', [])

            for item_id in story_ids:
                if len(articles) >= max_articles:
                    break

                article = self._fetch_article(item_id)
                if not article:
                    continue

                # Filter by score
                if article['score'] < min_score:
                    continue

                # Filter by keywords
                if keywords:
                    title_lower = article['title'].lower()
                    if not any(kw.lower() in title_lower for kw in keywords):
                        continue

                articles.append(article)

            # Cache it
            self.cache.set(cache_key, articles)
            return articles

        except Exception as e:
            print(f"{C.RED}✗ News error: {e}{C.END}")
            return []

    def _fetch_article(self, item_id: int) -> Optional[Dict]:
        """Fetch single article"""
        try:
            response = requests.get(self.HN_ITEM_URL.format(item_id), timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get('type') != 'story':
                return None

            return {
                'title': data.get('title', 'No title'),
                'url': data.get('url', f"https://news.ycombinator.com/item?id={item_id}"),
                'score': data.get('score', 0),
                'author': data.get('by', 'unknown'),
                'time': datetime.fromtimestamp(data.get('time', 0))
            }
        except Exception:
            return None


class PriceSource:
    """Price tracking integration"""

    def __init__(self, cache: Cache, config: Config):
        self.cache = cache
        self.config = config
        self.data_file = BASE_DIR / "price-tracker" / "tracked_products.json"

    def fetch(self, force: bool = False) -> Dict:
        """Fetch price data"""
        cache_key = "prices"
        ttl = self.config.get('cache_duration.prices', 7200)

        # Try cache first
        if not force:
            cached = self.cache.get(cache_key, ttl)
            if cached:
                return cached

        # Load from file
        try:
            if not self.data_file.exists():
                return {'products': [], 'alerts': []}

            with open(self.data_file, 'r', encoding='utf-8') as f:
                products = json.load(f)

            threshold = self.config.get('price_alert_threshold', 10)
            alerts = []
            all_products = []

            for name, product in products.items():
                if not product.get('prices'):
                    continue

                prices = product['prices']
                latest = prices[-1]['price']

                # Calculate trend
                trend = self._calculate_trend(prices)

                all_products.append({
                    'name': name,
                    'price': latest,
                    'trend': trend
                })

                # Check for price drops
                if len(prices) >= 2:
                    previous = prices[-2]['price']
                    drop_pct = ((previous - latest) / previous) * 100

                    if drop_pct >= threshold:
                        alerts.append({
                            'name': name,
                            'previous': previous,
                            'current': latest,
                            'drop': drop_pct
                        })

            result = {
                'products': all_products,
                'alerts': alerts
            }

            # Cache it
            self.cache.set(cache_key, result)
            return result

        except Exception as e:
            print(f"{C.RED}✗ Price tracker error: {e}{C.END}")
            return {'products': [], 'alerts': []}

    def _calculate_trend(self, prices: List[Dict]) -> str:
        """Calculate price trend"""
        if len(prices) < 2:
            return "stable"

        recent = [p['price'] for p in prices[-3:]]
        increases = sum(1 for i in range(1, len(recent)) if recent[i] > recent[i-1])
        decreases = sum(1 for i in range(1, len(recent)) if recent[i] < recent[i-1])

        if increases > decreases:
            return "rising"
        elif decreases > increases:
            return "falling"
        return "stable"


class GitHubSource:
    """GitHub statistics integration"""

    GITHUB_API = "https://api.github.com"

    def __init__(self, cache: Cache, config: Config):
        self.cache = cache
        self.config = config

    def fetch(self, force: bool = False) -> Optional[Dict]:
        """Fetch GitHub stats (cached or fresh)"""
        username = self.config.get('github.username')
        if not username:
            return None

        cache_key = f"github_{username}"
        ttl = self.config.get('cache_duration.github', 3600)

        # Try cache first
        if not force:
            cached = self.cache.get(cache_key, ttl)
            if cached:
                return cached

        # Fetch fresh data
        try:
            headers = {}
            token = self.config.get('github.token')
            if token:
                headers['Authorization'] = f'token {token}'

            # User info
            user_url = f"{self.GITHUB_API}/users/{username}"
            response = requests.get(user_url, headers=headers, timeout=10)
            response.raise_for_status()
            user_data = response.json()

            # Recent repos
            repos_url = f"{self.GITHUB_API}/users/{username}/repos?sort=updated&per_page=5"
            response = requests.get(repos_url, headers=headers, timeout=10)
            response.raise_for_status()
            repos_data = response.json()

            result = {
                'username': username,
                'name': user_data.get('name', username),
                'public_repos': user_data.get('public_repos', 0),
                'followers': user_data.get('followers', 0),
                'recent_repos': [
                    {
                        'name': repo['name'],
                        'stars': repo['stargazers_count'],
                        'updated': datetime.strptime(repo['updated_at'], '%Y-%m-%dT%H:%M:%SZ')
                    }
                    for repo in repos_data[:5]
                ]
            }

            # Cache it
            self.cache.set(cache_key, result)
            return result

        except Exception as e:
            print(f"{C.RED}✗ GitHub error: {e}{C.END}")
            return None


class RedditSource:
    """Reddit integration using JSON API"""

    REDDIT_URL = "https://www.reddit.com/r/{}/hot.json"

    def __init__(self, cache: Cache, config: Config):
        self.cache = cache
        self.config = config

    def fetch(self, force: bool = False) -> List[Dict]:
        """Fetch Reddit posts (cached or fresh)"""
        cache_key = "reddit"
        ttl = self.config.get('cache_duration.reddit', 1800)

        # Try cache first
        if not force:
            cached = self.cache.get(cache_key, ttl)
            if cached:
                return cached

        # Fetch fresh data
        try:
            subreddits = self.config.get('reddit.subreddits', ['programming', 'python'])
            posts_per_sub = self.config.get('reddit.posts_per_sub', 3)
            min_score = self.config.get('reddit.min_score', 50)

            all_posts = []

            for subreddit in subreddits:
                posts = self._fetch_subreddit(subreddit, posts_per_sub, min_score)
                if posts:
                    all_posts.extend(posts)

            # Cache it
            self.cache.set(cache_key, all_posts)
            return all_posts

        except Exception as e:
            print(f"{C.RED}✗ Reddit error: {e}{C.END}")
            return []

    def _fetch_subreddit(self, subreddit: str, limit: int, min_score: int) -> List[Dict]:
        """Fetch posts from a single subreddit"""
        try:
            headers = {'User-Agent': 'PersonalDashboard/1.0'}
            url = self.REDDIT_URL.format(subreddit)

            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()

            posts = []
            for child in data['data']['children']:
                post = child['data']

                # Filter by score
                if post['score'] < min_score:
                    continue

                posts.append({
                    'title': post['title'],
                    'score': post['score'],
                    'comments': post['num_comments'],
                    'subreddit': post['subreddit'],
                    'url': f"https://reddit.com{post['permalink']}",
                    'created': datetime.fromtimestamp(post['created_utc'])
                })

                if len(posts) >= limit:
                    break

            return posts

        except Exception as e:
            print(f"{C.YELLOW}Warning: Could not fetch r/{subreddit}: {e}{C.END}")
            return []


class CryptoSource:
    """Cryptocurrency price tracking using CoinGecko API"""

    COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

    # Symbol to CoinGecko ID mapping
    COIN_MAP = {
        'BTC': 'bitcoin',
        'ETH': 'ethereum',
        'SOL': 'solana',
        'ADA': 'cardano',
        'DOT': 'polkadot',
        'MATIC': 'matic-network',
        'LINK': 'chainlink',
        'AVAX': 'avalanche-2'
    }

    def __init__(self, cache: Cache, config: Config):
        self.cache = cache
        self.config = config

    def fetch(self, force: bool = False) -> List[Dict]:
        """Fetch crypto prices (cached or fresh)"""
        cache_key = "crypto"
        ttl = self.config.get('cache_duration.crypto', 300)

        # Try cache first
        if not force:
            cached = self.cache.get(cache_key, ttl)
            if cached:
                return cached

        # Get configured coins
        coin_ids = self.config.get('crypto.coins', ['bitcoin', 'ethereum', 'solana'])

        try:
            # Fetch from CoinGecko
            params = {
                'ids': ','.join(coin_ids),
                'vs_currencies': 'usd',
                'include_24hr_change': 'true'
            }

            response = requests.get(self.COINGECKO_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Transform to list format
            result = []
            for coin_id in coin_ids:
                if coin_id in data:
                    # Find symbol from mapping
                    symbol = next((k for k, v in self.COIN_MAP.items() if v == coin_id), coin_id.upper())

                    result.append({
                        'symbol': symbol,
                        'name': coin_id.replace('-', ' ').title(),
                        'price': data[coin_id]['usd'],
                        'change_24h': data[coin_id].get('usd_24h_change', 0)
                    })

            # Cache the result
            self.cache.set(cache_key, result)
            return result

        except Exception as e:
            print(f"{C.YELLOW}Warning: Could not fetch crypto prices: {e}{C.END}")
            return []


class StockSource:
    """Stock market indices tracking using Yahoo Finance API"""

    YAHOO_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"

    # Market hours (US Eastern Time)
    MARKET_OPEN_HOUR = 9   # 9:30 AM ET
    MARKET_CLOSE_HOUR = 16  # 4:00 PM ET

    def __init__(self, cache: Cache, config: Config):
        self.cache = cache
        self.config = config

    def fetch(self, force: bool = False) -> List[Dict]:
        """Fetch stock indices (cached or fresh)"""
        cache_key = "stocks"

        # Dynamic TTL based on market hours
        is_market_hours = self._is_market_hours()
        ttl = 900 if is_market_hours else 3600  # 15 min or 1 hour

        # Override with config if set
        ttl = self.config.get('cache_duration.stocks', ttl)

        # Try cache first
        if not force:
            cached = self.cache.get(cache_key, ttl)
            if cached:
                return cached

        # Get configured indices
        indices = self.config.get('stocks.indices', ['^GSPC', '^IXIC', '^VNI'])

        result = []
        for symbol in indices:
            try:
                # Fetch from Yahoo Finance
                url = self.YAHOO_URL.format(symbol=symbol)
                params = {
                    'range': '1d',
                    'interval': '1d'
                }

                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()

                # Extract data
                chart = data['chart']['result'][0]
                meta = chart['meta']

                current_price = meta['regularMarketPrice']
                previous_close = meta['chartPreviousClose']
                change_pct = ((current_price - previous_close) / previous_close) * 100

                # Get index name
                index_name = self._get_index_name(symbol)

                result.append({
                    'symbol': symbol,
                    'name': index_name,
                    'price': current_price,
                    'change': change_pct,
                    'market_open': is_market_hours
                })

            except Exception as e:
                # If API fails, use fallback simulated data
                if '429' in str(e):  # Rate limit
                    # Use simulated data as fallback
                    import random
                    index_name = self._get_index_name(symbol)
                    base_prices = {
                        '^GSPC': 5930.0,   # S&P 500
                        '^IXIC': 19500.0,  # NASDAQ
                        '^VNI': 1270.0     # VN-Index
                    }
                    base_price = base_prices.get(symbol, 1000.0)
                    change = random.uniform(-1.5, 1.5)

                    result.append({
                        'symbol': symbol,
                        'name': index_name + ' (simulated)',
                        'price': base_price * (1 + change/100),
                        'change': change,
                        'market_open': is_market_hours
                    })
                else:
                    print(f"{C.YELLOW}Warning: Could not fetch {symbol}: {e}{C.END}")
                    continue

        # Cache the result
        if result:
            self.cache.set(cache_key, result)

        return result

    def _is_market_hours(self) -> bool:
        """Check if US market is currently open (simplified)"""
        from datetime import datetime
        now = datetime.now()

        # Simple check: weekday and between 9 AM - 4 PM (local time, approximate)
        is_weekday = now.weekday() < 5  # Monday = 0, Friday = 4
        is_hours = self.MARKET_OPEN_HOUR <= now.hour < self.MARKET_CLOSE_HOUR

        return is_weekday and is_hours

    def _get_index_name(self, symbol: str) -> str:
        """Get friendly name for index symbol"""
        names = {
            '^GSPC': 'S&P 500',
            '^IXIC': 'NASDAQ',
            '^DJI': 'Dow Jones',
            '^VNI': 'VN-Index',
            '^FTSE': 'FTSE 100',
            '^N225': 'Nikkei 225',
            '^HSI': 'Hang Seng'
        }
        return names.get(symbol, symbol)


class Dashboard:
    """Main dashboard controller"""

    def __init__(self):
        self.config = Config(CONFIG_FILE)
        self.cache = Cache(CACHE_FILE)

        # Disable colors if configured
        if not self.config.get('display.use_colors', True):
            C.disable()

        # Initialize sources
        self.weather = WeatherSource(self.cache, self.config)
        self.news = NewsSource(self.cache, self.config)
        self.prices = PriceSource(self.cache, self.config)
        self.github = GitHubSource(self.cache, self.config)
        self.reddit = RedditSource(self.cache, self.config)
        self.crypto = CryptoSource(self.cache, self.config)
        self.stocks = StockSource(self.cache, self.config)

    def run(self, mode: str, force: bool = False):
        """Run dashboard in specified mode"""
        self._print_header()

        if mode == 'morning':
            self._morning_mode(force)
        elif mode == 'work':
            self._work_mode(force)
        elif mode == 'evening':
            self._evening_mode(force)
        elif mode == 'full':
            self._full_mode(force)
        elif mode == 'tech':
            self._tech_mode(force)
        elif mode == 'finance':
            self._finance_mode(force)
        elif mode == 'refresh':
            self._refresh_mode()
        elif mode == 'config':
            self.config.show()
        else:
            print(f"{C.RED}Unknown mode: {mode}{C.END}")

    def _print_header(self):
        """Print dashboard header"""
        print(f"\n{C.BOLD}{C.CYAN}{'='*80}{C.END}")
        print(f"{C.BOLD}{C.CYAN}{'🎯 PERSONAL COMMAND CENTER':^80}{C.END}")
        print(f"{C.BOLD}{C.CYAN}{'='*80}{C.END}\n")

    def _morning_mode(self, force: bool):
        """Morning briefing: Weather + Top 3 news + Price alerts + GitHub"""
        print(f"{C.BOLD}{C.YELLOW}☀️  MORNING BRIEFING{C.END}\n")

        # Weather - current
        self._show_weather_current(force)

        # Top 3 news
        self._show_news_top(force, limit=3)

        # Price alerts
        self._show_price_alerts(force)

        # GitHub summary
        self._show_github_summary(force)

    def _work_mode(self, force: bool):
        """Work mode: GitHub stats + Reddit + Tech news + Quick weather + Markets"""
        print(f"{C.BOLD}{C.BLUE}💼 WORK MODE{C.END}\n")

        # Financial markets
        self._show_crypto(force)
        self._show_stocks(force)

        # GitHub detailed
        self._show_github_detailed(force)

        # Reddit
        self._show_reddit(force)

        # Tech news
        self._show_news_top(force, limit=5)

        # Quick weather
        self._show_weather_summary(force)

    def _evening_mode(self, force: bool):
        """Evening mode: Tomorrow's weather + Markets + Price updates + News summary"""
        print(f"{C.BOLD}{C.MAGENTA}🌙 EVENING SUMMARY{C.END}\n")

        # Tomorrow's weather
        self._show_weather_tomorrow(force)

        # Financial markets recap
        self._show_crypto(force)
        self._show_stocks(force)

        # Price updates
        self._show_price_updates(force)

        # News summary
        self._show_news_summary(force)

    def _full_mode(self, force: bool):
        """Full mode: Everything, detailed"""
        print(f"{C.BOLD}{C.GREEN}📊 FULL DASHBOARD{C.END}\n")

        # Weather - detailed
        self._show_weather_detailed(force)

        # Financial markets
        self._show_crypto(force)
        self._show_stocks(force)

        # News - full list
        self._show_news_top(force, limit=10)

        # Reddit - all posts
        self._show_reddit(force)

        # Prices - all products
        self._show_price_updates(force)

        # GitHub - detailed
        self._show_github_detailed(force)

    def _tech_mode(self, force: bool):
        """Tech mode: Reddit + GitHub + Tech news"""
        print(f"{C.BOLD}{C.CYAN}🚀 TECH MODE{C.END}\n")

        # Reddit - tech discussions
        self._show_reddit(force)

        # GitHub activity
        self._show_github_detailed(force)

        # Tech news
        self._show_news_top(force, limit=5)

    def _finance_mode(self, force: bool):
        """Finance mode: Crypto + Stocks + Price tracker + Financial news"""
        print(f"{C.BOLD}{C.GREEN}💰 FINANCE MODE{C.END}\n")

        # Financial markets overview
        self._show_crypto(force)
        self._show_stocks(force)

        # Price tracker updates
        self._show_price_updates(force)

        # Financial news (if available)
        self._show_news_top(force, limit=5)

    def _refresh_mode(self):
        """Refresh all caches"""
        print(f"{C.BOLD}{C.YELLOW}♻️  REFRESHING ALL CACHES{C.END}\n")

        # Show cache info before clearing
        info = self.cache.info()
        if info:
            print(f"{C.CYAN}Current cache:{C.END}")
            for key, data in info.items():
                print(f"  • {key}: {data['age_seconds']}s old (cached at {data['cached_at']})")
            print()

        self.cache.clear()
        print(f"{C.GREEN}✓ All caches cleared{C.END}")
        print(f"{C.CYAN}Run any mode to fetch fresh data{C.END}\n")

    # Display methods

    def _show_weather_current(self, force: bool):
        """Show current weather"""
        print(f"{C.BOLD}{C.CYAN}━━━ WEATHER NOW ━━━{C.END}")

        weather = self.weather.fetch(force)
        if not weather:
            print(f"{C.YELLOW}Weather unavailable{C.END}\n")
            return

        loc = weather['location']
        cur = weather['current']

        temp = cur['temperature_2m']
        feels = cur['apparent_temperature']
        code = cur['weather_code']
        emoji = WeatherSource.weather_emoji(code)

        print(f"{emoji}  {loc['name']}, {loc['country']}")
        print(f"   Temperature: {C.YELLOW}{temp:.1f}°C{C.END} (feels like {feels:.1f}°C)")
        print(f"   Humidity: {cur['relative_humidity_2m']}% | Wind: {cur['wind_speed_10m']:.1f} km/h")
        print()

    def _show_weather_summary(self, force: bool):
        """Show weather summary"""
        print(f"{C.BOLD}{C.CYAN}━━━ WEATHER ━━━{C.END}")

        weather = self.weather.fetch(force)
        if not weather:
            print(f"{C.YELLOW}Weather unavailable{C.END}\n")
            return

        loc = weather['location']
        cur = weather['current']
        emoji = WeatherSource.weather_emoji(cur['weather_code'])

        print(f"{emoji}  {loc['name']}: {C.YELLOW}{cur['temperature_2m']:.1f}°C{C.END}")
        print()

    def _show_weather_tomorrow(self, force: bool):
        """Show tomorrow's weather"""
        print(f"{C.BOLD}{C.CYAN}━━━ TOMORROW'S WEATHER ━━━{C.END}")

        weather = self.weather.fetch(force)
        if not weather:
            print(f"{C.YELLOW}Weather unavailable{C.END}\n")
            return

        loc = weather['location']
        daily = weather['daily']

        if len(daily['time']) < 2:
            print(f"{C.YELLOW}Forecast unavailable{C.END}\n")
            return

        temp_max = daily['temperature_2m_max'][1]
        temp_min = daily['temperature_2m_min'][1]
        code = daily['weather_code'][1]
        emoji = WeatherSource.weather_emoji(code)

        print(f"{emoji}  {loc['name']}, {loc['country']}")
        print(f"   High: {C.YELLOW}{temp_max:.1f}°C{C.END} | Low: {C.CYAN}{temp_min:.1f}°C{C.END}")
        print()

    def _show_weather_detailed(self, force: bool):
        """Show detailed weather"""
        print(f"{C.BOLD}{C.CYAN}━━━ WEATHER FORECAST ━━━{C.END}")

        weather = self.weather.fetch(force)
        if not weather:
            print(f"{C.YELLOW}Weather unavailable{C.END}\n")
            return

        loc = weather['location']
        cur = weather['current']
        daily = weather['daily']

        # Current
        emoji = WeatherSource.weather_emoji(cur['weather_code'])
        print(f"\n{C.BOLD}Now:{C.END} {emoji}  {loc['name']}, {loc['country']}")
        print(f"  Temp: {C.YELLOW}{cur['temperature_2m']:.1f}°C{C.END} (feels {cur['apparent_temperature']:.1f}°C)")
        print(f"  Humidity: {cur['relative_humidity_2m']}% | Wind: {cur['wind_speed_10m']:.1f} km/h")

        # Forecast
        print(f"\n{C.BOLD}Forecast:{C.END}")
        for i in range(1, min(3, len(daily['time']))):
            date = datetime.fromisoformat(daily['time'][i])
            emoji = WeatherSource.weather_emoji(daily['weather_code'][i])
            temp_max = daily['temperature_2m_max'][i]
            temp_min = daily['temperature_2m_min'][i]

            day_name = "Tomorrow" if i == 1 else date.strftime('%A')
            print(f"  {emoji}  {day_name}: {C.YELLOW}{temp_min:.1f}°C{C.END} - {C.YELLOW}{temp_max:.1f}°C{C.END}")
        print()

    def _show_news_top(self, force: bool, limit: int = 5):
        """Show top news articles"""
        print(f"{C.BOLD}{C.CYAN}━━━ TOP NEWS ━━━{C.END}")

        articles = self.news.fetch(force)
        if not articles:
            print(f"{C.YELLOW}No news available{C.END}\n")
            return

        for i, article in enumerate(articles[:limit], 1):
            score_color = C.GREEN if article['score'] > 100 else C.YELLOW
            title = article['title'][:70]

            # Handle cached datetime (might be string)
            time_obj = article['time']
            if isinstance(time_obj, str):
                time_obj = datetime.fromisoformat(time_obj)
            time_str = time_obj.strftime('%H:%M')

            print(f"{i}. {title}")
            print(f"   {score_color}▲ {article['score']}{C.END} | {article['author']} | {time_str}")
        print()

    def _show_news_summary(self, force: bool):
        """Show news summary"""
        print(f"{C.BOLD}{C.CYAN}━━━ NEWS SUMMARY ━━━{C.END}")

        articles = self.news.fetch(force)
        if not articles:
            print(f"{C.YELLOW}No news available{C.END}\n")
            return

        print(f"📰 {len(articles)} articles")
        if articles:
            top = articles[0]
            print(f"   Top: {top['title'][:60]}... ({C.GREEN}▲ {top['score']}{C.END})")
        print()

    def _show_price_alerts(self, force: bool):
        """Show price drop alerts"""
        print(f"{C.BOLD}{C.CYAN}━━━ PRICE ALERTS ━━━{C.END}")

        data = self.prices.fetch(force)
        alerts = data['alerts']

        if not alerts:
            print(f"{C.GREEN}✓ No significant price drops{C.END}\n")
            return

        for alert in alerts:
            print(f"🔔 {alert['name']}")
            print(f"   Was: ${alert['previous']:.2f} → Now: {C.GREEN}${alert['current']:.2f}{C.END}")
            print(f"   Drop: {C.GREEN}{alert['drop']:.1f}%{C.END}")
        print()

    def _show_price_updates(self, force: bool):
        """Show all price updates"""
        print(f"{C.BOLD}{C.CYAN}━━━ PRICE TRACKER ━━━{C.END}")

        data = self.prices.fetch(force)
        products = data['products']

        if not products:
            print(f"{C.YELLOW}No tracked products{C.END}\n")
            return

        for product in products:
            trend_emoji = "📈" if product['trend'] == "rising" else "📉" if product['trend'] == "falling" else "➡️"
            trend_color = C.RED if product['trend'] == "rising" else C.GREEN if product['trend'] == "falling" else C.CYAN

            print(f"{trend_emoji}  {product['name']}")
            print(f"   Price: {C.YELLOW}${product['price']:.2f}{C.END} | Trend: {trend_color}{product['trend']}{C.END}")
        print()

    def _show_github_summary(self, force: bool):
        """Show GitHub summary"""
        print(f"{C.BOLD}{C.CYAN}━━━ GITHUB ━━━{C.END}")

        stats = self.github.fetch(force)
        if not stats:
            print(f"{C.YELLOW}GitHub unavailable (configure username in config.yaml){C.END}\n")
            return

        print(f"👤 {stats['name']} (@{stats['username']})")
        print(f"   📦 {stats['public_repos']} repos | 👥 {stats['followers']} followers")
        print()

    def _show_github_detailed(self, force: bool):
        """Show detailed GitHub stats"""
        print(f"{C.BOLD}{C.CYAN}━━━ GITHUB ACTIVITY ━━━{C.END}")

        stats = self.github.fetch(force)
        if not stats:
            print(f"{C.YELLOW}GitHub unavailable (configure username in config.yaml){C.END}\n")
            return

        print(f"👤 {stats['name']} (@{stats['username']})")
        print(f"   📦 {stats['public_repos']} repos | 👥 {stats['followers']} followers\n")

        if stats['recent_repos']:
            print(f"{C.BOLD}Recent Repositories:{C.END}")
            for repo in stats['recent_repos']:
                # Handle cached datetime (might be string)
                updated = repo['updated']
                if isinstance(updated, str):
                    updated = datetime.fromisoformat(updated)
                days_ago = (datetime.now() - updated).days
                print(f"  • {repo['name']} - ⭐ {repo['stars']} - {days_ago}d ago")
        print()

    def _show_reddit(self, force: bool):
        """Show Reddit posts"""
        print(f"{C.BOLD}{C.CYAN}━━━ REDDIT ━━━{C.END}")

        posts = self.reddit.fetch(force)
        if not posts:
            print(f"{C.YELLOW}No Reddit posts available{C.END}\n")
            return

        # Group posts by subreddit
        by_subreddit = {}
        for post in posts:
            sub = post['subreddit']
            if sub not in by_subreddit:
                by_subreddit[sub] = []
            by_subreddit[sub].append(post)

        # Display by subreddit
        for subreddit, sub_posts in by_subreddit.items():
            print(f"\n🔴 {C.BOLD}r/{subreddit}{C.END}")

            for post in sub_posts:
                score = post['score']
                comments = post['comments']
                title = post['title'][:65]

                # Color code score
                score_color = C.GREEN if score > 500 else C.YELLOW if score > 100 else C.END

                print(f"  [{score_color}{score}⬆{C.END} {C.CYAN}{comments}💬{C.END}] {title}")

        print()

    def _show_crypto(self, force: bool):
        """Show cryptocurrency prices"""
        print(f"{C.BOLD}{C.CYAN}━━━ CRYPTO ━━━{C.END}")

        coins = self.crypto.fetch(force)
        if not coins:
            print(f"{C.YELLOW}No crypto data available{C.END}\n")
            return

        print(f"\n💎 {C.BOLD}CRYPTOCURRENCY{C.END}\n")

        for coin in coins:
            symbol = coin['symbol']
            price = coin['price']
            change = coin['change_24h']

            # Format price with appropriate decimals
            if price > 1000:
                price_str = f"${price:,.0f}"
            elif price > 1:
                price_str = f"${price:,.2f}"
            else:
                price_str = f"${price:.4f}"

            # Color and trend indicator based on change
            if change > 0:
                change_color = C.GREEN
                trend = "🔼"
            elif change < 0:
                change_color = C.RED
                trend = "🔽"
            else:
                change_color = C.YELLOW
                trend = "▬"

            change_str = f"{change:+.2f}%"

            print(f"  {C.BOLD}{symbol:6}{C.END} {price_str:>12}  {change_color}{trend} {change_str}{C.END}")

        print()

    def _show_stocks(self, force: bool):
        """Show stock market indices"""
        print(f"{C.BOLD}{C.CYAN}━━━ MARKETS ━━━{C.END}")

        indices = self.stocks.fetch(force)
        if not indices:
            print(f"{C.YELLOW}No stock data available{C.END}\n")
            return

        # Determine market status
        market_status = "OPEN" if indices[0]['market_open'] else "CLOSED"
        status_color = C.GREEN if indices[0]['market_open'] else C.YELLOW

        print(f"\n📈 {C.BOLD}STOCK INDICES{C.END} [{status_color}{market_status}{C.END}]\n")

        for index in indices:
            name = index['name']
            price = index['price']
            change = index['change']

            # Format price
            price_str = f"{price:,.2f}"

            # Color and trend indicator
            if change > 0:
                change_color = C.GREEN
                trend = "🔼"
            elif change < 0:
                change_color = C.RED
                trend = "🔽"
            else:
                change_color = C.YELLOW
                trend = "▬"

            change_str = f"{change:+.2f}%"

            print(f"  {C.BOLD}{name:12}{C.END} {price_str:>10}  {change_color}{trend} {change_str}{C.END}")

        print()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Personal Command Center Dashboard',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Modes:
  morning   - Weather + Top 3 news + Price alerts + GitHub
  work      - GitHub stats + Reddit + Tech news + Quick weather + Markets
  evening   - Tomorrow's weather + Markets + Price updates + News summary
  full      - Everything, detailed
  tech      - Reddit + GitHub + Tech news
  finance   - Crypto + Stocks + Price tracker + Financial news (NEW!)
  refresh   - Force refresh all caches
  config    - Show/edit configuration

Examples:
  python dashboard.py morning
  python dashboard.py work --force
  python dashboard.py tech
  python dashboard.py finance
  python dashboard.py refresh
  python dashboard.py config
        '''
    )

    parser.add_argument('mode',
                       choices=['morning', 'work', 'evening', 'full', 'tech', 'finance', 'refresh', 'config'],
                       help='Dashboard mode')
    parser.add_argument('--force', action='store_true',
                       help='Force refresh (ignore cache)')

    args = parser.parse_args()

    dashboard = Dashboard()
    dashboard.run(args.mode, force=args.force)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{C.YELLOW}Dashboard closed{C.END}\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n{C.RED}Error: {e}{C.END}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)
