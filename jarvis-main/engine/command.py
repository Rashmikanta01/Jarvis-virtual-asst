from deep_translator import GoogleTranslator
import pyttsx3
import speech_recognition as sr
import eel
import time
import sys
import os
import pyautogui
import yfinance
import ctypes
def speak(text):
    text = str(text)
    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty('voices') 
    engine.setProperty('voice', voices[0].id)
    engine.setProperty('rate', 174)
    eel.DisplayMessage(text)
    engine.say(text)
    eel.receiverText(text)
    engine.runAndWait()

def takecommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print('listening....')
        eel.DisplayMessage('listening....')
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source, 10, 6)
    try:
        print('recognizing')
        eel.DisplayMessage('recognizing....')
        query = r.recognize_google(audio, language='en-in')
        print(f"user said: {query}")
        eel.DisplayMessage(query)
        time.sleep(2)
    except Exception:
        return ""
    return query.lower()

@eel.expose
def allCommands(message=1):
    if message == 1:
        query = takecommand()
        eel.senderText(query)
    else:
        query = message
        eel.senderText(query)

    try:
        if "open" in query:
            from engine.features import openCommand
            openCommand(query)

        elif "on youtube" in query:
            from engine.features import PlayYoutube
            PlayYoutube(query)

        elif "send message" in query or "phone call" in query or "video call" in query:
            from engine.features import findContact, whatsApp, makeCall, sendMessage
            contact_no, name = findContact(query)
            if contact_no != 0:
                speak("Which mode you want to use? WhatsApp or mobile?")
                preference = takecommand()
                if "mobile" in preference:
                    if "send message" in query or "send sms" in query:
                        speak("What message to send?")
                        message = takecommand()
                        sendMessage(message, contact_no, name)
                    elif "phone call" in query:
                        makeCall(name, contact_no)
                    else:
                        speak("Please try again")
                elif "whatsapp" in preference:
                    flag = ""
                    if "send message" in query:
                        flag = 'message'
                        speak("What message to send?")
                        query = takecommand()
                    elif "phone call" in query:
                        flag = 'call'
                    else:
                        flag = 'video'
                    whatsApp(contact_no, query, flag, name)

        elif "take screenshot" in query or "screenshot" in query:
            take_screenshot()

        elif "search" in query or "google" in query or "who is" in query or "what is" in query:
            from engine.features import searchOnline
            searchOnline(query)

        elif "shutdown" in query or "restart" in query or "volume" in query or "mute" in query:
            from engine.features import controlSystem
            controlSystem(query)

        elif "weather" in query:
            from engine.features import getWeather
            getWeather(query)

        elif "translate" in query:
            from engine.features import translateLanguage
            translateLanguage(query)

        elif "news" in query or "headlines" in query:
            from engine.features import readNews
            readNews()

        elif "stock price" in query or "market" in query:
            from engine.features import getStockPrice
            getStockPrice(query)

        elif "set alarm" in query or "remind me" in query:
            from engine.features import setReminder
            setReminder(query)

        elif "search" in query or "google" in query or "who is" in query or "what is" in query:
            from engine.features import searchOnline
            searchOnline(query)

        elif "play music" in query or "play song" in query:
            from engine.features import playMusic
            playMusic()


        elif "stop" in query or "terminate" in query or "cancel" in query:
            speak("Okay, stopping all current tasks and terminating the assistant.")
            eel.ShowHood()
            sys.exit(0)


        else:
            from engine.features import chatBot
            chatBot(query)

    except Exception as e:
        print(f"Error: {e}")
        speak("Sorry, I couldn't process that.")

    eel.ShowHood()

def take_screenshot():
    try:
        file_path = os.path.join(os.getcwd(), f"screenshot_{int(time.time())}.png")
        image = pyautogui.screenshot()
        image.save(file_path)
        speak("Screenshot taken and saved successfully.")
    except Exception as e:
        speak("Failed to take screenshot.")
        print(e)

def translate_text(text, target_lang='en'):
    try:
        translated = GoogleTranslator(source='auto', target=target_lang).translate(text)
        speak(f"Translated text: {translated}")
        return translated
    except Exception as e:
        speak("Translation failed.")
        print(e)
        return None
    
# for stock market news
def getstockprice(ticker_symbol):
    try:
        stock = yfinance.Ticker(ticker_symbol)
        data = stock.history(period='1d')
        price = data['Close'].iloc[-1]
        speak(f"The current price of {ticker_symbol} is {price:.2f} dollars.")
        return price
    except Exception as e:
        speak("Failed to retrieve stock data.")
        print(e)
        return None
    
# for control
def set_volume(level):
    try:
        devices = ctypes.windll.winmm.waveOutSetVolume(0, level)
        speak(f"Volume set to {level}")
    except Exception as e:
        speak("Failed to set volume.")
        print(e)

#for shutdown
def system_shutdown(query):
    if "shutdown" in query:
        speak("Shutting down the system now.")
        os.system("shutdown /s /f /t 0")
    elif "restart" in query:
        speak("Restarting the system now.")
        os.system("shutdown /r /f /t 0")
    else:
        speak("Please specify whether you want to shut down or restart.")

# system status

import psutil

def system_status():
    try:
        # Checking battery status
        battery = psutil.sensors_battery()
        if battery is None:
            speak("Unable to retrieve battery information.")
            return

        battery_percent = battery.percent
        plugged = battery.power_plugged

        # Getting CPU and RAM usage
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory().percent

        # Constructing the status
        status = f"Battery is at {battery_percent}%"
        if plugged:
            status += ", charging."
        else:
            status += ", not charging."

        status += f" CPU usage is {cpu}%, and RAM usage is {mem}%."

        speak(status)

    except psutil.Error as e:
        speak("Unable to fetch system status.")
        print(f"psutil Error: {e}")
    except Exception as e:
        speak("An unexpected error occurred.")
        print(f"Unexpected Error: {e}")
