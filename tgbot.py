import telebot, schedule, time, threading
import requests
import math
from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from datetime import datetime, date
from flask import Flask


TOKEN = '7724873480:AAHcyxQJRQsAJipKRL2o7U0mBDcktv1oUBU'

# weather api info
WEATHER_API = 'bb318a36834d95742dee6a22df319cd6'
CITY = 'Brest'
COUNTRY_CODE = 'BY'

# Глобальные переменные
userChatIds = []
weather_request_count = 0
adminChatId = 1313398676

bot = telebot.TeleBot(TOKEN)

#SERVER
app = Flask(__name__)

@app.route('/')
def home():
    return'Privbot in ranning'

def run_bot():
    app.run(host='0.0.0.0', port=3000)

threading.Thread(target=run_bot).start()


print('Bot started🚀')
bot.polling(none_stop=True)

def help():
    return f'''
Добро пожаловать в vipbot 👋
При помощи этого бота вы можите получать актуальную информацию📰
Этот бот самостоятельно вам напишет ее,
если вы этого захотите😉
Бот может предоставить вам информацию о погоде и валютах нажав на нужную кнопку😁
Для получения рассылки каждый день намите Подписаться на рассылку📬 и каждый день в 07:00 вы будете получать всю актуальную информацию

P.s. Если возникли проблемы, которые не выходит решить... 
Обращайтесь к админу нашего бота @Veroniik_kka ы🫡
'''


def getCurrency():
    CURRENCY_URL = 'https://api.nbrb.by/exrates/rates?periodicity=0'
    response = requests.get(CURRENCY_URL)
    data = response.json()

    now = datetime.now()
    day = now.strftime("%d.%m.%Y")

    for item in data:
        if item['Cur_Abbreviation'] == 'USD':
            usdObj = item
        elif item['Cur_Abbreviation'] == 'EUR':
            eurObj = item
        elif item['Cur_Abbreviation'] == 'RUB':
            rubObj = item
        elif item['Cur_Abbreviation'] == 'PLN':
            plnObj = item
        elif item['Cur_Abbreviation'] == 'CNY':
            cnyObj = item
    return f'''
💰Курс на {day}:
🇺🇸 {usdObj['Cur_Scale']} USD = {usdObj['Cur_OfficialRate']} BYN
🇪🇺 {eurObj['Cur_Scale']} EUR = {eurObj['Cur_OfficialRate']} BYN
🇷🇺 {rubObj['Cur_Scale']} RUB = {rubObj['Cur_OfficialRate']} BYN
🇵🇱 {plnObj['Cur_Scale']} PLN = {plnObj['Cur_OfficialRate']} BYN
🇨🇳 {cnyObj['Cur_Scale']} CNY = {cnyObj['Cur_OfficialRate']} BYN
'''


def getweather():
    WEATHER_URL = f'https://api.openweathermap.org/data/2.5/weather?q={CITY},{COUNTRY_CODE}&appid={WEATHER_API}'
    
    try:
        response = requests.get(WEATHER_URL)
        data = response.json()
        temp = round(data['main']['temp'] - 273)
        desc = data['weather'][0]['description']
        feels = round(data['main']['feels_like']-273)
        wind_speed = data['wind']['speed']
        humidity = data['main']['humidity']
        
        if temp <= 4:
            tempMsg = 'потеплее🥶'
        elif temp > 4 and temp <= 21:
            tempMsg = 'полегче😊'
        else:
            tempMsg = 'легко🫠'
        
        if humidity >= 80:
            humMsg = 'Возьми с собой шапку и шарфик🧣.'
        else:
            humMsg = ''
        
        if wind_speed >= 5:
            windMsg = 'Сегодня сильный ветер, будь устойчивее 🐘'
        else:
            windMsg = 'Сегодня слабый ветер расслабься 🧚'
        
        return f''' 
⛅Погода в {CITY}, {COUNTRY_CODE} 
ℹ️ {desc}
🌡️Температура: {temp}℃
😇 Ощущается как: {feels}℃
💧Влажность: {humidity}%
🌬️Скорость ветра: {wind_speed} м/с
Сегодня советую одеться {tempMsg}.
{windMsg}.
{humMsg} 
'''

    except Exception as error:
        return f'Ошибка получения погоды{error}'





def main_menu(message):
    menu = ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = KeyboardButton('Подписаться на рассылку📬')
    btn2 = KeyboardButton('Узнать погоду⛅')
    btn3 = KeyboardButton('Помощь❓')
    btn4 = KeyboardButton('Отписаться от рассылки❌')
    btn5 = KeyboardButton('Узнать курс🪙')
    btn6 = KeyboardButton('Статистика📊')
    menu.add(btn1)
    menu.add(btn2)
    menu.add(btn3)
    menu.add(btn4)
    menu.add(btn5)
    if message.chat.id == adminChatId:
        menu.add(btn6)
    return menu

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(message.chat.id, f'Добро пожаловать, {message.from_user.first_name} 👋\nВыберите нужную каманду: ', reply_markup=main_menu(message))
    bot.send_sticker(message.chat.id, 'CAACAgQAAxkBAAEBv41pEEdLy_0AAaB3gsM2NGbF-ssc3HsAAs4QAALF8RBRDvUHfs1FA0A2BA')


def schedule_message():
    for id in userChatIds:
        bot.send_message(id, 'Доброе утро!')
        bot.send_message(id, getweather())
        bot.send_message(id, getCurrency())


def stats(message):
    if message.chat.id == adminChatId:
        bot.send_message(message.chat.id, f'📊 Статистика бота:\n• Подписчиков: {len(userChatIds)}\n• Запросов погоды: {weather_request_count}')
    else:
        bot.send_message(message.chat.id, 'Вы не админ😊')


# обработчик кнопок меню
@bot.message_handler(func=lambda message:True)
def listen_all(message):
    global weather_request_count  # добавляем эту строку
    text = message.text
    if text == 'Подписаться на рассылку📬':
        userChatId = message.chat.id
        if userChatId not in userChatIds:
            userChatIds.append(userChatId)
            bot.send_message(userChatId, 'Вы добавлены в список автоматической отправки писем.')
        else:
            bot.send_message(userChatId, 'Вы уже подписаны на рассылку.')
            
    elif text == 'Узнать погоду⛅':
        bot.reply_to(message, getweather())
        weather_request_count += 1  # теперь это работает корректно
        
    elif text == 'Узнать курс🪙':
        bot.reply_to(message, getCurrency())
        
    elif text == 'Помощь❓':
        bot.reply_to(message, help())
    elif text == 'Статистика📊':
        stats()
        
    elif text == 'Отписаться от рассылки❌':
        userChatId = message.chat.id
        if userChatId in userChatIds:
            userChatIds.remove(userChatId)
            bot.send_message(userChatId, 'Вы отказались от рассылки🫡')
        else:
            bot.send_message(userChatId, 'Вас не было в списке рассылки 🫠')
    else:
        bot.reply_to(message, 'Увы... Такой команды нет😅\nНапишите "Помощь❓" для списка команд.')


# функция для проверки времени
def schedule_checker():
    while True:
        schedule.run_pending()
        time.sleep(5)


schedule.every().day.at("07:00").do(schedule_message)

# второй поток программы
threading.Thread(target=schedule_checker, daemon=True).start()

bot.polling(none_stop=True)
