"""
MEMECOIN ALPHA SCANNER - Telegram Notifier v3
Image attached to caption. Compact, professional signal cards.
"""

import asyncio
import logging
from io import BytesIO
from typing import Dict

import aiohttp
from PIL import Image
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.error import TelegramError

from config import EXPLORERS, DEXSCREENER_TOKEN_URL
from fetcher import PROXY_MANAGER

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────
# FORMATTERS
# ─────────────────────────────────────────────────────────────

def _usd(v: float) -> str:
    if v >= 1_000_000:  return f"${v/1_000_000:.2f}M"
    if v >= 1_000:      return f"${v/1_000:.1f}K"
    return f"${v:.2f}"

def _pct(v: float) -> str:
    arrow = "▲" if v >= 0 else "▼"
    return f"{arrow}{abs(v):.1f}%"

def _age(h: float) -> str:
    if h < 1:   return f"{h*60:.0f}m"
    if h < 24:  return f"{h:.0f}h"
    return f"{h/24:.0f}d"


# ─────────────────────────────────────────────────────────────
# COMPACT ALERT CARD (fits in 1024-char Telegram photo caption)
# ─────────────────────────────────────────────────────────────

def build_alert_caption(a: Dict) -> str:
    """
    Build a compact signal card that fits within Telegram's
    1024-character photo caption limit. Image + text = 1 message.
    """
    sym    = a.get("symbol", "???")
    name   = a.get("name", sym)[:20]
    score  = a.get("total_score", 0)
    prob   = a.get("win_prob_5x", 0)
    addr   = a.get("token_address", "")
    age_h  = a.get("age_hours", 0)

    price  = a.get("price_usd", 0)
    mcap   = a.get("market_cap", 0)
    liq    = a.get("liquidity_usd", 0)
    vol24  = a.get("volume_24h", 0)
    pc1h   = a.get("price_change_1h", 0)
    pc24h  = a.get("price_change_24h", 0)

    buys   = a.get("txns_buys", 0)
    sells  = a.get("txns_sells", 0)
    bp     = buys / max(buys + sells, 1) * 100

    m_auth = a.get("mint_auth", False)
    f_auth = a.get("freeze_auth", False)
    lp_ok  = a.get("lp_locked", False)
    top10  = a.get("top10_holder_pct", 0)

    # Smart money indicator
    sm_score = a.get("smart_money_score", 0)
    sm_icon  = "🐋" if sm_score >= 70 else ("🔵" if sm_score >= 40 else "")

    # Grade
    grade = "🔥 S-TIER" if score >= 80 else "⭐ A-TIER"

    # Price display
    if price < 0.0001:   pstr = f"${price:.8f}"
    elif price < 1:      pstr = f"${price:.6f}"
    else:                pstr = f"${price:.4f}"

    # Safety icons
    safe = ("✅" if not m_auth else "❌") + ("✅" if not f_auth else "❌") + ("🔒" if lp_ok else "🔓")

    caption = (
        f"{grade} {sm_icon}\n"
        f"\n"
        f"🪙 <b>${sym}</b>  ·  {name}\n"
        f"◎ Solana  ·  {_age(age_h)} old\n"
        f"\n"
        f"💰 MCap  <b>{_usd(mcap)}</b>\n"
        f"💧 Liq  <b>{_usd(liq)}</b>  ·  Vol  <b>{_usd(vol24)}</b>\n"
        f"💵 Price  <code>{pstr}</code>\n"
        f"📈 1H {_pct(pc1h)}  ·  24H {_pct(pc24h)}\n"
        f"\n"
        f"🔄 Buys {buys:,.0f} · Sells {sells:,.0f} · <b>{bp:.0f}% buy</b>\n"
        f"🛡 {safe}  Top10 {top10:.0f}%\n"
        f"\n"
        f"🧠 Score <b>{score:.0f}/100</b>  ·  5x Prob <b>{prob}%</b>\n"
        f"\n"
        f"<code>{addr}</code>\n"
        f"\n"
        f"<i>DYOR · Not financial advice</i>"
    )

    return caption


# ─────────────────────────────────────────────────────────────
# INLINE KEYBOARD BUTTONS
# ─────────────────────────────────────────────────────────────

