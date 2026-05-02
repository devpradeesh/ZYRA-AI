from googlesearch import search
from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values
import requests

env_vars = dotenv_values(".env")
SerperAPIKey = env_vars.get("SerperAPIKey")
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")
client = Groq(api_key=GroqAPIKey)

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which has real-time up-to-date information from the internet.
*** Provide Answers In a Professional Way, make sure to add full stops, commas, question marks, and use proper grammar.***
*** Just answer the question from the provided data in a professional way. ***"""

try:
    with open(r"Data\chatLog.json", "r") as f:
        messages = load(f)

except:
    with open(r"Data\ChatLog.json", "w") as f:
        dump([], f)


def duckduckgoSearch(query):
    url = "https://api.duckduckgo.com/"
    params = {"q": query, "format": "json"}

    res = requests.get(url, params=params).json()
    abstract = res.get("AbstractText", "")

    if abstract:
        return f"Instant answer from DuckDuckGo:\n{abstract}"
    else:
        return ""


SerperAPIKey = env_vars.get("SerperAPIKey")


def googleSearch(query):
    url = "https://google.serper.dev/search"

    payload = {"q": query, "num": 5}
    headers = {"X-API-KEY": SerperAPIKey, "Content-Type": "application/json"}

    response = requests.post(url, json=payload, headers=headers)
    data = response.json()

    Answer = f"Search results for '{query}':\n[start]\n"

    organic_results = data.get("organic", [])

    # ✅ If Serper gives results
    if organic_results:
        for res in organic_results:
            title = res.get("title", "")
            snippet = res.get("snippet", "")
            link = res.get("link", "")
            Answer += f"Title: {title}\nDescription: {snippet}\nLink: {link}\n\n"

        Answer += "[end]"
        return Answer

    # 🔁 Fallback to DuckDuckGo
    ddg = duckduckgoSearch(query)
    if ddg:
        return ddg

    # ❌ If both fail
    return "No search results found."


def AnswerModifier(Answer):
    lines = Answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer


SystemChatBot = [
    {"role": "system", "content": System},
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello! How can I help you?"},
]


def Information():
    data = ""
    current_date_time = datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%D")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")
    data += f"Use this real-time information if needed,\n"
    data += f"Day: {day}\n"
    data += f"Date: {date}\n"
    data += f"Month: {month}\n"
    data += f"Year: {year}\n"
    data += f"Time: {hour} hours: {minute} minutes: {second} seconds.\n"
    return data


def RealtimeSearchEngine(prompt):
    global SystemChatBot, messages

    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f)
    messages.append({"role": "user", "content": f"{prompt}"})

    SystemChatBot.append({"role": "system", "content": googleSearch(prompt)})

    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=SystemChatBot
        + [{"role": "system", "content": Information()}]
        + messages,
        max_tokens=2048,
        top_p=1,
        stream=True,
        stop=None,
    )

    Answer = ""
    for chunk in completion:
        if chunk.choices[0].delta.content:
            Answer += chunk.choices[0].delta.content

    Answer = Answer.strip().replace("</s>", "")
    messages.append({"role": "assistant", "content": Answer})

    with open(r"Data\ChatLog.json", "w") as f:
        dump(messages, f, indent=4)

    SystemChatBot.pop()
    return AnswerModifier(Answer=Answer)


if __name__ == "__main__":
    while True:
        prompt = input("Enter your query: ")
        print(RealtimeSearchEngine(prompt))
