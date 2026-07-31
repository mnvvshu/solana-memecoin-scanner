@echo off
chcp 65001 >nul
title Memecoin Alpha Scanner (2-Min High Speed)
echo.
echo  ================================================
echo   MEMECOIN ALPHA SCANNER - Starting Bot (2-Min Scan)
echo  ================================================
echo.
echo  Checking and installing dependencies...
py -m pip install --quiet --upgrade pip
py -m pip uninstall -y telegram 2>nul
py -m pip install --quiet "python-telegram-bot>=20.0" aiohttp python-dotenv colorama Pillow

echo.
echo  Bot is starting... Check your Telegram for alerts!
echo  Press Ctrl+C to stop the bot.
echo.
py bot.py
pause
