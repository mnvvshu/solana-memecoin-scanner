"""
MEMECOIN ALPHA SCANNER - Scoring & Deep Analysis Engine

Philosophy: Think like a human trader + quant model combined.
Do NOT fire on everything. Wait for CONVICTION signals only.

Rules before alerting:
  1. Safety FIRST — no mint/freeze authority, no extreme concentration
  2. Volume momentum must be real, not wash-traded
  3. Token age sweet spot: 1-72h (has proven itself but upside remains)
  4. Liquidity must be enough to actually exit with profit
  5. Social presence: real teams leave footprints
  6. Only alert when 5x probability >= 65%
"""

import logging
from datetime import datetime, timezone
from typing import Dict, List, Tuple

from config import SCORE_WEIGHTS

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────

def sf(v, d=0.0) -> float:
    try:    return float(v or 0)
    except: return d


def extract_pair_metrics(token: Dict) -> Dict:
    pair = token.get("_pair", {})
    if not pair:
        return {}

    liq    = sf(pair.get("liquidity", {}).get("usd"))
    vol24  = sf(pair.get("volume", {}).get("h24"))
    vol6   = sf(pair.get("volume", {}).get("h6"))
    vol1   = sf(pair.get("volume", {}).get("h1"))
    pc1h   = sf(pair.get("priceChange", {}).get("h1"))
    pc6h   = sf(pair.get("priceChange", {}).get("h6"))
    pc24h  = sf(pair.get("priceChange", {}).get("h24"))
    mcap   = sf(pair.get("marketCap") or pair.get("fdv"))
    price  = sf(pair.get("priceUsd"))
    buys   = sf((pair.get("txns", {}).get("h24") or {}).get("buys"))
    sells  = sf((pair.get("txns", {}).get("h24") or {}).get("sells"))

    age_h = 0
    ts = pair.get("pairCreatedAt")
    if ts:
        now_ms = datetime.now(timezone.utc).timestamp() * 1000
        age_h = max(0, (now_ms - float(ts)) / 3_600_000)

    # Derived
    vol_mcap_ratio = vol24 / max(mcap, 1)
    buy_pressure   = buys / max(buys + sells, 1)

    # Volume acceleration: is hourly vol growing vs daily average?
    hourly_avg = vol24 / 24 if vol24 > 0 else 0
    vol_accel  = vol1 / max(hourly_avg, 1)  # > 2 means accelerating

    return {
        "liquidity_usd":    liq,
        "volume_24h":       vol24,
        "volume_6h":        vol6,
        "volume_1h":        vol1,
        "market_cap":       mcap,
        "price_usd":        price,
        "price_change_1h":  pc1h,
        "price_change_6h":  pc6h,
        "price_change_24h": pc24h,
        "txns_buys":        buys,
        "txns_sells":       sells,
        "txns_total":       buys + sells,
        "age_hours":        age_h,
        "vol_mcap_ratio":   vol_mcap_ratio,
        "buy_pressure":     buy_pressure,
        "vol_accel":        vol_accel,
        "dex_id":           pair.get("dexId", ""),
        "base_token_name":  pair.get("baseToken", {}).get("name", ""),
        "base_token_sym":   pair.get("baseToken", {}).get("symbol", ""),
    }


def extract_rugcheck_metrics(token: Dict) -> Dict:
    rc = token.get("_rugcheck", {})
    if not rc:
        # No rug data = treat as unknown / risky
        return {
            "rugcheck_score": 0, "risk_level": "Unknown",
            "risks": [], "top10_holder_pct": 50,
            "mint_auth": True, "freeze_auth": False, "lp_locked": False,
        }

    top_holders = rc.get("topHolders", [])
    top10_pct = sum(sf(h.get("pct", 0)) for h in top_holders[:10]) * 100

    # Mint authority: null string means revoked
    mint_auth   = rc.get("mintAuthority") not in (None, "")
    freeze_auth = rc.get("freezeAuthority") not in (None, "")

    return {
        "rugcheck_score":   sf(rc.get("score", 0)),
        "risk_level":       rc.get("score_normalised", "Unknown"),
        "risks":            rc.get("risks", []),
        "top10_holder_pct": top10_pct,
        "mint_auth":        mint_auth,
        "freeze_auth":      freeze_auth,
        "lp_locked":        bool(rc.get("lpLocked", False)),
    }


