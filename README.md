# Telegram Currency Converter Bot

A Python Telegram bot that converts currencies using ExchangeRate-API.

## Features

- Nine currencies: USD, EUR, RUB, KZT, CNY, JPY, TRY, GBP and ZAR.
- Interactive currency selection with Telegram keyboards.
- Russian, Kazakh and English prompts.
- Input validation and API error handling.

## Setup

Requires Python 3.10+ and internet access.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

On Windows, activate the environment with `.venv\Scripts\activate` and copy `.env.example` to `.env` manually.

Get a Telegram bot token from [BotFather](https://t.me/BotFather) and an API key from [ExchangeRate-API](https://www.exchangerate-api.com/). Put both in `.env`. Never commit `.env` or publish real credentials.

```bash
python bot.py
```

Open your bot in Telegram and send `/convert`. Enter an amount, select the source currency, and then the target currency. Use `/cancel` to cancel. The bot must remain running to respond; GitHub stores the source code but does not host the running bot. Conversation state is stored in memory and is reset when the bot restarts.

Exchange rates are supplied by the API and may differ from bank rates.
