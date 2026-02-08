from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import yfinance as yf

from app.db import get_connection, release_connection
from app.sector_engine import get_sector_live
from app.scheduler import start_scheduler
from app.fetcher import fetch_news

app = FastAPI()

# -------- CORS --------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------- STARTUP (Scheduler) --------
@app.on_event("startup")
def startup_event():
    start_scheduler()
    print("✅ Scheduler started")

# ✅ -------- WARM LIVE CACHE --------
@app.on_event("startup")
def warm_cache():
    print("🔥 Warming live cache...")
    get_sector_live()

# -------- TEST NEWS FETCH --------
@app.get("/test-news")
def test_news():
    fetch_news()
    return {"status":"news fetched"}

# -------- ROOT --------
@app.get("/")
def root():
    return {"status":"Nexyraa backend live"}

# -------- LIVE SECTOR --------
@app.get("/sector-live")
def sector_live():
    return get_sector_live()

# -------- SECTOR HISTORY --------
@app.get("/sector-history")
def sector_history(sector:str="IT"):

    from app.sector_map import SECTOR_STOCKS

    stocks = SECTOR_STOCKS.get(sector, [])[:5]
    data_points = []

    for s in stocks:
        try:
            df = yf.Ticker(s).history(period="15day")
            if len(df)>0:
                data_points.append(df["Close"].tolist())
        except:
            pass

    avg=[]
    if data_points:
        for i in range(len(data_points[0])):
            vals=[d[i] for d in data_points if len(d)>i]
            avg.append(sum(vals)/len(vals))

    return avg

# -------- NEWS MOOD --------
@app.get("/sector-mood")
def sector_mood():

    conn=get_connection()
    cur=conn.cursor()

    cur.execute("""
        SELECT sector, AVG(sentiment)
        FROM news_raw
        GROUP BY sector
    """)

    rows=cur.fetchall()

    cur.close()
    release_connection(conn)

    return {r[0]:float(r[1]) for r in rows}

# -------- NEWS LIST --------
@app.get("/news")
def news():

    conn=get_connection()
    cur=conn.cursor()

    cur.execute("""
        SELECT title, source, url
        FROM news_raw
        ORDER BY published_at DESC
        LIMIT 30
    """)

    rows=cur.fetchall()

    cur.close()
    release_connection(conn)

    return [
        {"title":r[0],"source":r[1],"url":r[2]}
        for r in rows
    ]

# -------- WEBSOCKET --------
@app.websocket("/ws")
async def websocket_endpoint(ws:WebSocket):

    await ws.accept()
    print("WS CONNECTED")

    try:
        while True:
            data=get_sector_live()

            await ws.send_json({
                "type":"live",
                "payload":data
            })

            await asyncio.sleep(60)

    except Exception as e:
        print("WS ERROR:",e)
