from Frontend.GUI import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    AnswerModifier,
    QueryModifier,
    GetAssistantStatus,
)
from Backend.Model import FirstLayerDMM
from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech
from dotenv import dotenv_values
from asyncio import run
from time import sleep
import subprocess
import threading
import json
import os
import atexit

env_vars = dotenv_values(".env")
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
DefaultMessage = f"""{Username}: Hello {Assistantname}, How are you?
{Assistantname}: Welcome {Username}. I am doing well. How may i help you?"""
subprocesses = []
Functions = [
    "open",
    "close",
    "play",
    "system",
    "content",
    "google search",
    "youtube search",
]


def cleanup_subprocesses():
    """Clean up any running subprocesses when the program exits"""
    global subprocesses
    for proc in subprocesses:
        try:
            if proc.poll() is None:  # Process is still running
                proc.terminate()  # Attempt graceful termination
                try:
                    proc.wait(
                        timeout=2
                    )  # Wait up to 2 seconds for process to terminate
                except subprocess.TimeoutExpired:
                    proc.kill()  # Force kill if it doesn't terminate gracefully
        except Exception as e:
            print(f"Error terminating subprocess: {e}")
    subprocesses.clear()


# Register the cleanup function to run when the script exits
atexit.register(cleanup_subprocesses)


def ShowDefaultChatIfNoChats():
    with open(r"Data\ChatLog.json", "r", encoding="utf-8") as File:
        if len(File.read()) < 5:
            with open(
                TempDirectoryPath("Database.data"), "w", encoding="utf-8"
            ) as file:
                file.write("")
            with open(
                TempDirectoryPath("Responses.data"), "w", encoding="utf-8"
            ) as file:
                file.write(DefaultMessage)


def ReadChatLogJson():
    with open(r"Data\ChatLog.json", "r", encoding="utf-8") as file:
        chatlog_data = json.load(file)
    return chatlog_data


def ChatLogIntegration():
    json_data = ReadChatLogJson()
    formatted_chatlog = ""
    for entry in json_data:
        if entry["role"] == "user":
            formatted_chatlog += f"User: {entry['content']}\n"
        elif entry["role"] == "assistant":
            formatted_chatlog += f"Assistant: {entry['content']}\n"
    formatted_chatlog = formatted_chatlog.replace("User", Username + " ")
    formatted_chatlog = formatted_chatlog.replace("Assistant", Assistantname + " ")

    with open(TempDirectoryPath("Database.data"), "w", encoding="utf-8") as file:
        file.write(AnswerModifier(formatted_chatlog))


def ShowChatsOnGUI():
    with open(TempDirectoryPath("Database.data"), "r", encoding="utf-8") as File:
        Data = File.read()
    if len(str(Data)) > 0:
        lines = Data.split("\n")
        result = "\n".join(lines)
        with open(TempDirectoryPath("Responses.data"), "w", encoding="utf-8") as File:
            File.write(result)


def process_query(query):
    print("DEBUG: Processing in main:", query)

    decision = FirstLayerDMM(query)
    print("DEBUG: Decision:", decision)

    # 🔥 EXIT COMMAND
    if any(d == "exit" for d in decision):
        print("DEBUG: Exit command detected")
        TextToSpeech(f"It was nice interacting with you, {Username}.")
        os._exit(0)

    print("DEBUG: Processing in main:", query)

    decision = FirstLayerDMM(query)
    print("DEBUG: Decision:", decision)

    # 🔥 IMAGE GENERATION
    if any(d.startswith("generate image") for d in decision):
        from Backend.ImageGeneration import GenerateImage

        prompt = decision[0].replace("generate image ", "")
        GenerateImage(prompt)
        return f"Generating image of {prompt}."

    # 🔥 AUTOMATION
    elif any(
        d.startswith(
            (
                "open",
                "close",
                "play",
                "system",
                "content",
                "google search",
                "youtube search",
            )
        )
        for d in decision
    ):
        run(Automation(decision))
        return "Done."

    # 🔥 REALTIME
    elif any(d.startswith("realtime") for d in decision):
        query_final = decision[0].replace("realtime ", "")
        return RealtimeSearchEngine(QueryModifier(query_final))

    # 🔥 GENERAL
    elif any(d.startswith("general") for d in decision):
        query_final = decision[0].replace("general ", "")
        return ChatBot(QueryModifier(query_final))

    else:
        return ChatBot(query)


if __name__ == "__main__":
    print("Program Started")
    GraphicalUserInterface()
