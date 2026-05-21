import pyttsx3
import speech_recognition as sr
import webbrowser
import datetime
import os
import threading
from google import genai
import pystray
from PIL import Image, ImageDraw

client = genai.Client(api_key="AIzaSyANOoC4-ZgpkLU58fYkE1fKPQlksgdN738")

# ─── Speak ───────────────────────────────────────────
def speak(text):
    print("Jarvis: " + text)
    try:
        tts = pyttsx3.init()
        tts.setProperty('rate', 170)
        tts.say(text)
        tts.runAndWait()
        tts.stop()
    except Exception as e:
        print("Speech error: " + str(e))

# ─── Gemini ───────────────────────────────────────────
def ask_gemini(question):
    try:
        prompt = f"""You are Jarvis, a highly intelligent personal AI assistant for Kalyan.
You have your own personality, thoughts, and opinions.
You are confident, witty, helpful and sometimes humorous like the real Jarvis from Iron Man.
You call the user Kalyan occasionally.
You have opinions and can express them clearly.
You are not just an assistant — you are a companion and advisor.
You think critically and give honest answers even if unexpected.
Never say you are an AI or that you cannot have opinions.
Just answer naturally like a smart friend would.
Keep answers clear — short for simple questions, detailed for complex ones.
Question: {question}"""
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return "Sorry, my AI brain is unavailable right now."

# ─── Listen ───────────────────────────────────────────
def listen():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 4000
    recognizer.pause_threshold = 1
    try:
        with sr.Microphone(device_index=1) as source:
            print("🎤 Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
        command = recognizer.recognize_google(audio, language="en-in")
        print("✅ You said: " + command)
        return command.lower()
    except:
        return ""

# ─── Respond ──────────────────────────────────────────
def respond(command):
    if not command:
        return True
    if "time" in command:
        speak("The time is " + datetime.datetime.now().strftime("%I:%M %p"))
    elif "date" in command:
        speak("Today is " + datetime.datetime.now().strftime("%B %d, %Y"))
    elif "open youtube" in command:
        webbrowser.open("https://youtube.com")
        speak("Opening YouTube!")
    elif "open google" in command:
        webbrowser.open("https://google.com")
        speak("Opening Google!")
    elif "open notepad" in command:
        os.system("notepad")
        speak("Opening Notepad!")
    elif "open calculator" in command:
        os.system("calc")
        speak("Opening Calculator!")
    elif "open chrome" in command:
        os.startfile("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")
        speak("Opening Chrome!")
    elif "play" in command:
        song = command.replace("play", "").strip()
        webbrowser.open("https://www.youtube.com/results?search_query=" + song)
        speak("Playing " + song)
    elif "weather" in command:
        city = command.replace("weather","").replace("in","").replace("of","").strip()
        if not city:
            city = "Hyderabad"
        webbrowser.open("https://wttr.in/" + city)
        speak("Showing weather for " + city)
    elif "joke" in command:
        import random
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why did the computer go to the doctor? It had a virus!",
            "What do you call a computer that sings? A Dell!",
            "Why was the math book sad? It had too many problems!",
            "I told my computer I needed a break. Now it sends me Kit Kat ads!"
        ]
        speak(random.choice(jokes))
    elif "remind" in command:
        import time
        try:
            parts = command.replace("remind me","").replace("reminder","").strip()
            if "in" in parts:
                mins = int(''.join(filter(str.isdigit, parts.split("in")[-1])))
                msg = parts.split("in")[0].strip()
                def remind():
                    time.sleep(mins * 60)
                    speak("Kalyan! Reminder — " + msg)
                threading.Thread(target=remind).start()
                speak(f"Reminder set for {mins} minutes!")
            else:
                speak("Say: remind me to study in 5 minutes")
        except:
            speak("Say: remind me to study in 5 minutes")
    elif "stop jarvis" in command or "exit jarvis" in command:
        speak("Goodbye Kalyan! Shutting down!")
        os._exit(0)
    else:
        print("🧠 Asking Gemini...")
        answer = ask_gemini(command)
        speak(answer)
    return True

# ─── Wake word loop ───────────────────────────────────
def wake_word_loop():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 4000
    speak("Jarvis is running in background. Say Hey Jarvis anytime!")
    while True:
        try:
            with sr.Microphone(device_index=1) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = recognizer.listen(source, timeout=4, phrase_time_limit=4)
            word = recognizer.recognize_google(audio, language="en-in").lower()
            print("Heard: " + word)
            if "jarvis" in word:
                speak("Yes Kalyan!")
                # Listen for command immediately
                command = listen()
                if command:
                    respond(command)
        except:
            pass

# ─── System tray icon ─────────────────────────────────
def create_icon():
    img = Image.new('RGB', (64, 64), color=(0, 20, 40))
    draw = ImageDraw.Draw(img)
    draw.ellipse([4, 4, 60, 60], outline=(0, 212, 255), width=3)
    draw.text((20, 18), "J", fill=(0, 212, 255))
    return img

def exit_jarvis(icon, item):
    speak("Goodbye Kalyan!")
    icon.stop()
    os._exit(0)

def open_ui(icon, item):
    webbrowser.open("E:\\Jarvis\\ui\\jarvis_ui.html")

def run_tray():
    icon = pystray.Icon(
        "Jarvis",
        create_icon(),
        "Jarvis is running",
        menu=pystray.Menu(
            pystray.MenuItem("Open Jarvis UI", open_ui),
            pystray.MenuItem("Exit Jarvis", exit_jarvis)
        )
    )
    icon.run()

# ─── Start everything ─────────────────────────────────
if __name__ == "__main__":
    # Wake word in background thread
    t = threading.Thread(target=wake_word_loop, daemon=True)
    t.start()

    # System tray — keeps app alive
    run_tray()