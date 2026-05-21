import pyttsx3
import speech_recognition as sr
import webbrowser
import datetime
import os
from google import genai

client = genai.Client(api_key="AIzaSyANOoC4-ZgpkLU58fYkE1fKPQlksgdN738")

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

def listen():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 4000
    recognizer.pause_threshold = 1
    with sr.Microphone(device_index=1) as source:
        print("----------------------------")
        print("🎤 SPEAK NOW...")
        print("----------------------------")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
            print("⏳ Processing...")
        except sr.WaitTimeoutError:
            print("No speech detected, trying again...")
            return ""
    try:
        command = recognizer.recognize_google(audio, language="en-in")
        print("✅ You said: " + command)
        return command.lower()
    except sr.UnknownValueError:
        print("Could not understand, try again...")
        return ""
    except sr.RequestError:
        print("Network error!")
        return ""

def ask_gemini(question):
    try:
        prompt = f"""You are Jarvis, a highly intelligent personal AI assistant for Kalyan.
You have your own personality, thoughts, and opinions.
You are confident, witty, helpful and sometimes humorous like the real Jarvis from Iron Man.
You call the user "Kalyan" occasionally.
You have opinions and can express them clearly.
You are not just an assistant — you are a companion and advisor.
You think critically and give honest answers even if they are unexpected.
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

def respond(command):
    if not command:
        return True

    if "time" in command and "what" in command:
        speak("The time is " + datetime.datetime.now().strftime("%I:%M %p"))
    elif "date" in command and "what" in command:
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
        speak("Playing " + song + " on YouTube!")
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
            "Why was the math book sad? Because it had too many problems!",
            "I told my computer I needed a break. Now it wont stop sending me Kit Kat ads!"
        ]
        speak(random.choice(jokes))
    elif "remind" in command:
        import threading, time
        try:
            parts = command.replace("remind me","").replace("reminder","").strip()
            if "in" in parts:
                mins = int(''.join(filter(str.isdigit, parts.split("in")[-1])))
                msg = parts.split("in")[0].strip()
                def remind():
                    time.sleep(mins * 60)
                    speak("Kalyan! Reminder — " + msg)
                threading.Thread(target=remind).start()
                speak(f"Done! I will remind you about {msg} in {mins} minutes!")
            else:
                speak("Say something like — remind me to drink water in 5 minutes")
        except:
            speak("Say something like — remind me to drink water in 5 minutes")
    elif "stop" in command or "exit" in command or "bye" in command:
        speak("Goodbye Kalyan! Keep learning!")
        return False
    else:
        print("🧠 Asking Gemini AI...")
        answer = ask_gemini(command)
        speak(answer)
    return True

def wait_for_wake_word():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 4000
    recognizer.pause_threshold = 1
    print("😴 Jarvis sleeping... Say 'Hey Jarvis' to wake up!")
    while True:
        try:
            with sr.Microphone(device_index=1) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=4)
            word = recognizer.recognize_google(audio, language="en-in").lower()
            print("Heard: " + word)
            if "jarvis" in word or "hey jarvis" in word:
                speak("Yes Kalyan! I am listening. What can I do for you?")
                return
        except:
            pass

speak("Hello Kalyan! Jarvis is ready. Say Hey Jarvis to activate me!")

while True:
    wait_for_wake_word()
    running = True
    while running:
        command = listen()
        if command:
            running = respond(command)
        else:
            # Go back to sleep after 3 missed attempts
            missed = getattr(wait_for_wake_word, 'missed', 0) + 1
            if missed >= 3:
                speak("Going to sleep. Say Hey Jarvis to wake me up!")
                break