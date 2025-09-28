import os
import re
import sqlite3
import struct
import subprocess
import time
import webbrowser
import eel
import pyaudio
import pyautogui
from engine.command import speak
from deep_translator import GoogleTranslator
import yfinance as yf
import ctypes
import psutil
import pygame
import time
import os
from playsound import playsound


from engine.config import ASSISTANT_NAME
# Playing assistant sound function
import pywhatkit as kit
import pvporcupine

from engine.helper import extract_yt_term, remove_words
from hugchat import hugchat
import shlex  # Use shlex instead of pipes

con = sqlite3.connect("jarvis.db")
cursor = con.cursor()

@eel.expose




def playAssistantSound():
    music_dir = "www\\assets\\audio\\start_sound.mp3"
    playsound(music_dir)


def openCommand(query):
    query = query.replace(ASSISTANT_NAME, "")
    query = query.replace("open", "")
    query.lower()

    app_name = query.strip()

    if app_name != "":

        try:
            cursor.execute(
                'SELECT path FROM sys_command WHERE name IN (?)', (app_name,))
            results = cursor.fetchall()

            if len(results) != 0:
                speak("Opening "+query)
                os.startfile(results[0][0])

            elif len(results) == 0: 
                cursor.execute(
                'SELECT url FROM web_command WHERE name IN (?)', (app_name,))
                results = cursor.fetchall()
                
                if len(results) != 0:
                    speak("Opening "+query)
                    webbrowser.open(results[0][0])

                else:
                    speak("Opening "+query)
                    try:
                        os.system('start '+query)
                    except:
                        speak("not found")
        except:
            speak("some thing went wrong")


def PlayYoutube(query):
    search_term = extract_yt_term(query)
    speak("Playing "+search_term+" on YouTube")
    kit.playonyt(search_term)

def PlayYoutube(query):
    search_term = extract_yt_term(query)
    speak("Playing " + search_term + " on YouTube")
    kit.playonyt(search_term)


def hotword():
    porcupine = None
    paud = None
    audio_stream = None
    try:
        # pre-trained keywords    
        porcupine = pvporcupine.create(keywords=["jarvis", "alexa"]) 
        paud = pyaudio.PyAudio()
        audio_stream = paud.open(rate=porcupine.sample_rate, channels=1, format=pyaudio.paInt16, input=True, frames_per_buffer=porcupine.frame_length)
        
        # loop for streaming
        while True:
            keyword = audio_stream.read(porcupine.frame_length)
            keyword = struct.unpack_from("h" * porcupine.frame_length, keyword)

            # processing keyword from mic 
            keyword_index = porcupine.process(keyword)

            # checking if the keyword is detected
            if keyword_index >= 0:
                print("hotword detected")

                # pressing shortcut key win+j
                import pyautogui as autogui
                autogui.keyDown("win")
                autogui.press("j")
                time.sleep(2)
                autogui.keyUp("win")
                
    except:
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()


# find contacts
def findContact(query):
    words_to_remove = [ASSISTANT_NAME, 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'whatsapp', 'video']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        cursor.execute("SELECT mobile_no FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
        results = cursor.fetchall()
        print(results[0][0])
        mobile_number_str = str(results[0][0])

        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except:
        speak('not exist in contacts')
        return 0, 0


def whatsApp(mobile_no, message, flag, name):
    if flag == 'message':
        target_tab = 12
        jarvis_message = "Message sent successfully to " + name

    elif flag == 'call':
        target_tab = 7
        message = ''
        jarvis_message = "Calling to " + name

    else:
        target_tab = 6
        message = ''
        jarvis_message = "Starting video call with " + name

    # Encode the message for URL
    encoded_message = shlex.quote(message)  # Use shlex.quote here
    print(encoded_message)
    # Construct the URL
    whatsapp_url = f"whatsapp://send?phone={mobile_no}&text={encoded_message}"

    # Construct the full command
    full_command = f'start "" "{whatsapp_url}"'

    # Open WhatsApp with the constructed URL using cmd.exe
    subprocess.run(full_command, shell=True)
    time.sleep(5)
    subprocess.run(full_command, shell=True)
    
    pyautogui.hotkey('ctrl', 'f')

    for i in range(1, target_tab):
        pyautogui.hotkey('tab')

    pyautogui.hotkey('enter')
    speak(jarvis_message)


# Chat bot
def chatBot(query):
    user_input = query.lower()
    chatbot = hugchat.ChatBot(cookie_path=r"engine\cookies.json")

    id = chatbot.new_conversation()
    chatbot.change_conversation(id)
    response = chatbot.chat(user_input)
    print(response)
    speak(response)
    return response


# Android automation
def makeCall(name, mobileNo):
    mobileNo = mobileNo.replace(" ", "")
    speak("Calling " + name)
    command = 'adb shell am start -a android.intent.action.CALL -d tel:' + mobileNo
    os.system(command)


# To send message
def sendMessage(message, mobileNo, name):
    from engine.helper import replace_spaces_with_percent_s, goback, keyEvent, tapEvents, adbInput
    message = replace_spaces_with_percent_s(message)
    mobileNo = replace_spaces_with_percent_s(mobileNo)
    speak("Sending message")
    goback(4)
    time.sleep(1)
    keyEvent(3)
    # Open SMS app
    tapEvents(136, 2220)
    # Start chat
    tapEvents(819, 2192)
    # Search mobile no
    adbInput(mobileNo)
    # Tap on name
    tapEvents(601, 574)
    # Tap on input
    tapEvents(390, 2270)
    # Message
    adbInput(message)
    # Send
    tapEvents(957, 1397)
    speak("Message sent successfully to " + name)

#to translate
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
        stock = yf.Ticker(ticker_symbol)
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

# take screenshot
def take_screenshot():
    try:
        file_path = os.path.join(os.getcwd(), f"screenshot_{int(time.time())}.png")
        image = pyautogui.screenshot()
        image.save(file_path)
        speak("Screenshot taken and saved successfully.")
    except Exception as e:
        speak("Failed to take screenshot.")
        print(e)