def build_keyboard(a: Dict):
    addr  = a.get("token_address", "")
    chain = a.get("chain_id", "solana")
    if not addr:
        return None

    dex_url   = DEXSCREENER_TOKEN_URL.format(chain, addr)
    axiom_url = f"https://axiom.trade/t/{addr}/@alpha"
    rug_url   = f"https://rugcheck.xyz/tokens/{addr}"
    scan_url  = EXPLORERS.get(chain, "").format(addr)

    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⚡ Buy on Axiom", url=axiom_url),
            InlineKeyboardButton("📊 Chart", url=dex_url),
        ],
        [
            InlineKeyboardButton("🛡 Safety", url=rug_url),
            InlineKeyboardButton("🔍 Explorer", url=scan_url),
        ],
    ])


# ─────────────────────────────────────────────────────────────
# STARTUP / HEARTBEAT
# ─────────────────────────────────────────────────────────────

def build_startup_message() -> str:
    return (
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🤖  <b>ALPHA SCANNER — LIVE</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "◎ Solana · MCap $10K–$1.5M\n"
        "🔒 Safety checks active\n"
        "🐋 Smart money tracking\n"
        "🎯 Min score: 72/100\n"
        "🕐 Scan: every 2 min\n\n"
        "<i>Only high-conviction signals.\n"
        "Quality over quantity.</i>\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )


def build_heartbeat_message(scans: int, alerts: int, checked: int) -> str:
    return (
        f"💓 <b>STATUS</b>\n\n"
        f"✅ Running · {scans} scans\n"
        f"🚨 {alerts} signals sent\n"
        f"🔍 {checked} tokens analyzed\n\n"
        f"<i>Hunting...</i>"
    )


# ─────────────────────────────────────────────────────────────
# IMAGE PROCESSOR
# ─────────────────────────────────────────────────────────────

async def download_and_resize_image(url: str, size: int = 512) -> BytesIO | None:
    """
    Download token image and resize it to a clean square for Telegram.
    Makes the image look professional and consistent across all alerts.
    """
    if not url or not (url.startswith("http://") or url.startswith("https://")):
        return None
    try:
        proxy = PROXY_MANAGER.get_proxy()
        async with aiohttp.ClientSession() as session:
            async with session.get(url, proxy=proxy, timeout=aiohttp.ClientTimeout(total=8)) as resp:
                if resp.status != 200:
                    return None
                img_bytes = await resp.read()

        bio_in = BytesIO(img_bytes)
        img = Image.open(bio_in)

        # Convert to RGB if needed (handles PNG transparency)
        if img.mode in ("RGBA", "P"):
            bg = Image.new("RGB", img.size, (15, 15, 20))  # Dark background
            if img.mode == "P":
                img = img.convert("RGBA")
            bg.paste(img, mask=img.split()[3])
            img = bg

        # Resize to consistent square
        img = img.resize((size, size), Image.LANCZOS)

        bio_out = BytesIO()
        img.save(bio_out, format="PNG", quality=95)
        bio_out.seek(0)
        bio_out.name = "token.png"
        return bio_out

    except Exception as e:
        logger.warning(f"Image processing failed: {e}")
        return None


# ─────────────────────────────────────────────────────────────
# NOTIFIER CLASS
# ─────────────────────────────────────────────────────────────

class TelegramNotifier:
    def __init__(self, token: str, chat_id: str):
        self.bot     = Bot(token=token)
        self.chat_id = chat_id

    async def send_text(self, text: str, keyboard=None) -> bool:
        try:
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=text,
                parse_mode=ParseMode.HTML,
                reply_markup=keyboard,
                disable_web_page_preview=True,
            )
            return True
        except TelegramError as e:
            logger.error(f"Telegram error: {e}")
            return False

    async def send_alert(self, analysis: Dict) -> bool:
        """
        Send ONE message: image + caption + buttons.
        Image is attached to the text (Telegram photo with caption).
        If no image available, falls back to text-only.
        """
        caption  = build_alert_caption(analysis)
        keyboard = build_keyboard(analysis)
        icon_url = analysis.get("icon_url", "")

        # Try to send as photo + caption (single message)
        photo_bio = await download_and_resize_image(icon_url, size=512)

        if photo_bio:
            try:
                await self.bot.send_photo(
                    chat_id=self.chat_id,
                    photo=photo_bio,
                    caption=caption,
                    parse_mode=ParseMode.HTML,
                    reply_markup=keyboard,
                )
                return True
            except TelegramError as e:
                logger.warning(f"Photo send failed ({e}), falling back to text")

        # Fallback: text-only
        return await self.send_text(caption, keyboard)

    async def send_startup(self):
        await self.send_text(build_startup_message())

    async def send_heartbeat(self, scans: int, alerts: int, checked: int):
        await self.send_text(build_heartbeat_message(scans, alerts, checked))
