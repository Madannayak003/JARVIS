from flask import Flask, jsonify, send_from_directory
import threading
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "Jarvis", "web")

app = Flask(__name__)

ui_state = {
    "status": "Idle",
    "text": "Jarvis initializing..."
}

@app.route("/")
def index():
    return send_from_directory(WEB_DIR, "index.html")

@app.route("/state")
def get_state():
    return jsonify(ui_state)

@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(WEB_DIR, path)

def run_ui_server():
    app.run(host="127.0.0.1", port=5050, debug=False, use_reloader=False)

threading.Thread(target=run_ui_server, daemon=True).start()

import pyttsx3
import datetime
import speech_recognition as sr
import wikipedia
import webbrowser as wb
import os
import random
import pyautogui
import pyjokes
import time
import keyboard
import sys
import pyautogui
pyautogui.FAILSAFE = False

# --------------------- JARVIS UI --------------------
import tkinter as tk
import webbrowser

def open_jarvis_ui():
    webbrowser.open("http://127.0.0.1:5050")

# -------------------- GLOBAL FLAGS --------------------
VOICE_MODE = "male"
SHUTDOWN_REQUESTED = False

# -------------------- UI STATE --------------------
def set_ui(status, text):
    ui_state["status"] = status
    ui_state["text"] = text

# -------------------- SPEAK --------------------
def speak(text):
    try:
        set_ui("Speaking", text)   # 🔥 ADD THIS LINE

        engine = pyttsx3.init()
        voices = engine.getProperty("voices")

        if VOICE_MODE == "male":
            engine.setProperty("voice", voices[0].id)
        else:
            engine.setProperty("voice", voices[1].id)

        engine.setProperty("rate", 150)
        engine.setProperty("volume", 1)
        engine.say(text)
        engine.runAndWait()
        engine.stop()

        set_ui("Idle", "Waiting for wake word...")  # 🔥 ADD THIS
    except Exception as e:
        print("TTS error:", e)

# -------------------- SIRI STYLE ACKNOWLEDGE --------------------
import random

def siri_acknowledge():
    responses = [
        "Yes sir?",
        "I'm listening",
        "Go ahead",
    ]

    # softer, slower like Siri
    engine = pyttsx3.init()
    voices = engine.getProperty("voices")
    engine.setProperty("voice", voices[1].id)
    engine.setProperty("rate", 130)
    engine.setProperty("volume", 0.7)

    engine.say(random.choice(responses))
    engine.runAndWait()
    engine.stop()

# -------------------- SAFE SHUTDOWN --------------------
def shutdown_jarvis():
    speak("Shutting down Jarvis. Goodbye!")
    os._exit(0)

def shutdown_hotkey():
    global SHUTDOWN_REQUESTED
    SHUTDOWN_REQUESTED = True

keyboard.add_hotkey("ctrl+shift+j", shutdown_hotkey)

# -------------------- BASIC FUNCTIONS --------------------
def time_now():
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")

def date_today():
    now = datetime.datetime.now()
    speak(f"Today is {now.day} {now.strftime('%B')} {now.year}")

def wishme():
    hour = datetime.datetime.now().hour
    speak("Welcome back sir")

    if hour < 12:
        speak("Good morning")
    elif hour < 17:
        speak("Good afternoon")
    else:
        speak("Good evening")

    speak("Jarvis at your service")

def screenshot():
    img = pyautogui.screenshot()
    path = os.path.join(os.path.expanduser("~/Pictures"), "jarvis_screenshot.png")
    img.save(path)
    speak("Screenshot saved")
    
def extract_quick_command(query):
    """
    If user says: 'jarvis open youtube'
    Returns: 'open youtube'
    """
    if query.startswith("jarvis"):
        return query.replace("jarvis", "", 1).strip()
    return None

# ======================================================
# ✅ IMPROVED LISTENING & RECOGNITION (ONLY CHANGE)
# ======================================================
recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True
recognizer.energy_threshold = 300

def takecommand():
    with sr.Microphone() as source:
        set_ui("Listening", "Listening...")  # 🔥 ADD
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.4)

        try:
            audio = recognizer.listen(
                source,
                timeout=6,
                phrase_time_limit=7
            )
        except sr.WaitTimeoutError:
            set_ui("Idle", "Waiting for wake word...")  # 🔥 ADD
            return None

    try:
        set_ui("Recognizing", "Recognizing speech...")  # 🔥 ADD
        print("Recognizing...")
        query = recognizer.recognize_google(audio, language="en-in")
        print("You said:", query)
        query = query.replace("minimise", "minimize").replace("crome", "chrome")
        return query.lower() 
    except sr.UnknownValueError:
        set_ui("Idle", "Could not understand")  # 🔥 ADD
        return None
    except sr.RequestError:
        speak("Speech service unavailable")
        return None

