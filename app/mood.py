from app.db import get_connection

SECTORS = {

    # 🏦 FINANCIALS
    "BANKING": [
        "hdfc","icici","sbi","axis","kotak","bank",
        "federal bank","idfc","yes bank","pnb"
    ],

    "NBFC": [
        "bajaj finance","bajaj finserv","cholamandalam",
        "muthoot","manappuram","nbfc"
    ],

    "INSURANCE": [
        "lic","hdfc life","sbi life","icici prudential",
        "insurance"
    ],

    # 💻 IT
    "IT": [
        "tcs","infosys","wipro","hcl","tech mahindra",
        "ltimindtree","coforge","persistent"
    ],

    # 💊 PHARMA
    "PHARMA": [
        "pharma","cipla","dr reddy","sun pharma",
        "lupin","zydus","biocon"
    ],

    # ⚡ ENERGY
    "ENERGY": [
        "reliance","ongc","ntpc","powergrid",
        "oil","gas","adani power","coal india"
    ],

    # 🚗 AUTO
    "AUTO": [
        "maruti","tata motors","mahindra",
        "eicher","ashok leyland","auto stocks"
    ],

    # 🛒 FMCG
    "FMCG": [
        "hul","itc","nestle","britannia",
        "dabur","marico","fmcg"
    ],

    # 🏗️ INFRA
    "INFRA": [
        "l&t","gmr","irb infra","nbcc",
        "construction","infrastructure"
    ],

    # 🏠 REALTY
    "REALTY": [
        "dlf","godrej properties","oberio realty",
        "real estate","property market"
    ],

    # 🔩 METALS
    "METALS": [
        "tata steel","jsw steel","hindalco",
        "vedanta","metal stocks","steel"
    ],

    # 🛡️ DEFENCE
    "DEFENCE": [
        "hal","bel","bharat dynamics",
        "defence stocks","mazagon dock"
    ],

    # 📡 TELECOM
    "TELECOM": [
        "jio","airtel","vodafone idea",
        "telecom sector"
    ],

    # 🧪 CHEMICALS
    "CHEMICALS": [
        "pidilite","deepak nitrite","aarti industries",
        "chemical stocks"
    ],

    # 🧵 TEXTILES
    "TEXTILES": [
        "raymond","trident","arvind",
        "textile stocks"
    ],

    # ✈️ AVIATION
    "AVIATION": [
        "indigo","spicejet","aviation",
        "airline stocks"
    ],

    # 🛍️ RETAIL
    "RETAIL": [
        "dmart","trent","reliance retail",
        "retail sector"
    ],

    # 💻 CAPITAL GOODS
    "CAPITAL_GOODS": [
        "siemens","abb","bharat electronics",
        "capital goods"
    ],

    # ⛏️ MINING
    "MINING": [
        "coal india","nmcd","mining sector"
    ],

    # 🌱 RENEWABLE
    "RENEWABLE": [
        "adani green","tata power solar",
        "renewable energy","solar stocks"
    ],
}


def get_sector_mood():
    conn = get_connection()
    cur = conn.cursor()

    mood = {}

    for sector, words in SECTORS.items():
        score = 0
        hits = 0

        for w in words:
            cur.execute("""
                SELECT AVG(sentiment)
                FROM news_raw
                WHERE title ILIKE %s
                AND published_at > NOW() - INTERVAL '24 HOURS'
            """, (f"%{w}%",))

            res = cur.fetchone()[0]

            if res is not None:
                score += res
                hits += 1

        mood[sector] = round(score / hits, 2) if hits > 0 else 0

    cur.close()
    conn.close()

    return mood