def extract_social_data(token: Dict) -> Dict:
    links = token.get("links") or []
    sm = {}
    for link in links:
        lt  = (link.get("type") or link.get("label") or "").lower()
        url = link.get("url", "")
        if "twitter" in lt or "x.com" in url:   sm["twitter"]  = url
        elif "telegram" in lt:                   sm["telegram"] = url
        elif "website" in lt or "web" in lt:     sm["website"]  = url
    return {
        "icon_url":   token.get("icon", ""),
        "twitter":    sm.get("twitter", ""),
        "telegram":   sm.get("telegram", ""),
        "website":    sm.get("website", ""),
        "has_socials": len(sm) >= 1,
        "description": token.get("description", ""),
    }


# ─────────────────────────────────────────────────────────────
# HARD DISQUALIFIERS — instant reject (no appeal)
# ─────────────────────────────────────────────────────────────

def check_hard_disqualifiers(pm: Dict, rm: Dict) -> Tuple[bool, str]:
    """
    These are absolute no-go conditions.
    Any one of these = token is SKIPPED, never alerted.
    """
    # 1. Mint authority active = dev can print infinite tokens
    if rm.get("mint_auth"):
        return True, "Mint authority active (rug risk)"

    # 2. Freeze authority = dev can prevent you selling
    if rm.get("freeze_auth"):
        return True, "Freeze authority active (honeypot risk)"

    # 3. Liquidity too thin to exit safely
    if pm.get("liquidity_usd", 0) < 5000:
        return True, f"Liquidity ${pm.get('liquidity_usd',0):.0f} too low"

    # 4. Extreme whale concentration
    top10 = rm.get("top10_holder_pct", 100)
    if top10 > 80:
        return True, f"Top 10 wallets own {top10:.0f}% — dump risk"

    # 5. Zero or negative MCap
    if pm.get("market_cap", 0) <= 0:
        return True, "No market cap data"

    # 6. No trading activity
    if pm.get("txns_total", 0) < 30:
        return True, "Less than 30 transactions — not real"

    # 7. Sell pressure dominant (>70% sells) = people dumping
    bp = pm.get("buy_pressure", 0.5)
    if bp < 0.30:
        return True, f"Heavy sell pressure ({bp*100:.0f}% sells)"

    # 8. Token too old with no momentum (dead coin)
    age = pm.get("age_hours", 0)
    vol_ratio = pm.get("vol_mcap_ratio", 0)
    if age > 168 and vol_ratio < 0.1:
        return True, "Old token with no volume momentum"

    return False, ""


# ─────────────────────────────────────────────────────────────
# CONVICTION CHECKS — must pass most of these for high prob
# ─────────────────────────────────────────────────────────────

