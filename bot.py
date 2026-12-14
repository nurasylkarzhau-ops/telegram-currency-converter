import os
from decimal import Decimal, InvalidOperation

import requests
import telebot
from dotenv import load_dotenv
from telebot import types

load_dotenv()
CURRENCIES = ('USD', 'EUR', 'RUB', 'KZT', 'CNY', 'JPY', 'TRY', 'GBP', 'ZAR')


def get_exchange_rate(base, target, api_key):
    url = f'https://v6.exchangerate-api.com/v6/{api_key}/latest/{base}'
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get('result') == 'success':
            rate = Decimal(str(data['conversion_rates'][target]))
            if rate.is_finite() and rate > 0:
                return rate
    except (requests.RequestException, ValueError, KeyError, InvalidOperation, TypeError):
        pass
    return None


def main():
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    api_key = os.getenv('EXCHANGE_API_KEY')
    if not token or not api_key:
        raise SystemExit('Set TELEGRAM_BOT_TOKEN and EXCHANGE_API_KEY in .env first.')

    bot = telebot.TeleBot(token)
    states = {}

    def keyboard():
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, row_width=3)
        markup.add(*CURRENCIES)
        return markup

    def send(chat, text, markup=None):
        bot.send_message(chat, text, reply_markup=markup)

    @bot.message_handler(commands=['start', 'help', 'cancel', 'convert'])
    def command(message):
        chat = message.chat.id
        key = (chat, message.from_user.id)
        states.pop(key, None)
        if message.text.split()[0].split('@')[0] == '/convert':
            states[key] = {'step': 'amount'}
            send(chat, 'Введите сумму / Соманы енгізіңіз / Enter amount:', types.ReplyKeyboardRemove())
        else:
            send(chat, 'Конвертер валют / Валюта айырбастау / Currency converter\n/convert — Start\n/cancel — Cancel', types.ReplyKeyboardRemove())

    @bot.message_handler(content_types=['text'])
    def handle(message):
        chat = message.chat.id
        key = (chat, message.from_user.id)
        state = states.get(key)
        text = message.text.strip()
        if state is None:
            send(chat, 'Используйте /convert / /convert қолданыңыз / Use /convert')
            return
        if state['step'] == 'amount':
            try:
                amount = Decimal(text.replace(',', '.'))
                if not amount.is_finite() or not 0 <= amount <= Decimal('1000000000000000'):
                    raise InvalidOperation
            except InvalidOperation:
                send(chat, 'Введите корректную сумму / Дұрыс соманы енгізіңіз / Enter a valid amount')
                return
            state.update(step='base', amount=amount)
            send(chat, 'Исходная валюта / Бастапқы валюта / From currency:', keyboard())
            return
        currency = text.upper()
        if currency not in CURRENCIES:
            send(chat, 'Выберите валюту / Валютаны таңдаңыз / Select a currency:', keyboard())
            return
        if state['step'] == 'base':
            state.update(step='target', base=currency)
            send(chat, 'Целевая валюта / Мақсатты валюта / To currency:', keyboard())
            return
        rate = get_exchange_rate(state['base'], currency, api_key)
        if rate is None:
            send(chat, 'Курс недоступен / Бағам қолжетімсіз / Rate unavailable. Try again:', keyboard())
            return
        result = state['amount'] * rate
        send(chat, f"{state['amount']:,.2f} {state['base']} = {result:,.2f} {currency}\n\n/convert — New conversion", types.ReplyKeyboardRemove())
        states.pop(key, None)

    bot.infinity_polling()


if __name__ == '__main__':
    main()
