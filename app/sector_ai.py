from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# -------- LOAD MODEL (only once) --------
model = SentenceTransformer("all-MiniLM-L6-v2")

# -------- SECTOR KNOWLEDGE BASE --------
SECTOR_TEXTS = {

    "BANKING": "banking stocks, RBI policy, loans, credit growth, private banks",
    "IT": "software services, technology companies, AI, cloud computing, IT outsourcing",
    "PHARMA": "pharmaceutical companies, medicines, drug approvals, healthcare",
    "ENERGY": "oil gas companies, power sector, renewable energy, electricity",
    "AUTO": "automobile companies, EV vehicles, car manufacturers",
    "FMCG": "consumer goods, food brands, household products, retail demand",
    "METALS": "steel aluminium metal industry mining companies",
    "REALTY": "real estate housing property market construction",
    "DEFENCE": "defence equipment military contracts aerospace",
    "TELECOM": "telecom operators, mobile networks, 5G rollout",

    "INFRA": "infrastructure projects roads highways construction",
    "AVIATION": "airlines airports aviation industry travel",
    "CHEMICAL": "chemical companies fertilizers specialty chemicals",
    "TEXTILE": "textile industry garments fabric exports",
    "MEDIA": "media companies broadcasting entertainment",
    "PSU": "public sector undertakings government owned companies",
    "RAILWAYS": "railway projects train networks metro rail",
    "PORTS": "ports shipping logistics cargo handling",
    "LOGISTICS": "logistics supply chain warehousing transport",
    "FINTECH": "fintech startups digital payments UPI finance apps",
    "INSURANCE": "insurance companies life and general insurance",
    "MUTUAL_FUNDS": "mutual funds SIP investments asset management",
    "E_COMMERCE": "ecommerce online shopping marketplaces",
    "EDTECH": "education technology online learning platforms",
    "AGRI": "agriculture farming agri business tractors fertilizers"

}

# -------- PRECOMPUTE EMBEDDINGS --------
sector_names = list(SECTOR_TEXTS.keys())
sector_embeddings = model.encode(
    list(SECTOR_TEXTS.values()),
    normalize_embeddings=True
)

# -------- DETECT FUNCTION --------
def detect_sector(title):

    title_embedding = model.encode(
        [title],
        normalize_embeddings=True
    )

    scores = cosine_similarity(
        title_embedding,
        sector_embeddings
    )[0]

    best_idx = np.argmax(scores)
    best_score = scores[best_idx]

    # Confidence threshold
    if best_score < 0.35:
        return "GENERAL"

    return sector_names[best_idx]