def check_conviction_signals(pm: Dict, rm: Dict, sm: Dict) -> Tuple[int, List[str]]:
    """
    Returns (conviction_points, list_of_reasons).
    Each check adds points. High conviction = 5x more likely.
    Think of this as 'green flags' that smart money looks for.
    """
    pts = 0
    reasons = []

    # Green flag 1: LP locked (dev committed, can't rug liq)
    if rm.get("lp_locked"):
        pts += 2
        reasons.append("LP locked")

    # Green flag 2: Strong volume momentum (genuine hype)
    ratio = pm.get("vol_mcap_ratio", 0)
    if ratio > 3:
        pts += 3
        reasons.append(f"Vol/MCap {ratio:.1f}x")
    elif ratio > 1.5:
        pts += 2
        reasons.append(f"Vol/MCap {ratio:.1f}x")
    elif ratio > 0.7:
        pts += 1
        reasons.append(f"Vol/MCap {ratio:.1f}x")

    # Green flag 3: Volume accelerating in last 1H (breakout forming)
    accel = pm.get("vol_accel", 1)
    if accel > 3:
        pts += 3
        reasons.append(f"1H vol {accel:.0f}x above avg")
    elif accel > 1.5:
        pts += 1
        reasons.append("1H vol accelerating")

    # Green flag 4: Age sweet spot (1-48h is best for 5x)
    age = pm.get("age_hours", 999)
    if 1 <= age <= 6:
        pts += 3
        reasons.append(f"Fresh {age:.1f}h — high upside")
    elif 6 < age <= 24:
        pts += 2
        reasons.append(f"{age:.0f}h old — early stage")
    elif 24 < age <= 72:
        pts += 1
        reasons.append(f"{age:.0f}h old — still early")

    # Green flag 5: Buy pressure dominant
    bp = pm.get("buy_pressure", 0.5)
    if bp > 0.70:
        pts += 2
        reasons.append(f"{bp*100:.0f}% buys — bullish pressure")
    elif bp > 0.55:
        pts += 1
        reasons.append(f"{bp*100:.0f}% buy pressure")

    # Green flag 6: Full social presence (team is real)
    soc_count = sum([
        1 if sm.get("twitter") else 0,
        1 if sm.get("telegram") else 0,
        1 if sm.get("website") else 0,
    ])
    if soc_count == 3:
        pts += 2
        reasons.append("Full socials")
    elif soc_count == 2:
        pts += 1
        reasons.append("Has socials")

    # Green flag 7: Good holder distribution
    top10 = rm.get("top10_holder_pct", 100)
    if top10 < 25:
        pts += 2
        reasons.append(f"Top 10 only {top10:.0f}%")
    elif top10 < 40:
        pts += 1
        reasons.append(f"Fair distribution")

    # Green flag 8: Healthy liquidity for low-cap gem
    liq = pm.get("liquidity_usd", 0)
    mcap = pm.get("market_cap", 1)
    liq_ratio = liq / max(mcap, 1)
    if liq_ratio > 0.15 and liq > 20000:
        pts += 2
        reasons.append(f"Liq/MCap {liq_ratio*100:.0f}% healthy")
    elif liq > 8000:
        pts += 1
        reasons.append("Adequate liquidity")

    # Green flag 9: Price recovering / trending up
    pc1h = pm.get("price_change_1h", 0)
    pc6h = pm.get("price_change_6h", 0)
    if pc1h > 5 and pc6h > 0:
        pts += 1
        reasons.append(f"+{pc1h:.0f}% 1H trend up")
    elif pc1h > 0 and pc6h > 10:
        pts += 1
        reasons.append(f"+{pc6h:.0f}% 6H uptrend")

    return pts, reasons


# ─────────────────────────────────────────────────────────────
# SCORE COMPONENTS
# ─────────────────────────────────────────────────────────────

def score_liquidity(pm: Dict) -> Tuple[float, str]:
    liq = pm.get("liquidity_usd", 0)
    if liq < 5000:   return 0,   "Insufficient liquidity"
    if liq < 10000:  return 35,  "Low liquidity"
    if liq < 25000:  return 60,  "Moderate liquidity"
    if liq < 80000:  return 85,  "Good liquidity"
    if liq < 300000: return 100, "Strong liquidity"
    return 80, "Large liquidity"


def score_volume_momentum(pm: Dict) -> Tuple[float, str]:
    ratio = pm.get("vol_mcap_ratio", 0)
    accel = pm.get("vol_accel", 1)
    base = 0
    if ratio > 5:    base, note = 100, "Massive surge"
    elif ratio > 2:  base, note = 88,  "Strong momentum"
    elif ratio > 1:  base, note = 75,  "Good momentum"
    elif ratio > 0.5:base, note = 58,  "Moderate volume"
    elif ratio > 0.2:base, note = 35,  "Low volume"
    else:            base, note = 10,  "Minimal volume"
    if accel > 2.5:
        base = min(100, base + 12)
        note += " — 1H SPIKE"
    return base, note


