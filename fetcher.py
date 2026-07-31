import aiohttp
import asyncio
import logging
import os
import random
from typing import Optional, Dict, List, Any
from config import ENDPOINTS, RUGCHECK_BASE

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://dexscreener.com/",
    "Origin": "https://dexscreener.com",
}

# ─────────────────────────────────────────────────────────────
# PROXY MANAGER
# ─────────────────────────────────────────────────────────────

class ProxyManager:
    def __init__(self, filepath="proxy.txt"):
        self.proxies = []
        self.current_idx = 0
        self.consecutive_failures = 0
        self.temp_disable_until = 0.0
        self.load_proxies(filepath)

    def load_proxies(self, filepath):
        if not os.path.exists(filepath):
            logger.info("Proxy file proxy.txt not found. Running in direct connection mode.")
            return
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split(":")
                    if len(parts) == 4:
                        ip, port, user, pw = parts
                        self.proxies.append(f"http://{user}:{pw}@{ip}:{port}")
                    elif len(parts) == 2:
                        ip, port = parts
                        self.proxies.append(f"http://{ip}:{port}")
            if self.proxies:
                random.shuffle(self.proxies)
                logger.info(f"Loaded {len(self.proxies)} proxies from {filepath} for rotation.")
            else:
                logger.info("Proxy file proxy.txt is empty. Running in direct connection mode.")
        except Exception as e:
            logger.error(f"Error loading proxies: {e}")

    def get_proxy(self) -> Optional[str]:
        if not self.proxies:
            return None
        import time
        if time.time() < self.temp_disable_until:
            return None
        proxy = self.proxies[self.current_idx]
        self.current_idx = (self.current_idx + 1) % len(self.proxies)
        return proxy

    def mark_bad(self, proxy: str):
        if proxy in self.proxies:
            try:
                self.proxies.remove(proxy)
                logger.warning(f"Removed dead proxy: {proxy}. Remaining active proxies: {len(self.proxies)}")
            except ValueError:
                pass

PROXY_MANAGER = ProxyManager()

# ─────────────────────────────────────────────────────────────
# LOW-LEVEL HTTP
# ─────────────────────────────────────────────────────────────

async def _get(session: aiohttp.ClientSession, url: str, params: dict = None, timeout: int = 10) -> Optional[Any]:
    """Generic async GET with error handling and automatic proxy rotation retry."""
    import time
    proxy_timeout = aiohttp.ClientTimeout(total=4, connect=3)
    max_retries = min(5, len(PROXY_MANAGER.proxies)) if PROXY_MANAGER.proxies else 1
    
    for attempt in range(max_retries):
        proxy = PROXY_MANAGER.get_proxy()
        try:
            async with session.get(
                url, 
                params=params, 
                headers=HEADERS, 
                proxy=proxy, 
                timeout=proxy_timeout
            ) as resp:
                if resp.status == 200:
                    PROXY_MANAGER.consecutive_failures = 0
                    return await resp.json()
                elif resp.status == 429:
                    logger.warning(f"Rate limited (status 429) on {url} using proxy {proxy}. Attempt {attempt+1}/{max_retries}")
                    if not proxy:
                        await asyncio.sleep(1)
                else:
                    logger.debug(f"HTTP {resp.status} from {url} using proxy {proxy}")
        except Exception as e:
            logger.debug(f"Error fetching {url} using proxy {proxy}: {e}")
            if proxy:
                PROXY_MANAGER.mark_bad(proxy)
                PROXY_MANAGER.consecutive_failures += 1
                if PROXY_MANAGER.consecutive_failures >= 5:
                    logger.warning("5 consecutive proxy failures. Disabling proxy usage for 2 minutes to prevent scanner lag.")
                    PROXY_MANAGER.temp_disable_until = time.time() + 120
            
    # Final direct connection fallback (standard timeout)
    if PROXY_MANAGER.proxies:
        try:
            logger.debug(f"Attempting final direct fallback fetch for {url}")
            async with session.get(
                url,
                params=params,
                headers=HEADERS,
                timeout=aiohttp.ClientTimeout(total=timeout)
            ) as resp:
                if resp.status == 200:
                    return await resp.json()
        except Exception as e:
            logger.debug(f"Direct fallback fetch failed for {url}: {e}")
            
    return None



# ─────────────────────────────────────────────────────────────
# DEXSCREENER FETCHERS
# ─────────────────────────────────────────────────────────────

async def fetch_latest_token_profiles(session: aiohttp.ClientSession) -> List[Dict]:
    """
    Get the freshest tokens with profile metadata (icon, socials, etc.)
    Endpoint: /token-profiles/latest/v1
    """
    data = await _get(session, ENDPOINTS["new_pairs"])
    if not data:
        return []
    # Returns a list directly
    return data if isinstance(data, list) else []


