import asyncio
import aiohttp

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://dexscreener.com/",
}

async def test():
    async with aiohttp.ClientSession() as session:
        # Test token profiles
        async with session.get("https://api.dexscreener.com/token-profiles/latest/v1", headers=HEADERS) as r:
            print(f"Token Profiles: {r.status}")
            if r.status == 200:
                data = await r.json()
                print(f"  Got {len(data)} profiles")
                if data:
                    t = data[0]
                    addr = t.get("tokenAddress", "N/A")
                    chain = t.get("chainId", "?")
                    print(f"  First token: {addr} on {chain}")
            else:
                text = await r.text()
                print(f"  Body: {text[:200]}")

        # Test boosted
        async with session.get("https://api.dexscreener.com/token-boosts/latest/v1", headers=HEADERS) as r:
            print(f"Boosted Tokens: {r.status}")
            if r.status == 200:
                data = await r.json()
                print(f"  Got {len(data)} boosted tokens")
                if data:
                    t = data[0]
                    print(f"  First boosted: {t.get('tokenAddress','?')} on {t.get('chainId','?')}")

        # Test pair data for a known SOL token
        sol_addr = "So11111111111111111111111111111111111111112"
        async with session.get(f"https://api.dexscreener.com/latest/dex/tokens/{sol_addr}", headers=HEADERS) as r:
            print(f"Token Pairs: {r.status}")
            if r.status == 200:
                data = await r.json()
                pairs = data.get("pairs", [])
                print(f"  Got {len(pairs)} pairs for SOL")

asyncio.run(test())