# -------------------- MUSIC --------------------
def play_music(song=None):
    music_dir = os.path.expanduser("~/Music")
    if not os.path.exists(music_dir):
        speak("Music folder not found")
        return

    songs = os.listdir(music_dir)
    if song:
        songs = [s for s in songs if song in s.lower()]

    if songs:
        os.startfile(os.path.join(music_dir, random.choice(songs)))
        speak("Playing music")
    else:
        speak("No song found")

# -------------------- SPOTIFY --------------------
def open_spotify(song=None):
    speak("Opening Spotify")
    os.system("start spotify:")
    time.sleep(10)

    if not song:
        return

    speak(f"Searching {song}")

    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.5)
    pyautogui.hotkey("ctrl", "a")
    time.sleep(0.5) 
    pyautogui.press("backspace")
    time.sleep(0.8)
    pyautogui.write(song, interval=0.08)
    time.sleep(1)

    pyautogui.press("enter")
    time.sleep(2)

    pyautogui.press("tab", presses=4, interval=0.2)
    pyautogui.press("down")
    time.sleep(0.5)

    pyautogui.press("enter")
    time.sleep(0.8)

    # pyautogui.press("enter")  # Ensure it starts playing
    
# -------------------- WIKIPEDIA --------------------
def search_wikipedia(q):
    try:
        speak("Searching Wikipedia")
        result = wikipedia.summary(q, sentences=2)
        speak(result)
    except:
        speak("I could not find that")

# -------------------- SYSTEM APPS --------------------
def open_notepad():
    speak("Opening notepad")
    os.system("start notepad")

def open_calculator():
    speak("Opening calculator")
    os.system("start calc")
    
def open_cmd():
    speak("Opening command prompt")
    os.system("start cmd")

def open_explorer():
    speak("Opening file explorer")
    os.system("start explorer")
    
def open_settings():
    speak("Opening settings")
    os.system("start ms-settings:")

def open_control_panel():
    speak("Opening control panel")
    os.system("start control")

# -------------------- VS CODE --------------------
def open_vscode():
    speak("Opening Visual Studio Code")
    os.system("start code")
    
def open_chrome():
    speak("Opening Chrome")
    wb.open("https://www.google.com")
    time.sleep(2)
    pyautogui.hotkey("win", "up")   # maximize chrome
    
# -------------------- WHATSAPP --------------------
def send_whatsapp_by_name():
    speak("Whom should I send the message to?")
    time.sleep(1)

    name = takecommand()
    if not name:
        speak("I did not get the contact name")
        return

    speak("What message should I send?")
    time.sleep(1)

    msg = takecommand()
    if not msg:
        speak("I did not get the message")
        return

    speak(f"Sending message to {name}")
    os.system("start whatsapp:")
    time.sleep(12)

    pyautogui.hotkey("ctrl", "alt", "/")
    time.sleep(1)
    pyautogui.write(name, interval=0.1)
    pyautogui.press("enter")
    time.sleep(1)
    pyautogui.write(msg, interval=0.05)
    pyautogui.press("enter")

    speak("Message sent successfully")
    
    # -------------------- WHATSAPP CALL --------------------
def call_whatsapp_by_name():
    speak("Whom should I call on WhatsApp?")
    time.sleep(1)

    name = takecommand()
    if not name:
        speak("I did not get the contact name")
        return

    speak(f"Do you want me to call {name} on WhatsApp?")
    confirm = takecommand()

    confirm = takecommand()
    if confirm and any(word in confirm for word in ["yes", "yeah", "ok", "do it"]):
        pass
    else:
        speak("Call cancelled")
        return

    speak(f"Calling {name} on WhatsApp")
    os.system("start whatsapp:")
    time.sleep(12)

    # Search contact
    pyautogui.hotkey("ctrl", "alt", "/")
    time.sleep(1)
    pyautogui.write(name, interval=0.1)
    pyautogui.press("enter")
    time.sleep(2)

    # Move to call button (depends on UI, this is safest)
    pyautogui.press("tab", presses=6, interval=0.2)
    pyautogui.press("enter")

    speak("Call started")
    
    # -------------------- WINDOW / UI CONTROL --------------------
def back_to_jarvis():
    time.sleep(1.5)
    open_jarvis_ui()

def go_to_desktop():
    speak("Going to desktop")
    pyautogui.hotkey("win", "d")

def minimize_window():
    speak("Minimizing window")
    time.sleep(0.5)
    pyautogui.hotkey("win", "down")

def maximize_window():
    speak("Maximizing window")
    time.sleep(0.5)
    pyautogui.hotkey("win", "up")

def close_window():
    speak("Closing window")
    time.sleep(0.5)
    pyautogui.hotkey("alt", "f4")
    
