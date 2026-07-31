"""
MEMECOIN ALPHA SCANNER - Main Bot Runner
Run: py bot.py
"""

import asyncio
import logging
import os
import sys
import time
from datetime import datetime, timezone
from typing import Set

# Fix Windows console Unicode
if sys.platform == "win32":
    import ctypes
    ctypes.windll.kernel32.SetConsoleOutputCP(65001)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv
from colorama import init as colorama_init, Fore, Style, Back

# ─────────────────────────────────────────────
# Local modules
# ─────────────────────────────────────────────
from fetcher  import collect_candidate_tokens, enrich_with_pair_data, enrich_with_rugcheck, fetch_latest_boosted
from scorer   import score_and_filter_tokens
from notifier import TelegramNotifier
from smart_money import enrich_with_smart_money

# ─────────────────────────────────────────────
# Setup
# ─────────────────────────────────────────────
colorama_init(autoreset=True)
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-8s │ %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("bot.log", encoding="utf-8"),
    ]
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# LOAD CONFIG FROM .env
# ─────────────────────────────────────────────
def load_config() -> dict:
    return {
        "TELEGRAM_BOT_TOKEN":    os.getenv("TELEGRAM_BOT_TOKEN"),
        "TELEGRAM_CHAT_ID":      os.getenv("TELEGRAM_CHAT_ID"),
        "SCAN_INTERVAL_MINUTES": int(os.getenv("SCAN_INTERVAL_MINUTES", "5")),
        "MIN_MARKET_CAP":        float(os.getenv("MIN_MARKET_CAP", "10000")),
        "MAX_MARKET_CAP":        float(os.getenv("MAX_MARKET_CAP", "2000000")),
        "MIN_LIQUIDITY":         float(os.getenv("MIN_LIQUIDITY", "5000")),
        "MIN_VOLUME_24H":        float(os.getenv("MIN_VOLUME_24H", "10000")),
        "MIN_SCORE_TO_ALERT":    float(os.getenv("MIN_SCORE_TO_ALERT", "65")),
        "CHAINS":                [c.strip() for c in os.getenv("CHAINS", "solana").split(",")],
        "TARGET_MULTIPLIER":     float(os.getenv("TARGET_MULTIPLIER", "5")),
    }


# ─────────────────────────────────────────────
# CONSOLE BANNER
# ─────────────────────────────────────────────
BANNER = f"""
{Fore.CYAN}{'═'*60}
{Fore.YELLOW}  🚀  MEMECOIN ALPHA SCANNER  🚀
{Fore.GREEN}  Automated 5x+ Memecoin Discovery Bot
{Fore.CYAN}{'═'*60}
{Fore.WHITE}  📡  Data:     DexScreener + RugCheck APIs
  🔒  Safety:   Mint/Freeze/LP/Holder checks
  📊  Scoring:  7-factor weighted analysis
  📱  Alerts:   Telegram with chart buttons
  🎯  Target:   5x minimum return signals
{Fore.CYAN}{'═'*60}{Style.RESET_ALL}
"""


def print_scan_header(scan_num: int, chains: list):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"\n{Fore.CYAN}{'─'*60}")
    print(f"{Fore.YELLOW}  🔍 SCAN #{scan_num}  │  {ts}  │  Chains: {', '.join(chains).upper()}")
    print(f"{Fore.CYAN}{'─'*60}{Style.RESET_ALL}")


def print_token_result(analysis: dict, alerted: bool):
    sym   = analysis.get("symbol", "???")
    score = analysis.get("total_score", 0)
    prob  = analysis.get("win_prob_5x", 0)
    mcap  = analysis.get("market_cap", 0)
    grade = analysis.get("signal_grade", "")

    if alerted:
        print(f"  {Fore.GREEN}🚨 ALERT  │ ${sym:<10} Score: {score:>5.1f}/100 │ 5x prob: {prob}% │ MCap: ${mcap:,.0f}")
        print(f"  {Fore.YELLOW}          └─ {grade}{Style.RESET_ALL}")
    else:
        print(f"  {Fore.WHITE}   skip   │ ${sym:<10} Score: {score:>5.1f}/100 │ {grade}{Style.RESET_ALL}")


# ─────────────────────────────────────────────
# CORE SCAN LOOP
# ─────────────────────────────────────────────