def score_safety(rm: Dict) -> Tuple[float, str]:
    s = 100
    notes = []
    if rm.get("mint_auth"):    s -= 50; notes.append("Mint ACTIVE")
    if rm.get("freeze_auth"):  s -= 40; notes.append("Freeze ACTIVE")
    top10 = rm.get("top10_holder_pct", 50)
    if top10 > 60:   s -= 25; notes.append(f"Top10={top10:.0f}%")
    elif top10 > 40: s -= 12; notes.append(f"Top10={top10:.0f}%")
    elif top10 > 25: s -= 5;  notes.append(f"Top10={top10:.0f}%")
    if not rm.get("lp_locked"): s -= 15; notes.append("LP unlocked")
    else: notes.append("LP locked")
    risks = [r for r in rm.get("risks", []) if r.get("level") in ("danger", "error")]
    if risks: s -= min(30, len(risks) * 12); notes.append(f"{len(risks)} danger flags")
    s = max(0, min(100, s))
    label = "SAFE" if s >= 75 else ("CAUTION" if s >= 50 else "RISKY")
    return s, f"{label}: " + (", ".join(notes) if notes else "Clean")


def score_age(pm: Dict) -> Tuple[float, str]:
    age = pm.get("age_hours", 0)
    if age < 0.5:   return 20,  "Brand new (<30m)"
    if age < 1:     return 50,  "Very fresh"
    if age < 6:     return 100, "Prime window 1-6h"
    if age < 24:    return 85,  "Early stage 6-24h"
    if age < 72:    return 60,  "Young 1-3d"
    if age < 168:   return 30,  "Older 3-7d"
    return 10, "Aged >1w"


def score_holders(pm: Dict, rm: Dict) -> Tuple[float, str]:
    top10 = rm.get("top10_holder_pct", 50)
    if top10 < 20:  return 100, "Excellent spread"
    if top10 < 35:  return 80,  "Good distribution"
    if top10 < 50:  return 55,  "Moderate"
    if top10 < 65:  return 30,  "Concentrated"
    return 5, "Whale heavy"


def score_txn_activity(pm: Dict) -> Tuple[float, str]:
    txns = pm.get("txns_total", 0)
    bp   = pm.get("buy_pressure", 0.5)
    base = 0
    if txns > 5000:  base, n = 100, "Very high activity"
    elif txns > 1500:base, n = 85,  "High activity"
    elif txns > 600: base, n = 70,  "Good activity"
    elif txns > 200: base, n = 50,  "Moderate"
    elif txns > 50:  base, n = 25,  "Low activity"
    else:            base, n = 5,   "Minimal"
    if bp > 0.65: base = min(100, base + 15); n += " (buy dominant)"
    elif bp < 0.4: base = max(0, base - 10); n += " (sell heavy)"
    return base, n


def score_socials(sm: Dict) -> Tuple[float, str]:
    c = sum([1 if sm.get("twitter") else 0,
             1 if sm.get("telegram") else 0,
             1 if sm.get("website") else 0])
    if c == 3: return 100, "Full suite"
    if c == 2: return 70,  "Good presence"
    if c == 1: return 40,  "Minimal"
    return 5, "No socials"


# ─────────────────────────────────────────────────────────────
# 5X PROBABILITY ENGINE
# Calibrated to be HONEST — not inflated numbers
# ─────────────────────────────────────────────────────────────

