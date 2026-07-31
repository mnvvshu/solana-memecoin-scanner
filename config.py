"""
🚀 MEMECOIN ALPHA SCANNER - Core Configuration & Constants
"""

# ─────────────────────────────────────────────
# API ENDPOINTS
# ─────────────────────────────────────────────
DEXSCREENER_BASE = "https://api.dexscreener.com"
RUGCHECK_BASE = "https://api.rugcheck.xyz/v1"
BIRDEYE_BASE = "https://public-api.birdeye.so"

ENDPOINTS = {
    "new_pairs":        f"{DEXSCREENER_BASE}/token-profiles/latest/v1",
    "boosted_tokens":   f"{DEXSCREENER_BASE}/token-boosts/latest/v1",
    "top_boosted":      f"{DEXSCREENER_BASE}/token-boosts/top/v1",
    "search_pairs":     f"{DEXSCREENER_BASE}/latest/dex/search",
    "pair_detail":      f"{DEXSCREENER_BASE}/latest/dex/pairs",
    "token_pairs":      f"{DEXSCREENER_BASE}/latest/dex/tokens",
    "rugcheck_report":  f"{RUGCHECK_BASE}/tokens/{{address}}/report/summary",
}

# ─────────────────────────────────────────────
# SCORING WEIGHTS (must sum to 100)
# ─────────────────────────────────────────────
SCORE_WEIGHTS = {
    "security":           20,   # 🔒 Security audit & auth checks (20%)
    "liquidity":          15,   # 💧 Exit liquidity size (15%)
    "narrative":          15,   # 💎 Memetic / cultural narrative (15%)
    "momentum":           15,   # 📈 Volume & transaction momentum (15%)
    "holder_quality":     15,   # 👥 Decentralized holder spread (15%)
    "risk_mitigation":    10,   # 🛡️ Low risk indicators (10%)
    "organic_attention":  10,   # 📢 Genuine community engagement (10%)
}

# ─────────────────────────────────────────────
# RUGCHECK RISK LEVELS
# ─────────────────────────────────────────────
RUGCHECK_RISK = {
    "Good":    "✅",
    "Low":     "🟢",
    "Medium":  "🟡",
    "High":    "🔴",
    "Unknown": "⚪",
}

# ─────────────────────────────────────────────
# EMOJIS
# ─────────────────────────────────────────────
EMOJI = {
    "rocket":   "🚀",
    "fire":     "🔥",
    "gem":      "💎",
    "warning":  "⚠️",
    "money":    "💰",
    "chart":    "📈",
    "lock":     "🔒",
    "unlock":   "🔓",
    "skull":    "💀",
    "star":     "⭐",
    "target":   "🎯",
    "brain":    "🧠",
    "clock":    "⏰",
    "whale":    "🐳",
    "shield":   "🛡️",
    "alert":    "🚨",
    "moon":     "🌙",
    "bull":     "🐂",
    "scan":     "🔍",
    "check":    "✅",
    "cross":    "❌",
    "solana":   "◎",
    "eth":      "Ξ",
    "bnb":      "⬡",
}

# ─────────────────────────────────────────────
# CHAIN DISPLAY NAMES
# ─────────────────────────────────────────────
CHAIN_NAMES = {
    "solana":   "Solana",
    "bsc":      "BSC",
    "ethereum": "Ethereum",
    "base":     "Base",
    "polygon":  "Polygon",
}

# ─────────────────────────────────────────────
# EXPLORER URLS
# ─────────────────────────────────────────────
EXPLORERS = {
    "solana":   "https://solscan.io/token/{}",
    "bsc":      "https://bscscan.com/token/{}",
    "ethereum": "https://etherscan.io/token/{}",
    "base":     "https://basescan.org/token/{}",
}

DEXSCREENER_TOKEN_URL = "https://dexscreener.com/{}/{}"
AXIOM_URL = "https://axiom.trade/t/{}/@alpha"

# ─────────────────────────────────────────────
# PREDICTION ACCURACY DISCLAIMER
# ─────────────────────────────────────────────
DISCLAIMER = (
    "⚠️ <b>DYOR</b> — These are algorithmic signals only, NOT financial advice. "
    "Memecoin trading is extremely high-risk. Never invest more than you can afford to lose."
)
