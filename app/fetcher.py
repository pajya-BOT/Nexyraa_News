import feedparser
import logging
from datetime import datetime

from app.db import get_connection, release_connection
from app.sentiment import get_sentiment
from app.sector_ai import detect_sector

logging.basicConfig(level=logging.INFO)

# ---------- INDIA-ONLY RSS ----------
RSS_FEEDS = [
    ("Moneycontrol","https://www.moneycontrol.com/rss/business.xml"),
    ("EconomicTimes","https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms"),
    ("BusinessStandard","https://www.business-standard.com/rss/markets-106.rss"),
    ("Mint","https://www.livemint.com/rss/markets"),
    ("Google","https://news.google.com/rss/search?q=indian+stock+market+nifty+bse+nse&hl=en-IN&gl=IN&ceid=IN:en"),
]

# ---------- INDIA KEYWORDS ----------
INDIA_TAGS = [
    "india","indian","nse","bse","sensex","nifty","banknifty",
    "midcap","smallcap","largecap","dalal street","sebi","rbi",
    "nifty 50","nifty pharma","nifty auto","nifty metal",
    "reliance","tcs","infosys","hdfc","icici","sbi","adani",
    "intraday","ipo","market rally","stock fall","stocks to watch",
]

# ---------- FETCH ----------
def fetch_news():

    logging.info("🚀 Fetching Indian market news...")

    conn = get_connection()
    cur = conn.cursor()

    inserted = 0

    for source_name, url in RSS_FEEDS:

        feed = feedparser.parse(url)

        for e in feed.entries[:25]:

            title = e.title.lower()
            link = e.link

            # India filter
            if not any(tag in title for tag in INDIA_TAGS):
                continue

            sentiment = get_sentiment(title)
            sector = detect_sector(title)

            cur.execute("""
                INSERT INTO news_raw
                (title, source, url, published_at, sentiment, sector)
                VALUES (%s,%s,%s,%s,%s,%s)
                ON CONFLICT (url) DO NOTHING
            """, (
                title,
                source_name,
                link,
                datetime.utcnow(),
                sentiment,
                sector
            ))

            inserted += 1

    conn.commit()
    cur.close()
    release_connection(conn)

    logging.info(f"🔥 Inserted {inserted} Indian news")


# ---------- CLEANUP ----------
def cleanup_old_news():

    logging.info("🧹 Cleaning old news...")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM news_raw
        WHERE published_at < NOW() - INTERVAL '7 days'
    """)

    deleted = cur.rowcount

    conn.commit()
    cur.close()
    release_connection(conn)

    logging.info(f"🗑 Deleted {deleted} old news")