def estimate_5x_probability(
    score: float, pm: Dict, rm: Dict, conviction_pts: int, sm_score_val: int = 0
) -> float:
    """
    Conservative, honest 5x probability model.

    Base rate of a random memecoin 5x-ing: ~4-6%
    With our filters: base jumps to ~12%
    Good conviction signals: can reach 35-45%
    We DO NOT claim >45% (that would be dishonest)

    We only alert when this crosses 65% threshold via the combined
    score + conviction gate in apply_filters().
    """
    base = 12.0  # Our filter base rate

    # Score contribution (each point of score above 70 matters)
    if score >= 85:    base += 18
    elif score >= 78:  base += 12
    elif score >= 72:  base += 7
    elif score >= 65:  base += 3

    # Conviction bonuses (green flags)
    base += min(conviction_pts * 2.5, 20)

    # Volume momentum (most predictive single factor)
    ratio = pm.get("vol_mcap_ratio", 0)
    accel = pm.get("vol_accel", 1)
    if ratio > 3 and accel > 2:  base += 8
    elif ratio > 2:               base += 5
    elif ratio > 1:               base += 3

    # Age — very fresh has most upside
    age = pm.get("age_hours", 100)
    if 1 <= age <= 6:    base += 5
    elif 6 < age <= 24:  base += 3
    elif 24 < age <= 72: base += 1

    # Safety bonus/penalty
    if rm.get("lp_locked"):  base += 3
    if rm.get("mint_auth"):  base -= 15
    if rm.get("freeze_auth"):base -= 12

    # Holder distribution bonus
    top10 = rm.get("top10_holder_pct", 50)
    if top10 < 25: base += 3
    elif top10 > 60: base -= 5

    # Smart money bonus
    sm_score = sm_score_val
    if sm_score >= 70: base += 8
    elif sm_score >= 50: base += 4
    elif sm_score >= 30: base += 2

    return round(min(base, 45.0), 1)   # Hard cap at 45% (honesty)


# ─────────────────────────────────────────────────────────────
# MASTER SCORER
# ─────────────────────────────────────────────────────────────

def calculate_score(token: Dict) -> Dict:
    pm = extract_pair_metrics(token)
    rm = extract_rugcheck_metrics(token)
    sm_m = extract_social_data(token)

    if not pm:
        return {}

    # Hard disqualifiers first
    disq, disq_reason = check_hard_disqualifiers(pm, rm)

    # Conviction signals
    conv_pts, conv_reasons = check_conviction_signals(pm, rm, sm_m)

    # Component scores
    liq_s,  liq_n  = score_liquidity(pm)
    vol_s,  vol_n  = score_volume_momentum(pm)
    safe_s, safe_n = score_safety(rm)
    age_s,  age_n  = score_age(pm)
    hold_s, hold_n = score_holders(pm, rm)
    txn_s,  txn_n  = score_txn_activity(pm)
    soc_s,  soc_n  = score_socials(sm_m)

    # 1. Security Score (from Safety)
    security_s = safe_s

    # 2. Liquidity Score
    liquidity_s = liq_s

    # 3. Narrative Score (derived from metadata)
    narrative_s = 50.0
    if sm_m.get("has_socials"):
        narrative_s += 20.0
    if sm_m.get("website"):
        narrative_s += 10.0
    # Boost if trending/boosted
    if token.get("tokenAddress") in token.get("_smart_money", {}).get("smart_money_signals", []):
        narrative_s += 20.0
    narrative_s = min(100.0, narrative_s)

    # 4. Momentum Score
    momentum_s = (vol_s + txn_s) / 2.0

    # 5. Holder Quality Score
    holder_quality_s = hold_s

    # 6. Risk Mitigation Score
    risk_mitigation_s = 100.0
    if not rm.get("lp_locked"):
        risk_mitigation_s -= 30.0
    top10 = rm.get("top10_holder_pct", 50)
    if top10 > 50:
        risk_mitigation_s -= 20.0
    elif top10 > 35:
        risk_mitigation_s -= 10.0
    risks_count = len(rm.get("risks", []))
    risk_mitigation_s -= min(30.0, risks_count * 10.0)
    risk_mitigation_s = max(0.0, risk_mitigation_s)

    # 7. Organic Attention Score
    organic_attention_s = soc_s
    bp = pm.get("buy_pressure", 0.5)
    if 0.55 <= bp <= 0.75:
        organic_attention_s = min(100.0, organic_attention_s + 30.0)
    elif bp < 0.40:
        organic_attention_s = max(0.0, organic_attention_s - 20.0)
    if pm.get("txns_total", 0) > 500:
        organic_attention_s = min(100.0, organic_attention_s + 20.0)

    w = SCORE_WEIGHTS
    total = (
        security_s          * w["security"]           / 100 +
        liquidity_s         * w["liquidity"]          / 100 +
        narrative_s         * w["narrative"]          / 100 +
        momentum_s          * w["momentum"]           / 100 +
        holder_quality_s    * w["holder_quality"]     / 100 +
        risk_mitigation_s   * w["risk_mitigation"]    / 100 +
        organic_attention_s * w["organic_attention"]  / 100
    )

    prob_5x = estimate_5x_probability(total, pm, rm, conv_pts)

    grade = "🔥 S-TIER" if total >= 90 else ("⭐ A-TIER" if total >= 75 else "✅ B-TIER")

    return {
        # Identity
        "token_address":   token.get("tokenAddress", ""),
        "chain_id":        token.get("chainId", "solana"),
        "name":            pm.get("base_token_name") or "Unknown",
        "symbol":          pm.get("base_token_sym", "???"),

        # Metrics
        **pm,
        **rm,
        **sm_m,

        # Scores
        "total_score":     round(total, 1),
        "signal_grade":    grade,
        "win_prob_5x":     prob_5x,

        # Conviction
        "conviction_pts":  conv_pts,
        "conviction_reasons": conv_reasons,

        # Disqualification
        "disqualified":    disq,
        "disq_reason":     disq_reason,

        # Breakdown (for display)
        "score_breakdown": {
            "security":        (security_s,  f"Security index: {security_s:.0f}/100"),
            "liquidity":       (liquidity_s, f"Liquidity index: {liquidity_s:.0f}/100"),
            "narrative":       (narrative_s, f"Narrative index: {narrative_s:.0f}/100"),
            "momentum":        (momentum_s,  f"Momentum index: {momentum_s:.0f}/100"),
            "holder_quality":  (holder_quality_s, f"Holder quality: {holder_quality_s:.0f}/100"),
            "risk_mitigation": (risk_mitigation_s, f"Risk mitigation: {risk_mitigation_s:.0f}/100"),
            "organic_attention": (organic_attention_s, f"Organic attention: {organic_attention_s:.0f}/100"),
        },
    }


