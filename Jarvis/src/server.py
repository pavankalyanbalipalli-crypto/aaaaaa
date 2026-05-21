from flask import Flask, request, jsonify
from flask_cors import CORS
import pyttsx3
import speech_recognition as sr
import webbrowser
import datetime
import os
import threading
from google import genai

app = Flask(__name__)
CORS(app)

client = genai.Client(api_key="AIzaSyANOoC4-ZgpkLU58fYkE1fKPQlksgdN738")

jarvis_status = {"listening": False, "speaking": False, "last_command": "", "last_response": ""}

def speak(text):
    print("Jarvis: " + text)
    jarvis_status["speaking"] = True
    jarvis_status["last_response"] = text
    try:
        tts = pyttsx3.init()
        tts.setProperty('rate', 170)
        tts.say(text)
        tts.runAndWait()
        tts.stop()
    except Exception as e:
        print("Speech error: " + str(e))
    jarvis_status["speaking"] = False

def ask_gemini(question):
    try:
        prompt = f"""You are Jarvis, a personal AI assistant for Kalyan.
Answer any question clearly and helpfully in simple English.
Maximum 3 sentences for simple questions, more detail for complex ones.
Question: {question}"""
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return "Sorry I could not connect to AI brain right now."

def process_command(cmd):
    cmd = cmd.lower().strip()
    if not cmd:
        return "Please say something."

    # Time and date
    if "time" in cmd and "what" in cmd:
        return "The time is " + datetime.datetime.now().strftime("%I:%M %p")
    elif "date" in cmd and "what" in cmd:
        return "Today is " + datetime.datetime.now().strftime("%B %d, %Y")

    # Apps and browser
    elif "open youtube" in cmd:
        webbrowser.open("https://youtube.com")
        return "Opening YouTube!"
    elif "open google" in cmd:
        webbrowser.open("https://google.com")
        return "Opening Google!"
    elif "open notepad" in cmd:
        os.system("notepad")
        return "Opening Notepad!"
    elif "open calculator" in cmd:
        os.system("calc")
        return "Opening Calculator!"
    elif "open chrome" in cmd:
        os.startfile("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")
        return "Opening Chrome!"

    # Play songs
    elif "play" in cmd:
        song = cmd.replace("play", "").strip()
        webbrowser.open("https://www.youtube.com/results?search_query=" + song)
        return "Playing " + song + " on YouTube!"

    # Weather
    elif "weather" in cmd:
        city = cmd.replace("weather","").replace("in","").replace("of","").strip()
        if not city:
            city = "Hyderabad"
        webbrowser.open("https://wttr.in/" + city)
        return "Showing weather for " + city + " in your browser!"

    # Joke
    elif "joke" in cmd:
        import random
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why did the computer go to the doctor? It had a virus!",
            "What do you call a computer that sings? A Dell!",
            "Why was the math book sad? Because it had too many problems!",
            "I told my computer I needed a break. Now it wont stop sending me Kit Kat ads!"
        ]
        return random.choice(jokes)

    # Reminder
    elif "remind" in cmd:
        import threading, time
        try:
            parts = cmd.replace("remind me","").replace("reminder","").strip()
            if "in" in parts:
                mins = int(''.join(filter(str.isdigit, parts.split("in")[-1])))
                msg = parts.split("in")[0].strip()
                def remind():
                    time.sleep(mins * 60)
                    speak("Kalyan! Reminder — " + msg)
                threading.Thread(target=remind).start()
                return f"Done! I will remind you about {msg} in {mins} minutes!"
            else:
                return "Say something like — remind me to drink water in 5 minutes"
        except:
            return "Say something like — remind me to drink water in 5 minutes"

    # Shutdown / exit
    elif "shutdown" in cmd or "turn off" in cmd:
        return "Goodbye Kalyan! Shutting down now. Have a great day!"

    # EVERYTHING ELSE — Gemini answers with personality!
    else:
        return ask_gemini(cmd)

@app.route('/command', methods=['POST'])
def command():
    data = request.json
    cmd = data.get('command', '')
    jarvis_status["last_command"] = cmd
    response = process_command(cmd)
    threading.Thread(target=speak, args=(response,)).start()
    return jsonify({"response": response, "status": "ok"})

@app.route('/status', methods=['GET'])
def status():
    return jsonify(jarvis_status)

@app.route('/listen', methods=['POST'])
def listen_once():
    def do_listen():
        jarvis_status["listening"] = True
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 4000
        recognizer.pause_threshold = 1
        try:
            with sr.Microphone(device_index=1) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
            command = recognizer.recognize_google(audio, language="en-in")
            jarvis_status["last_command"] = command
            response = process_command(command.lower())
            jarvis_status["last_response"] = response
            speak(response)
        except Exception as e:
            jarvis_status["last_response"] = "Could not hear you. Try again."
        jarvis_status["listening"] = False
    threading.Thread(target=do_listen).start()
    return jsonify({"status": "listening started"})

if __name__ == '__main__':
    print("=" * 40)
    print("  Jarvis Server Running!")
    print("  Open jarvis_ui.html in Chrome")
    print("  Server: http://localhost:5000")
    print("=" * 40)
    speak("Jarvis server started. UI is ready Kalyan!")
    app.run(port=5000, debug=False)