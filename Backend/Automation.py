from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import os
import requests
import keyboard
import asyncio
import re
import shutil

env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")
Username = env_vars.get("Username", "User")
classes = [
    "zCubwf",
    "hgkElc",
    "LTKOO sY7ric",
    "Z0LcW",
    "gsrt vk_bk FzvWSb YwPhnf",
    "pclqee",
    "tw-Data-text tw-text-small tw=ta",
    "IZ6rdc",
    "O5uR6d LTKOO",
    "vlzY6d",
    "webanswers-webanswers_table_webanswewers-table",
    "dDoNo ikb4Bb gsrt",
    "sXLaOe",
    "LWkfKe",
    "VQF4g",
    "qv3Wpe",
    "Kno-rdesc",
    "kno-rdesc",
    "SPZz6b",
]

useragent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.75 Safari/537.36"
client = Groq(api_key=GroqAPIKey)
professional_responses = [
    "Your satisfaction is my top priority. feel free to reach out if there's anything else i can help you with.",
    "I'm at your service for any additional questions or support you may need-don't hesitate to ask.",
]

messages = []

SystemChatBot = [
    {
        "role": "system",
        "content": f"""
You are a professional content writer assistant for {Username}.
Your task is to generate high-quality letters, code, applications,
essays, notes, songs, poems, and other written content.
Always write clearly, creatively, and professionally.
""",
    }
]


def GoogleSeach(Topic):
    search(Topic)
    return True


def Content(Topic):

    def OpenNotepad(File):
        subprocess.Popen(["notepad.exe", File])

    def ContentWriterAI(prompt):
        messages.append({"role": "user", "content": prompt})

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=SystemChatBot + messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
        )

        answer = ""

        for chunk in completion:
            if chunk.choices[0].delta.content:
                answer += chunk.choices[0].delta.content

        answer = answer.replace("</s>", "")
        messages.append({"role": "assistant", "content": answer})
        return answer

    # Clean topic for filename
    clean_name = re.sub(r"[^a-zA-Z0-9]", "", Topic.lower())

    contentByAI = ContentWriterAI(Topic)

    file_path = rf"Data\{clean_name}.txt"

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(contentByAI)

    OpenNotepad(file_path)
    return True


def YouTubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}"
    webbrowser.open(Url4Search)
    return True


def PlayYoutube(query):
    playonyt(query)
    return True


import os
import subprocess
import webbrowser


def OpenApp(app_name: str):
    app = app_name.lower().strip()

    # Known app paths - using generic names that work across systems
    APP_PATHS = {
        "chrome": "C:\Program Files\Google\Chrome\Application\chrome.exe",
        "vs code": "C:\\Users\\admin\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe",
        "notepad": "%windir%\system32\notepad.exe",
        "calculator": "calc.exe",
        "paint": "%windir%\system32\mspaint.exe",
        "cmd": "%windir%\system32\cmd.exe",
        "explorer": "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "vlc": "C:\Program Files (x86)\VideoLAN\VLC\vlc.exe",
    }

    try:
        # 1️⃣ If app path known → open directly
        if app in APP_PATHS:
            subprocess.Popen(APP_PATHS[app])
            print(f"✅ Opened {app_name}")
            return True

        # 2️⃣ Try opening by system command (works for many apps)
        subprocess.Popen(app)
        print(f"✅ Opened {app_name} using system command")
        return True

    except Exception:
        # 3️⃣ Final fallback → open Google search
        print(f"🌐 App not found locally. Opening in browser...")
        webbrowser.open(f"https://www.google.com/search?q={app_name}")
        return True


def CloseApp(app_name: str):
    app = app_name.lower().strip()

    PROCESS_NAMES = {
        "chrome": "chrome.exe",
        "vs code": "code.exe",
        "notepad": "notepad.exe",
        "paint": "mspaint.exe",
        "calculator": "calc.exe",
        "cmd": "cmd.exe",
        "explorer": "explorer.exe",
    }

    try:
        if app in PROCESS_NAMES:
            os.system(f"taskkill /f /im {PROCESS_NAMES[app]}")
            print(f"❌ Closed {app_name}")
            return True

        # fallback: try closing by name directly
        os.system(f"taskkill /f /im {app}.exe")
        return True

    except Exception as e:
        print("Failed to close:", e)
        return False


def System(command):

    def mute():
        keyboard.press_and_release("volume mute")

    def unmute():
        keyboard.press_and_release("volume mute")

    def volume_up():
        keyboard.press_and_release("volume up")

    def volume_down():
        keyboard.press_and_release("volume down")

    if command == "mute":
        mute()
    elif command == "unmute":
        unmute()
    elif command == "volume_up":
        volume_up()
    elif command == "volume_down":
        volume_down()

    return True


async def TranslateAndExecute(commands: list[str]):

    funcs = []
    for command in commands:
        if command.startswith("open"):

            if "open it" in command:
                pass
            if "open file" == command:
                pass
            else:
                fun = asyncio.to_thread(OpenApp, command.removeprefix("open"))
                funcs.append(fun)
        elif command.startswith("general"):
            pass
        elif command.startswith("realtime"):
            pass
        elif command.startswith("close"):
            fun = asyncio.to_thread(CloseApp, command.removeprefix("close"))
            funcs.append(fun)

        elif command.startswith("play "):
            fun = asyncio.to_thread(PlayYoutube, command.removeprefix("play "))
            funcs.append(fun)
        elif command.startswith("content "):
            fun = asyncio.to_thread(Content, command.removeprefix("content "))
            funcs.append(fun)
        elif command.startswith("google search "):
            fun = asyncio.to_thread(GoogleSeach, command.removeprefix("google search "))
            funcs.append(fun)
        elif command.startswith("system"):
            fun = asyncio.to_thread(System, command.removeprefix("system "))
            funcs.append(fun)
        elif command.startswith("youtube search "):
            fun = asyncio.to_thread(
                YouTubeSearch, command.removeprefix("youtube search ")
            )
            funcs.append(fun)
        else:
            print(f" No Function Found. for {command}")

    results = await asyncio.gather(*funcs)
    for result in results:
        if isinstance(result, str):
            yield result
        else:
            yield result


async def Automation(commands: list[str]):

    async for result in TranslateAndExecute(commands):
        pass
    return True


if __name__ == "__main__":
    commands = []
    asyncio.run(Automation(commands))