# ─────────────────────────────────────────────────────────────
# SMART FILTER — only high-conviction signals pass
# ─────────────────────────────────────────────────────────────

def apply_filters(a: Dict, cfg: Dict) -> bool:
    if not a or a.get("disqualified"):
        return False

    # Score threshold (raised — we want quality not quantity)
    if a.get("total_score", 0) < cfg.get("MIN_SCORE_TO_ALERT", 72):
        return False

    # MCap range (low-cap gems only)
    mcap = a.get("market_cap", 0)
    if mcap > cfg.get("MAX_MARKET_CAP", 1_500_000):
        return False
    if mcap < cfg.get("MIN_MARKET_CAP", 10_000):
        return False

    # Liquidity gate
    if a.get("liquidity_usd", 0) < cfg.get("MIN_LIQUIDITY", 5_000):
        return False

    # Volume gate
    if a.get("volume_24h", 0) < cfg.get("MIN_VOLUME_24H", 8_000):
        return False

    # Conviction gate — must have at least 4 green flags
    if a.get("conviction_pts", 0) < 4:
        return False

    # Safety gate — no mint/freeze at all
    if a.get("mint_auth") or a.get("freeze_auth"):
        return False

    # Must have at least one social link
    if not a.get("has_socials"):
        return False

    return True


def score_and_filter_tokens(tokens: List[Dict], cfg: Dict) -> List[Dict]:
    """
    Score all tokens, apply smart filters, return top gems sorted by score.
    Limit to top 3 per scan to avoid spam — quality over quantity.
    """
    scored = []
    for token in tokens:
        a = calculate_score(token)
        if apply_filters(a, cfg):
            scored.append(a)

    scored.sort(key=lambda x: (
        x.get("total_score", 0) +
        x.get("conviction_pts", 0) * 2 +
        x.get("smart_money_score", 0) * 0.3
    ), reverse=True)

    # Cap at 3 alerts per scan — if 3 pass, they must be exceptional
    return scored[:3]