class AlphaScanner:
    def __init__(self, config: dict):
        self.config       = config
        self.notifier     = TelegramNotifier(
            token=config["TELEGRAM_BOT_TOKEN"],
            chat_id=config["TELEGRAM_CHAT_ID"],
        )
        self.alerted_addrs: Set[str] = set()  # Prevent duplicate alerts
        self.scan_count   = 0
        self.alerts_sent  = 0
        self.total_tokens_checked = 0
        self.alerted_count_at_clear = 0  # Track when to re-scan old coins

    async def run_scan(self):
        """Execute one full scan cycle."""
        self.scan_count += 1
        chains = self.config["CHAINS"]
        print_scan_header(self.scan_count, chains)

        # 1. Collect token profiles from DexScreener
        logger.info("📡 Fetching token profiles...")
        raw_tokens = await collect_candidate_tokens(chains)
        logger.info(f"   Found {len(raw_tokens)} raw profiles")

        if not raw_tokens:
            logger.warning("   No profiles found. API may be rate-limited. Waiting...")
            return

        # 2. Enrich with live pair data
        logger.info("📊 Enriching with pair data...")
        enriched = await enrich_with_pair_data(raw_tokens, chains)
        logger.info(f"   Enriched {len(enriched)} tokens with pair data")

        if not enriched:
            logger.warning("   No pair data found.")
            return

        # 3. Run RugCheck on top candidates (limit to 25 for thorough coverage)
        top_candidates = enriched[:25]
        logger.info(f"🔒 Running RugCheck on {len(top_candidates)} candidates...")
        safe_tokens = await enrich_with_rugcheck(top_candidates)

        # 3.5 Smart money analysis
        import aiohttp
        async with aiohttp.ClientSession() as session:
            from fetcher import fetch_latest_boosted
            boosted = await fetch_latest_boosted(session)
        logger.info(f"🐋 Smart money analysis...")
        safe_tokens = enrich_with_smart_money(safe_tokens, boosted)

        # 4. Score and filter
        logger.info("🧠 Scoring tokens...")
        passed = score_and_filter_tokens(safe_tokens, self.config)
        self.total_tokens_checked += len(safe_tokens)

        logger.info(f"   {len(passed)}/{len(safe_tokens)} passed filters")
        print(f"  {Fore.CYAN}📊 Results: {len(passed)} gems found from {len(safe_tokens)} analyzed{Style.RESET_ALL}")

        # 5. Send alerts for new tokens
        new_alerts = 0
        for analysis in passed:
            addr = analysis.get("token_address", "")
            if not addr or addr in self.alerted_addrs:
                logger.debug(f"   Skipping {analysis.get('symbol')} (already alerted)")
                continue

            self.alerted_addrs.add(addr)
            print_token_result(analysis, alerted=True)

            logger.info(f"   🚨 Sending alert for ${analysis.get('symbol')} (score: {analysis.get('total_score')})")
            success = await self.notifier.send_alert(analysis)
            if success:
                self.alerts_sent += 1
                new_alerts += 1
                await asyncio.sleep(1.5)  # Don't flood Telegram
            else:
                logger.error(f"   Failed to send alert for {analysis.get('symbol')}")

        if new_alerts == 0 and passed:
            logger.info("   All gems already alerted — no new notifications")
        elif new_alerts == 0:
            logger.info("   No qualifying tokens found this scan — waiting for conviction")

        # Clear alerted set every 200 scans so coins that dip and recover get re-evaluated
        if len(self.alerted_addrs) > 200:
            self.alerted_addrs.clear()
            logger.info("   Cleared alert cache — re-evaluating all tokens")

        # Send heartbeat every 30 scans (~1 hour at 2-min interval)
        if self.scan_count % 30 == 0:
            await self.notifier.send_heartbeat(
                self.scan_count,
                self.alerts_sent,
                self.total_tokens_checked,
            )

    async def run(self):
        """Main loop: scan every N minutes."""
        logger.info("🚀 Alpha Scanner starting...")
        await self.notifier.send_startup()
        logger.info("✅ Startup message sent to Telegram")

        interval = self.config["SCAN_INTERVAL_MINUTES"] * 60

        while True:
            try:
                await self.run_scan()
            except Exception as e:
                logger.error(f"❌ Scan error: {e}", exc_info=True)
                try:
                    await self.notifier.send_text(f"⚠️ Scan error: <code>{e}</code>")
                except Exception:
                    pass

            logger.info(f"⏳ Next scan in {self.config['SCAN_INTERVAL_MINUTES']} minutes...")
            print(f"  {Fore.CYAN}⏳ Sleeping {self.config['SCAN_INTERVAL_MINUTES']} minutes until next scan...{Style.RESET_ALL}")
            await asyncio.sleep(interval)


# ─────────────────────────────────────────────
# ENTRYPOINT
# ─────────────────────────────────────────────

async def main():
    print(BANNER)
    config = load_config()

    # Validate required settings
    if not config["TELEGRAM_BOT_TOKEN"]:
        logger.error("❌ TELEGRAM_BOT_TOKEN is missing in .env")
        sys.exit(1)
    if not config["TELEGRAM_CHAT_ID"]:
        logger.error("❌ TELEGRAM_CHAT_ID is missing in .env")
        sys.exit(1)

    logger.info(f"🔧 Config loaded:")
    logger.info(f"   Chains:         {config['CHAINS']}")
    logger.info(f"   MCap range:     ${config['MIN_MARKET_CAP']:,.0f} – ${config['MAX_MARKET_CAP']:,.0f}")
    logger.info(f"   Min Liquidity:  ${config['MIN_LIQUIDITY']:,.0f}")
    logger.info(f"   Min Volume 24H: ${config['MIN_VOLUME_24H']:,.0f}")
    logger.info(f"   Min Score:      {config['MIN_SCORE_TO_ALERT']}/100")
    logger.info(f"   Scan Interval:  {config['SCAN_INTERVAL_MINUTES']} min")

    scanner = AlphaScanner(config)
    await scanner.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}👋 Bot stopped by user.{Style.RESET_ALL}")
        logger.info("Bot stopped by user (KeyboardInterrupt)")
