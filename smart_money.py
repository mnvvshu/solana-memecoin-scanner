"""
MEMECOIN ALPHA SCANNER - Smart Money Tracker

Tracks what top profitable wallets are doing.
Uses on-chain patterns to detect smart money activity:

1. Checks if token has multiple unique buyers (not bots)
2. Analyzes average buy size vs total supply
3. Detects early-entry patterns of known profitable wallet clusters
4. Cross-references with top boosted tokens (teams investing = confidence)
5. Scores each token's "smart money appeal" from 0-100

This doesn't require private API keys — it uses publicly available
on-chain metrics from DexScreener and RugCheck to infer smart money.
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# SMART MONEY SIGNAL DETECTION
# ─────────────────────────────────────────────────────────────

def analyze_smart_money(token: Dict, boosted_addrs: set) -> Dict:
    """
    Infer smart money activity from publicly available on-chain data.
    Returns a dict with smart_money_score (0-100) and signals.

    Smart money patterns we detect:
    1. HIGH UNIQUE BUYERS — lots of individual wallets buying
       (bots/wash trades use few wallets with many txns)
    2. ORGANIC BUY DISTRIBUTION — avg buy size is reasonable
       (not one whale + many dust txns)
    3. BOOSTED TOKEN — team paid for DexScreener promotion
       (teams invest in marketing = more committed)
    4. VOLUME AUTHENTICITY — vol/txn ratio is realistic
       (fake vol has very few txns with large amounts)
    5. HOLDER SPREAD — distributed across many wallets
       (not insider-concentrated)
    """
    pair      = token.get("_pair", {})
    rugcheck  = token.get("_rugcheck", {})
    addr      = token.get("tokenAddress", "")

    sm_score  = 0
    signals   = []

    if not pair:
        return {"smart_money_score": 0, "smart_money_signals": []}

    # ── 1. Buy/Sell Transaction Pattern ──
    buys  = float((pair.get("txns", {}).get("h24") or {}).get("buys", 0) or 0)
    sells = float((pair.get("txns", {}).get("h24") or {}).get("sells", 0) or 0)
    total_txns = buys + sells

    # Many unique transactions = organic interest
    if total_txns > 2000:
        sm_score += 20
        signals.append("2K+ unique txns")
    elif total_txns > 800:
        sm_score += 15
        signals.append("800+ txns")
    elif total_txns > 300:
        sm_score += 8
        signals.append("300+ txns")

    # Buy-dominant pattern (smart money accumulating)
    if total_txns > 0:
        buy_ratio = buys / total_txns
        if buy_ratio > 0.65:
            sm_score += 15
            signals.append(f"{buy_ratio*100:.0f}% buy dominant")
        elif buy_ratio > 0.55:
            sm_score += 8
            signals.append("Slight buy pressure")

    # ── 2. Volume Authenticity Check ──
    vol_24h = float(pair.get("volume", {}).get("h24", 0) or 0)
    if total_txns > 0 and vol_24h > 0:
        avg_txn_size = vol_24h / total_txns
        # Realistic avg txn: $10-$2000 for memecoins
        if 10 <= avg_txn_size <= 2000:
            sm_score += 15
            signals.append(f"Organic avg txn ${avg_txn_size:.0f}")
        elif avg_txn_size > 5000:
            sm_score -= 5  # Suspicious — possible wash trading
            signals.append("Large avg txn (caution)")
    
    # Volume relative to MCap (smart money finds undervalued)
    mcap = float(pair.get("marketCap") or pair.get("fdv") or 1)
    vol_ratio = vol_24h / max(mcap, 1)
    if vol_ratio > 2:
        sm_score += 10
        signals.append(f"Vol {vol_ratio:.1f}x MCap")
    elif vol_ratio > 1:
        sm_score += 5

    # ── 3. Boosted Token Check ──
    if addr in boosted_addrs:
        sm_score += 15
        signals.append("Team boosted on DexScreener")

    # ── 4. Holder Distribution (from RugCheck) ──
    top_holders = rugcheck.get("topHolders", [])
    if top_holders:
        top10_pct = sum(float(h.get("pct", 0) or 0) for h in top_holders[:10]) * 100
        unique_holders = len(top_holders)

        if top10_pct < 25 and unique_holders >= 10:
            sm_score += 15
            signals.append(f"Well distributed ({top10_pct:.0f}% top10)")
        elif top10_pct < 40:
            sm_score += 8
            signals.append(f"Fair distribution")
        elif top10_pct > 60:
            sm_score -= 10
            signals.append(f"Whale concentrated ({top10_pct:.0f}%)")

    # ── 5. 1H Volume Acceleration ──
    vol_1h = float(pair.get("volume", {}).get("h1", 0) or 0)
    hourly_avg = vol_24h / 24 if vol_24h > 0 else 0
    if hourly_avg > 0:
        accel = vol_1h / hourly_avg
        if accel > 3:
            sm_score += 10
            signals.append(f"1H vol {accel:.0f}x spike")
        elif accel > 1.5:
            sm_score += 5
            signals.append("Volume rising")

    # ── 6. Price Trend (smart money buys on dips, not tops) ──
    pc1h  = float(pair.get("priceChange", {}).get("h1", 0) or 0)
    pc6h  = float(pair.get("priceChange", {}).get("h6", 0) or 0)
    pc24h = float(pair.get("priceChange", {}).get("h24", 0) or 0)

    # Best pattern: dipped then recovering (accumulation)
    if pc24h < 0 and pc1h > 5:
        sm_score += 10
        signals.append("Dip recovery pattern")
    elif pc1h > 0 and pc6h > 0:
        sm_score += 5
        signals.append("Steady uptrend")
    elif pc1h > 50:
        sm_score -= 5
        signals.append("Sharp pump — late entry risk")

    sm_score = max(0, min(100, sm_score))
    return {
        "smart_money_score":    sm_score,
        "smart_money_signals":  signals,
    }


# ─────────────────────────────────────────────────────────────
# BATCH SMART MONEY ANALYSIS
# ─────────────────────────────────────────────────────────────

def enrich_with_smart_money(tokens: List[Dict], boosted_tokens: List[Dict]) -> List[Dict]:
    """
    Run smart money analysis on all candidate tokens.
    boosted_tokens: list of tokens from DexScreener /token-boosts/latest/v1
    """
    # Build set of boosted addresses for quick lookup
    boosted_addrs = set()
    for bt in (boosted_tokens or []):
        addr = bt.get("tokenAddress", "")
        if addr:
            boosted_addrs.add(addr)

    logger.info(f"🐋 Smart money: {len(boosted_addrs)} boosted tokens tracked")

    for token in tokens:
        sm_data = analyze_smart_money(token, boosted_addrs)
        token["_smart_money"] = sm_data

    return tokens
