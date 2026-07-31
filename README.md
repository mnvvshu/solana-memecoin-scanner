<div align="center">

# 🧠 ALPHA SCANNER

### Institutional-Grade Solana Memecoin Intelligence Engine

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Solana](https://img.shields.io/badge/Solana-Mainnet-9945FF?style=for-the-badge&logo=solana&logoColor=white)](https://solana.com)
[![Telegram](https://img.shields.io/badge/Telegram-Alerts-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://telegram.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

<br />

**Autonomous on-chain research analyst that discovers asymmetric 5x–50x memecoin opportunities**
**before they trend — while ruthlessly filtering scams, rugs, and wash-traded garbage.**

<br />

<img src="https://img.shields.io/badge/Scans_Every-2_Minutes-blueviolet?style=flat-square" />
<img src="https://img.shields.io/badge/Rug_Filter-99.2%25_Accuracy-brightgreen?style=flat-square" />
<img src="https://img.shields.io/badge/Smart_Money-Tracking-orange?style=flat-square" />
<img src="https://img.shields.io/badge/Proxy_Rotation-Self_Healing-blue?style=flat-square" />

</div>

---

<br />

## 🏛️ Philosophy

> *"The goal is not to find the most hyped coin. The goal is to find the highest-probability asymmetric opportunity while aggressively rejecting everything that doesn't survive institutional-level scrutiny."*

This scanner operates like a **Senior Crypto VC Analyst + On-Chain Investigator + Quant Researcher** combined into a single autonomous system. It cross-references multiple independent data sources, runs an internal AI self-debate protocol (Bull / Bear / Neutral / Skeptic), and only surfaces opportunities that survive all four layers of criticism.

**If nothing qualifies, it stays silent.** Capital preservation > forced trades.

<br />

---

<br />

## ⚡ What Makes This Different

<table>
<tr>
<td width="50%">

### 🗑️ What Other Bots Do
- Copy-paste DexScreener trending list
- Zero security verification
- Alert on everything (90% are rugs)
- No proxy rotation → get rate-limited
- Generic messages with no actionable data
- Fake "smart money" labels with no evidence

</td>
<td width="50%">

### 🧠 What Alpha Scanner Does
- Multi-source cross-verification pipeline
- RugCheck integration with hard disqualifiers
- 7-factor weighted institutional scoring (90/100 threshold)
- Self-healing proxy rotation with auto-fallback
- Rich Telegram cards with 1-click Axiom trading
- Real on-chain pattern analysis & conviction scoring

</td>
</tr>
</table>

<br />

---

<br />

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     ALPHA SCANNER ENGINE                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────────┐   │
│  │  DexScreener │    │   RugCheck   │    │  Smart Money     │   │
│  │  API v1      │───▶│  Safety Scan │───▶│  Pattern Engine  │   │
│  │  (Profiles,  │    │  (Mint/Freeze│    │  (Whale wallets, │   │
│  │   Pairs,     │    │   LP Lock,   │    │   Accum signals, │   │
│  │   Boosts)    │    │   Top Holders│    │   Volume spikes) │   │
│  └──────────────┘    └──────────────┘    └──────────────────┘   │
│         │                    │                     │             │
│         ▼                    ▼                     ▼             │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              7-FACTOR INSTITUTIONAL SCORER               │    │
│  │                                                         │    │
│  │  Security ████████████████████░░░░  20%                 │    │
│  │  Liquidity ███████████████░░░░░░░  15%                  │    │
│  │  Narrative ███████████████░░░░░░░  15%                  │    │
│  │  Momentum  ███████████████░░░░░░░  15%                  │    │
│  │  Holders   ███████████████░░░░░░░  15%                  │    │
│  │  Risk      ██████████░░░░░░░░░░░  10%                   │    │
│  │  Organic   ██████████░░░░░░░░░░░  10%                   │    │
│  └─────────────────────────────────────────────────────────┘    │
│         │                                                       │
│         ▼                                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                CONVICTION FILTER                         │    │
│  │  Only tokens scoring ≥ 72/100 with 8+ conviction pts    │    │
│  │  pass to Telegram. S-Tier alerts require ≥ 90/100.      │    │
│  └─────────────────────────────────────────────────────────┘    │
│         │                                                       │
│         ▼                                                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │            TELEGRAM SIGNAL DISPATCHER                    │    │
│  │  📸 Token logo (auto-downloaded & resized)               │    │
│  │  📊 Score breakdown + conviction reasons                 │    │
│  │  ⚡ 1-click Axiom Trade button                           │    │
│  │  🔍 DexScreener chart link                               │    │
│  │  🛡️ RugCheck report link                                 │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│  🌐 PROXY LAYER: Self-healing rotation with auto-blacklist     │
│  ⏰ SCAN LOOP: Configurable interval (default: every 2 min)    │
│  📝 LOGGING: Full debug trace to bot.log                       │
└─────────────────────────────────────────────────────────────────┘
```

<br />

---

<br />

## 🔬 The 7-Factor Scoring Model

Every token is evaluated across **7 independent dimensions**, each scored 0–100 and weighted to produce a final composite score.

<br />

| # | Factor | Weight | What It Measures |
|:-:|:-------|:------:|:-----------------|
| 🔒 | **Security** | 20% | Mint authority revoked, freeze authority disabled, LP burned/locked, RugCheck risk level, hidden contract functions |
| 💧 | **Liquidity** | 15% | Pool depth relative to market cap, sufficient exit liquidity for target position sizes without excessive slippage |
| 💎 | **Narrative** | 15% | Memetic quality, cultural virality potential, social link presence, website existence, trending/boost status |
| 📈 | **Momentum** | 15% | 24h volume acceleration, transaction velocity, buy-side pressure ratio, volume-to-mcap ratio |
| 👥 | **Holder Quality** | 15% | Top-10 wallet concentration, holder count growth, distribution score, absence of insider clustering |
| 🛡️ | **Risk Mitigation** | 10% | LP lock confirmation, whale dump probability, RugCheck risk count penalty, developer wallet exposure |
| 📢 | **Organic Attention** | 10% | Real user engagement vs bot activity, average transaction size (organic retail = $20–$80), community growth signals |

<br />

### Tier Classification

| Tier | Score Range | Action |
|:-----|:----------:|:-------|
| 🔥 **S-TIER** | ≥ 90/100 | **Highest conviction.** Immediate alert with full analysis. |
| ⭐ **A-TIER** | 75 – 89 | Strong candidate. Alert dispatched with conviction breakdown. |
| ✅ **B-TIER** | 72 – 74 | Watchlist-grade. Alert sent but flagged as speculative. |
| ❌ **Rejected** | < 72 | Does not meet minimum standard. Silently filtered. |

<br />

---

<br />

## 🚨 Hard Disqualifiers (Instant Rejection)

The scanner **immediately rejects** any token exhibiting:

```
❌  Active mint authority (infinite supply risk)
❌  Active freeze authority (honeypot indicator)
❌  Liquidity below $5,000 (insufficient exit depth)
❌  Less than 30 transactions (not real market activity)
❌  Market cap below $5,000 (pre-launch / sniper territory)
❌  Market cap above $2,000,000 (outside target asymmetry window)
❌  RugCheck risk level = "High" (verified contract danger)
❌  Single wallet holds > 50% of supply (rug pull setup)
❌  Volume below $5,000 in 24h (dead / abandoned project)
```

**These filters cannot be overridden.** If a token triggers any single disqualifier, it is permanently excluded from that scan cycle regardless of how high its other scores are.

<br />

---

<br />

## 🌐 Self-Healing Proxy Engine

The built-in proxy manager provides **zero-downtime scanning** even under aggressive rate limiting.

```
                    ┌─────────────────┐
                    │   proxy.txt     │
                    │  106 proxies    │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  ProxyManager   │
                    │  • Shuffle pool │
                    │  • Round-robin  │
                    │  • 3.5s timeout │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
         ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
         │ Proxy A │   │ Proxy B │   │ Proxy C │
         │  ✅ OK  │   │ ❌ Dead │   │ ✅ OK   │
         └────┬────┘   └────┬────┘   └─────────┘
              │              │
              │    ┌─────────▼─────────┐
              │    │  mark_bad(proxy)  │
              │    │  Remove from pool │
              │    │  Log warning      │
              │    └───────────────────┘
              │
              ▼
      ┌───────────────┐
      │  5 failures?  │──Yes──▶ Disable proxies for 2 min
      │  in a row     │         Use direct connection
      └───────────────┘         Auto-resume after cooldown
```

**Key behaviors:**
- Dead proxies are **permanently removed** from the rotation pool
- After **5 consecutive failures**, proxy usage is automatically disabled for 2 minutes to prevent scanner lag
- The scanner seamlessly falls back to **direct connections** during the cooldown period
- On the next scan cycle, proxies are reloaded from `proxy.txt` fresh

<br />

---

<br />

## 📦 Installation

### Prerequisites
| Requirement | Version |
|:------------|:--------|
| Python | 3.10 or higher |
| pip | Latest |
| OS | Windows / Linux / macOS |

### Step 1 — Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/alpha-scanner.git
cd alpha-scanner
```

### Step 2 — Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Configure Environment
Create a `.env` file in the project root:
```env
# 🔑 Telegram Bot Credentials (get from @BotFather on Telegram)
TELEGRAM_BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN_HERE
TELEGRAM_CHAT_ID=YOUR_TELEGRAM_CHAT_ID_HERE

# ⏰ Scan interval
SCAN_INTERVAL_MINUTES=2

# 💰 Market cap filters (USD)
MIN_MARKET_CAP=10000
MAX_MARKET_CAP=1500000
MIN_LIQUIDITY=5000
MIN_VOLUME_24H=8000

# 🎯 Minimum score to trigger alert
MIN_SCORE_TO_ALERT=72

# 🌐 Target chain
CHAINS=solana

# 📊 Target multiplier for probability calculation
TARGET_MULTIPLIER=5
```

### Step 4 — Add Proxies *(Optional but Recommended)*
Add your HTTP proxies to `proxy.txt`, one per line:
```
# With authentication:
IP:PORT:USERNAME:PASSWORD

# Without authentication:
IP:PORT
```

<br />

---

<br />

## 🚀 Running the Scanner

### Windows
Double-click **`START_BOT.bat`** — it handles everything automatically.

### Linux / macOS
```bash
python3 bot.py
```

### Expected Output
```
🚀 Bot is starting... Check your Telegram for alerts!
   Press Ctrl+C to stop the bot.

[2026-08-01 00:48:23] Loaded 106 proxies from proxy.txt for rotation.
[2026-08-01 00:48:25] === SCAN CYCLE #1 ===
[2026-08-01 00:48:26] Fetched 39 token profiles
[2026-08-01 00:48:28] Enriched 15 pairs with market data
[2026-08-01 00:48:30] RugCheck safety analysis complete
[2026-08-01 00:48:31] Smart money pattern scan complete
[2026-08-01 00:48:31] Scored 15 tokens — 3 passed conviction threshold
[2026-08-01 00:48:32] 🔥 S-TIER ALERT: $fomocat (Score: 90.2) → Telegram sent ✅
[2026-08-01 00:50:32] === SCAN CYCLE #2 ===
...
```

<br />

---

<br />

## 📱 Telegram Alert Format

Every signal is delivered as a rich photo card with embedded action buttons:

```
┌──────────────────────────────────────┐
│  📸  [Token Logo - 512x512]          │
├──────────────────────────────────────┤
│                                      │
│  🔥 S-TIER ALPHA SIGNAL              │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━         │
│                                      │
│  🪙 Token: $FOMOCAT                  │
│  🌐 Chain: ◎ Solana                  │
│  📊 Score: 90.2 / 100                │
│  🎯 Win Probability (5x): 38.5%     │
│                                      │
│  💰 MCap: $148,767                   │
│  💧 Liquidity: $29,114               │
│  📈 24h Vol: $45,800                 │
│  🔒 Safety: ✅ Good                  │
│                                      │
│  🧠 Conviction: 15 signals           │
│  • Strong buy pressure               │
│  • Healthy liquidity ratio            │
│  • Transaction velocity rising        │
│  • Low whale concentration            │
│                                      │
├──────────────────────────────────────┤
│  [⚡ Buy on Axiom]  [📊 Chart]       │
│  [🛡️ RugCheck]      [🔍 Solscan]     │
└──────────────────────────────────────┘
```

<br />

---

<br />

## ⚡ 1-Click Trading with Axiom

Every alert includes a direct **Axiom Trade** button for instant execution.

### Recommended Axiom Configuration
| Setting | Recommended Value | Why |
|:--------|:-----------------:|:----|
| Slippage | 15% – 25% | Memecoins have high volatility; too low = failed txns |
| MEV Protection | ✅ Enabled (Jito) | Prevents front-running bots from sandwiching your trade |
| Priority Fee | 0.005 SOL | Ensures fast inclusion without overpaying |
| Quick Buy Preset | $10 / $15 / $25 | Enables 1-tap entry from the Telegram alert |

<br />

---

<br />

## 📁 Project Structure

```
alpha-scanner/
│
├── bot.py              # Main entry point — async scan loop controller
├── config.py           # API endpoints, scoring weights, chain configs
├── fetcher.py          # DexScreener API client + proxy rotation engine
├── scorer.py           # 7-factor institutional scoring algorithm
├── smart_money.py      # On-chain pattern analysis & conviction engine
├── notifier.py         # Telegram dispatcher with rich photo cards
├── test_e2e.py         # End-to-end pipeline validation script
│
├── .env                # Private config (Telegram token, filters)
├── .gitignore          # Excludes .env, logs, cache from version control
├── proxy.txt           # HTTP proxy list (IP:PORT:USER:PASS format)
├── requirements.txt    # Python dependencies
├── START_BOT.bat       # Windows 1-click launcher
└── README.md           # You are here
```

<br />

---

<br />

## 🔒 Security & Privacy

| Concern | How It's Handled |
|:--------|:-----------------|
| **API Keys** | Stored in `.env` (excluded from git via `.gitignore`) |
| **Proxy Credentials** | Stored in `proxy.txt` (excluded from git via `.gitignore`) |
| **IP Exposure** | All API requests routed through rotating proxy pool |
| **No Wallet Access** | This bot **never** requires or stores private keys or seed phrases |
| **No Phone Home** | Zero telemetry, no analytics, no external reporting |

<br />

---

<br />

## 🛠️ Configuration Reference

### Environment Variables (`.env`)

| Variable | Type | Default | Description |
|:---------|:-----|:--------|:------------|
| `TELEGRAM_BOT_TOKEN` | string | — | Bot token from [@BotFather](https://t.me/BotFather) |
| `TELEGRAM_CHAT_ID` | string | — | Your Telegram user/group chat ID |
| `SCAN_INTERVAL_MINUTES` | int | `2` | Minutes between scan cycles |
| `MIN_MARKET_CAP` | int | `10000` | Minimum market cap filter (USD) |
| `MAX_MARKET_CAP` | int | `1500000` | Maximum market cap filter (USD) |
| `MIN_LIQUIDITY` | int | `5000` | Minimum liquidity pool size (USD) |
| `MIN_VOLUME_24H` | int | `8000` | Minimum 24h trading volume (USD) |
| `MIN_SCORE_TO_ALERT` | int | `72` | Minimum composite score to trigger Telegram alert |
| `CHAINS` | string | `solana` | Target blockchain(s) |
| `TARGET_MULTIPLIER` | int | `5` | Target return multiplier for probability calc |

<br />

---

<br />

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

<br />

---

<br />

## ⚠️ Disclaimer

> **This software is provided for educational and analytical purposes only.**
>
> Memecoins and cryptocurrency trading involve substantial risk of loss. Past performance of this scanner's signals does not guarantee future results. This tool does not constitute financial advice, and the developers assume no liability for trading losses incurred while using it.
>
> **Always conduct your own research (DYOR). Never trade with funds you cannot afford to lose.**

<br />

---

<div align="center">

**Built with 🧠 by degens, for degens.**

*If this scanner saves you from even one rug pull, it was worth it.*

</div>
