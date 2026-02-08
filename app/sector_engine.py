import yfinance as yf
import time
from app.sector_map import SECTOR_STOCKS

CACHE = {"data": None, "time": 0}
CACHE_TTL = 180  # 3 min


def get_sector_live():

    # ---- CACHE HIT ----
    if CACHE["data"] and (time.time() - CACHE["time"] < CACHE_TTL):
        return CACHE["data"]

    result = {}

    for sector, stocks in SECTOR_STOCKS.items():

        changes = []

        for s in stocks[:8]:   # ⚡ speed boost
            try:
                df = yf.Ticker(s).history(period="5d")

                if len(df) >= 2:
                    prev = df["Close"].iloc[-2]
                    curr = df["Close"].iloc[-1]

                    if prev > 0:
                        pct = ((curr - prev) / prev) * 100
                        changes.append(pct)

            except:
                continue

        if changes:
            result[sector] = round(sum(changes)/len(changes),2)

    CACHE["data"] = result
    CACHE["time"] = time.time()

    return result
