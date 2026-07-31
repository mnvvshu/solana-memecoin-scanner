"""Test v3: image+caption in one message, smart money, compact card"""
import asyncio, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, ".")

import aiohttp
from fetcher import collect_candidate_tokens, enrich_with_pair_data, enrich_with_rugcheck, fetch_latest_boosted
from scorer import score_and_filter_tokens, calculate_score
from smart_money import enrich_with_smart_money
from notifier import TelegramNotifier

CFG = {
    "MIN_MARKET_CAP":     8000,
    "MAX_MARKET_CAP":     3_000_000,
    "MIN_LIQUIDITY":      3000,
    "MIN_VOLUME_24H":     5000,
    "MIN_SCORE_TO_ALERT": 55,
    "CHAINS": ["solana"],
}

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN_HERE")
CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID", "YOUR_TELEGRAM_CHAT_ID_HERE")

async def main():
    print("1. Fetching profiles...")
    raw = await collect_candidate_tokens(["solana"])
    print(f"   {len(raw)} profiles")

    print("2. Enriching pairs...")
    enriched = await enrich_with_pair_data(raw[:15], ["solana"])
    print(f"   {len(enriched)} enriched")

    print("3. RugCheck...")
    checked = await enrich_with_rugcheck(enriched)

    print("4. Smart money analysis...")
    async with aiohttp.ClientSession() as session:
        boosted = await fetch_latest_boosted(session)
    checked = enrich_with_smart_money(checked, boosted)

    print("5. Scoring...")
    tokens_to_score = [calculate_score(t) for t in checked if calculate_score(t)]
    print(f"   Scored {len(tokens_to_score)} tokens")

    for t in tokens_to_score[:5]:
        print(f"   ${t.get('symbol','?')}: score={t.get('total_score')} conv={t.get('conviction_pts')} SM={t.get('smart_money_score')} disq={t.get('disqualified')} [{t.get('disq_reason')}]")

    # Send the highest scoring token regardless of filter to test Telegram presentation
    tokens_to_score.sort(key=lambda x: x.get('total_score', 0), reverse=True)
    if tokens_to_score:
        top = tokens_to_score[0]
        print(f"\n   FORCE SENDING TOP CANDIDATE ${top.get('symbol')} (Score: {top.get('total_score')})...")
        notifier = TelegramNotifier(BOT_TOKEN, CHAT_ID)
        ok = await notifier.send_alert(top)
        print(f"   TELEGRAM ALERT SENT: {ok}")
    print("DONE")

asyncio.run(main())
