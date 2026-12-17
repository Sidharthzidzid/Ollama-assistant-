import os
import asyncio
import speech_recognition as sr
import requests
import webbrowser
import datetime
import yt_dlp
import vlc
from gtts import gTTS
import playsound
import json

# Function to convert text to speech using gTTS
async def speak(text, lang='en-IN'):
    try:
        tts = gTTS(text=text.replace("*", ""), lang=lang)
        tts.save("output.mp3")
        playsound.playsound("output.mp3")
        os.remove("output.mp3")
    except Exception as e:
        print(f"Speech error: {e}")

async def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening for wake word...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = recognizer.listen(source, timeout=3)
            command = recognizer.recognize_google(audio).lower()
            print(f"You said: {command}")
            return command
        except (sr.UnknownValueError, sr.RequestError, sr.WaitTimeoutError):
            return ""

async def get_weather(location):
    apiKey = os.getenv("VISUAL_CROSSING_API_KEY")
    if not apiKey:
        await speak("Weather API key is not configured.")
        return
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{location}?unitGroup=metric&key={apiKey}"
    try:
        response = requests.get(url)
        weather_data = response.json()
        temperature = weather_data['days'][0]['temp']
        description = weather_data['days'][0]['description']
        await speak(f"The current temperature in {location} is {temperature} degrees Celsius with {description}.")
    except Exception as e:
        await speak(f"I couldn't retrieve the weather information for {location}. Error: {e}")

async def get_news(city):
    apiKey = os.getenv("NEWS_API_KEY")
    if not apiKey:
        await speak("News API key is not configured.")
        return
    url = f'https://newsapi.org/v2/everything?q={city}&apiKey={apiKey}'
    try:
        response = requests.get(url)
        articles = response.json().get('articles', [])[:3]
        if articles:
            await speak(f"Here are the top news headlines for {city}:")
            for idx, article in enumerate(articles, start=1):
                await speak(f"News {idx}: {article['title']}. Here's more: {article['description']}")
        else:
            await speak(f"Sorry, I couldn't find news for {city}.")
    except Exception as e:
        await speak(f"I couldn't retrieve the news information. Error: {e}")

 #Ask LLaMA 3.2 running via Ollama
async def ask_ollama(prompt, model="llama3.2"):
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=60
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "").strip()
    except Exception as e:
        return f"Error talking to Ollama: {e}"

# Modified get_response to use Ollama
async def get_response(user_input):
    if not user_input.strip():
        return "I didn't catch that. Please say it again."
    reply = await ask_ollama(user_input)
    return reply

async def handle_commands():
    while True:
        command = await listen()
        print(f"Recognized command: {command}")
        if not command.strip():
            print("Didn't recognize any command. Please repeat.")
            continue

        if "time" in command:
            now = datetime.datetime.now().strftime("%I:%M %p")
            await speak(f"The time is {now}")
        elif "date" in command:
            now = datetime.datetime.now().strftime("%d, %B , %Y")
            await speak(f"Today is {now}")
        elif "search" in command:
            search = command.replace("search", "").strip()
            webbrowser.open(f"https://www.google.com/search?q={search}")
            await speak(f"Here are the search results for {search}")
        elif "weather" in command:
            await speak("Which location's weather would you like to know?")
            location = await listen()
            if location:
                await get_weather(location)
        elif "news" in command:
            await speak("Please tell me your city for the latest news.")
            city = await listen()
            if city:
                await get_news(city)
        elif "open" in command:
            await handle_open_commands(command)
        elif "play music" in command:
            await play_music()
        elif "sleep" in command or "exit" in command:
            await speak("Goodbye! It was nice talking to you.")
            break
        else:
            ai_response = await get_response(command)
            await speak(ai_response)

async def handle_open_commands(command):
    websites = {
        "youtube": "https://www.youtube.com",
        "instagram": "https://www.instagram.com",
        "x": "https://www.x.com",
        "discord": "https://www.discord.com",
        "facebook": "https://www.facebook.com",
        "google": "https://www.google.com",
        "whatsapp": "https://web.whatsapp.com",
        "gmail": "https://mail.google.com",
        "drive": "https://drive.google.com",
        "classroom": "https://classroom.google.com",
        "meet": "https://meet.google.com",
        "zoom": "https://zoom.us",
        "teams": "https://teams.microsoft.com",
        "outlook": "https://outlook.live.com",
        "calendar": "https://calendar.google.com",
        "maps": "https://www.google.com/maps",
        "github": "https://github.com",
        "stackoverflow": "https://stackoverflow.com",
        "wikipedia": "https://www.wikipedia.org",
        "amazon": "https://www.amazon.com",
        "flipkart": "https://www.flipkart.com",
        "snapdeal": "https://www.snapdeal.com",
        "paytm": "https://www.paytm.com",
        "shopify": "https://www.shopify.com",
        "twitter": "https://www.twitter.com",
        "linkedin": "https://www.linkedin.com",
        "netflix": "https://www.netflix.com",
        "prime": "https://www.primevideo.com",
        "hotstar": "https://www.hotstar.com",
        "disney": "https://www.disneyplus.com",
        "spotify": "https://www.spotify.com",
        "apple music": "https://music.apple.com",
        "soundcloud": "https://www.soundcloud.com",
        "telegram": "https://web.telegram.org",
        "pinterest": "https://www.pinterest.com",
    }

    for site, url in websites.items():
        if site in command:
            webbrowser.open(url)
            await speak(f"Opening {site.capitalize()}")
            return

async def play_music():
    await speak("Which song would you like to play?")
    search = await listen()
    if not search:
        await speak("I couldn't hear the song name. Please try again.")
        return

    print(f'\nFetching for: {search.title()} on YouTube.')
    x = Youtube_mp3()
    x.url_search(search, max_search=5)
    await x.play_media(1)

class Youtube_mp3():
    def __init__(self):
        self.dict = {}
        self.dict_names = {}
        self.player = None

    def url_search(self, search_string, max_search):
        ydl_opts = {'quiet': True, 'default_search': f'ytsearch{max_search}'}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(search_string, download=False)
            videos = info['entries'] if 'entries' in info else [info]

            for i, video in enumerate(videos, start=1):
                self.dict[i] = video['url']
                self.dict_names[i] = video['title']

    async def play_media(self, num):
        if int(num) in self.dict:
            url = self.dict[int(num)]
            title = self.dict_names[num]
            await speak(f"Playing {title}")
            self.player = vlc.MediaPlayer(url)
            print(f"Playing: {title}")
            self.player.play()
            await self.control_music()

    async def control_music(self):
        while True:
            command = await listen()
            if "stop" in command:
                self.player.stop()
                await speak("Music stopped.")
                break
            elif "pause" in command:
                self.player.pause()
                await speak("Music paused.")
            elif "resume" in command or "play" in command:
                self.player.play()
                await speak("Resuming music.")

async def main():
    await speak("Starting Luna Assistant. Say 'luna' to wake me up.")
    while True:
        command = await listen()
        if "luna" in command:
            await speak("Hello, how can I assist you?")
            await handle_commands()

if __name__ == "__main__":
    asyncio.run(main())