# -------------------- VOLUME CONTROL --------------------
def volume_up():
    speak("Increasing volume")
    for _ in range(3):            # adjust level
        pyautogui.press("volumeup")
        time.sleep(0.12)

def volume_down():
    speak("Decreasing volume")
    for _ in range(3):
        pyautogui.press("volumedown")
        time.sleep(0.12)

def volume_mute():
    speak("Muting volume")
    pyautogui.press("volumemute")
    
# -------------------- WINDOW SWITCHING --------------------
def previous_window():
    speak("open previous window")
    time.sleep(0.4)
    pyautogui.keyDown("alt")
    pyautogui.press("tab")
    pyautogui.keyUp("alt")

# -------------------- WAKE WORD --------------------
def wait_for_wake_word():
    print("Sleeping... Say 'jarvis' or 'hey jarvis'")

    while True:
        if SHUTDOWN_REQUESTED:
            shutdown_jarvis()

        query = takecommand()
        if not query:
            continue

        query = query.strip()

        # 🟢 FULL GREETING MODE (old behavior)
        if query == "hey jarvis":
            speak("Yes sir")
            wishme()
            return None   # normal listening continues

        # 🟢 SIRI STYLE MODE
        if query == "jarvis":
            siri_acknowledge()
            return None   # listen for command next

        # 🟢 QUICK COMMAND MODE
        if query.startswith("jarvis ") and len(query.split()) > 1:
            speak("Yes sir?")
            return query.replace("jarvis", "", 1).strip()

# -------------------- MAIN LOOP --------------------
if __name__ == "__main__":
    open_jarvis_ui()

    while True:
        first_command = wait_for_wake_word()
        query = None   # ✅ FIX: initialize query

        while True:
            if SHUTDOWN_REQUESTED:
                shutdown_jarvis()

            if not query:
               if first_command:
                   query = first_command
                   first_command = None
               else:
                   query = takecommand()
                   if not query:
                     continue


            # 🔴 SHUTDOWN
            if any(word in query for word in [
                "shutdown", "exit", "stop", "close jarvis", "quit jarvis"
            ]):
                shutdown_jarvis()

            elif "sleep" in query:
                speak("Going to sleep")
                break

            elif "call" in query or "whatsapp call" in query or "call on whatsapp" in query:
                call_whatsapp_by_name()

            elif "time" in query:
                time_now()

            elif "date" in query:
                date_today()

            elif "wikipedia" in query:
                search_wikipedia(query.replace("wikipedia", "").strip())

            elif "spotify" in query and "play" in query:
                song = (
                    query.replace("play", "")
                         .replace("on spotify", "")
                         .replace("spotify", "")
                         .strip()
                )
                open_spotify(song)

            elif "open spotify" in query:
                open_spotify()

            elif "play music" in query:
                play_music(query.replace("play music", "").strip())

            elif query == "play":
                pyautogui.press("space")
                
            elif "pause" in query:
                pyautogui.press("space")

            elif "open camera" in query:
                speak("Opening camera")
                os.system("start microsoft.windows.camera:")
            
            elif "open vs code" in query or "open visual studio code" in query:
                open_vscode()

            elif "open youtube" in query:
                wb.open("https://youtube.com")

            elif "open google" in query:
                wb.open("https://www.google.com")
                
            elif "open chrome" in query or "open crome" in query:
                open_chrome()

            elif "send whatsapp message" in query or "send whatsapp" in query or "open whatsapp" in query:
                send_whatsapp_by_name()

            elif "tell me a joke" in query:
                speak(pyjokes.get_joke())

            elif "male voice" in query:
                VOICE_MODE = "male"
                speak("Male voice activated")

            elif "female voice" in query:
                VOICE_MODE = "female"
                speak("Female voice activated")
            
 # -------------------- SYSTEM --------------------
 
            elif "open notepad" in query:
                open_notepad()

            elif "open calculator" in query:
                open_calculator()

            elif "open command prompt" in query or "open cmd" in query:
                open_cmd()

            elif "open file explorer" in query:
                open_explorer()

            elif "open settings" in query:
                open_settings()

            elif "open control panel" in query:
                open_control_panel()


            # -------------------- WINDOW CONTROL --------------------
            elif  query == "window":
                go_to_desktop()

            elif "minimize" in query or "minimise" in query:
                minimize_window()

            elif "maximize" in query:
                maximize_window()
                
            elif "close window" in query or query == "close":
                close_window()

            elif "show jarvis" in query:
                open_jarvis_ui()
            
                        # -------------------- VOLUME --------------------
            elif "volume up" in query or "increase volume" in query or "sound up" in query:
                volume_up()

            elif "volume down" in query or "decrease volume" in query or "sound down" in query:
                volume_down()

            elif "mute" in query:
                volume_mute()
            
            elif "previous window" in query or "go back window" in query or query == "previous":
                previous_window()

            # reset so it listens again
            query = None                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     