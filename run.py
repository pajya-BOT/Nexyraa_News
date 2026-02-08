from app.fetcher import fetch_news
from app.mood import get_sector_mood

fetch_news()

print("Sector Mood:", get_sector_mood())