async def fetch_latest_boosted(session: aiohttp.ClientSession) -> List[Dict]:
    """
    Get tokens that currently have active boosts (paid promotion = teams are invested).
    Endpoint: /token-boosts/latest/v1
    """
    data = await _get(session, ENDPOINTS["boosted_tokens"])
    if not data:
        return []
    return data if isinstance(data, list) else []


async def fetch_top_boosted(session: aiohttp.ClientSession) -> List[Dict]:
    """
    Get the top boosted tokens overall.
    Endpoint: /token-boosts/top/v1
    """
    data = await _get(session, ENDPOINTS["top_boosted"])
    if not data:
        return []
    return data if isinstance(data, list) else []


async def fetch_token_pairs(session: aiohttp.ClientSession, token_address: str, chain: str = "solana") -> List[Dict]:
    """
    Fetch all trading pairs for a given token address.
    Returns a list of pair dicts with price, volume, liquidity, etc.
    """
    url = f"{ENDPOINTS['token_pairs']}/{token_address}"
    data = await _get(session, url)
    if not data:
        return []
    pairs = data.get("pairs") or []
    # Filter to the requested chain
    return [p for p in pairs if p.get("chainId", "").lower() == chain.lower()]


async def search_new_pairs(session: aiohttp.ClientSession, chain: str = "solana") -> List[Dict]:
    """
    Search DexScreener for new/trending pairs on the target chain.
    We query by chain name to find actively traded tokens.
    """
    data = await _get(session, ENDPOINTS["search_pairs"], params={"q": chain})
    if not data:
        return []
    return data.get("pairs") or []


# ─────────────────────────────────────────────────────────────
# RUGCHECK FETCHER
# ─────────────────────────────────────────────────────────────

async def fetch_rugcheck_report(session: aiohttp.ClientSession, token_address: str) -> Optional[Dict]:
    """
    Fetch a rug-pull risk summary from rugcheck.xyz for a Solana token.
    Returns: { "score": int, "risks": [...], "topHolders": [...], ... }
    
    Note: RugCheck only works well for Solana tokens.
    """
    url = ENDPOINTS["rugcheck_report"].format(address=token_address)
    return await _get(session, url, timeout=15)


# ─────────────────────────────────────────────────────────────
# BATCH COLLECTOR
# ─────────────────────────────────────────────────────────────

async def collect_candidate_tokens(chains: List[str]) -> List[Dict]:
    """
    Master collector that pulls from all sources and merges unique tokens.
    Returns a list of raw token dicts with address, chain, name, icon, socials, etc.
    """
    seen_addresses = set()
    candidates = []

    async with aiohttp.ClientSession() as session:
        tasks = [
            fetch_latest_token_profiles(session),
            fetch_latest_boosted(session),
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for result in results:
            if isinstance(result, Exception) or not result:
                continue
            for token in result:
                addr = token.get("tokenAddress", "")
                chain = token.get("chainId", "").lower()
                if not addr or addr in seen_addresses:
                    continue
                if chains and chain not in [c.lower() for c in chains]:
                    continue
                seen_addresses.add(addr)
                candidates.append(token)

        # Also pull raw pairs for enrichment
        logger.info(f"📡 Collected {len(candidates)} unique token profiles")

    return candidates


async def enrich_with_pair_data(tokens: List[Dict], chains: List[str]) -> List[Dict]:
    """
    For each candidate token, fetch live pair data (price, vol, liquidity, etc.)
    and merge it back into the token dict.
    """
    enriched = []
    async with aiohttp.ClientSession() as session:
        for token in tokens:
            addr = token.get("tokenAddress", "")
            chain = token.get("chainId", "solana").lower()
            if not addr:
                continue

            pairs = await fetch_token_pairs(session, addr, chain)
            if not pairs:
                continue

            # Pick the pair with the highest liquidity as the "primary" pair
            primary = max(pairs, key=lambda p: float(p.get("liquidity", {}).get("usd", 0) or 0))
            token["_pair"] = primary
            token["_all_pairs"] = pairs
            enriched.append(token)

            await asyncio.sleep(0.3)  # Respect rate limits

    logger.info(f"✅ Enriched {len(enriched)} tokens with live pair data")
    return enriched


async def enrich_with_rugcheck(tokens: List[Dict]) -> List[Dict]:
    """
    For each solana token, fetch a rug-check safety report.
    Non-Solana tokens get a placeholder score.
    """
    async with aiohttp.ClientSession() as session:
        for token in tokens:
            chain = token.get("chainId", "solana").lower()
            addr = token.get("tokenAddress", "")
            if chain == "solana" and addr:
                report = await fetch_rugcheck_report(session, addr)
                token["_rugcheck"] = report or {}
                await asyncio.sleep(0.4)
            else:
                token["_rugcheck"] = {}
    return tokens
