from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values
from Memory import get_all_memory, remember, forget

env_vars = dotenv_values(".env")

Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

client = Groq(api_key=GroqAPIKey)

messages = []


System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***
"""

SystemChatBot = [
    {"role": "system", "content": System},
]

try:
    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f)
except FileNotFoundError:
    with open(r"Data\ChatLog.json", "w") as f:
        dump([], f)


def RealtimeInformation():
    current_date_time = datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%D")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")

    data = f"please use this real-time information if needed,\n"
    data += f"Day: {day}\nDate: {date}\nMonth: {month}\nYear: {year}\n"
    data += f"time: {hour} hours: {minute} minutes: {second} seconds.\n"
    return data


def AnswerModifier(Answer):
    lines = Answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer


def ChatBot(Query):
    """this function sends the user's query to the chatbot and retuns the AI'S response."""

    try:

        with open(r"Data\ChatLog.json", "r") as f:
            messages = load(f)

        query_lower = Query.lower().strip()

        # -------------------------------
        # Forget Memory
        # -------------------------------

        if query_lower.startswith("forget my "):

            try:
                key = Query[10:].strip().lower()

                if forget(key):
                    return f"Okay macha, I forgot your {key}."

                return f"I don't remember any {key}."

            except Exception as e:
                print("Forget Error:", e)

        # -------------------------------
        # Show All Memories
        # -------------------------------

        if query_lower == "what do you know about me":

            memory = get_all_memory()

            if not memory:
                return "I don't know anything about you yet."

            response = "I know the following about you:\n\n"

            for key, value in memory.items():
                response += f"Your {key} is {value}.\n"

            return response

        # -------------------------------
        # Automatic Memory Saving
        # -------------------------------

        query_lower = Query.lower().strip()

        if query_lower.startswith("remember my ") and " is " in query_lower:

            try:
                content = Query[12:]

                parts = content.split(" is ", 1)

                if len(parts) == 2:
                    key = parts[0].strip().lower()
                    value = parts[1].strip()

                    existing = get_all_memory()

                    if key in existing:
                        old_value = existing[key]

                        remember(key, value)

                        return (
                            f"Okay macha, updating your {key} "
                            f"from {old_value} to {value}."
                        )

                    remember(key, value)

                    return f"Okay macha, I'll remember that. " f"Your {key} is {value}."

            except Exception as e:
                print("Memory Save Error:", e)

        memory = get_all_memory()

        messages.append({"role": "user", "content": f"{Query}"})

        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=(
                SystemChatBot
                + [
                    {
                        "role": "system",
                        "content": f"""
            User Memory:
            {memory}

            Use this information whenever the user asks about themselves.
            If information exists in memory, answer using it.
            If the user tells you to remember something, acknowledge it naturally.
            """,
                    }
                ]
                + [{"role": "system", "content": RealtimeInformation()}]
                + messages
            ),
            max_tokens=1024,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None,
        )
        Answer = ""

        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.replace("</s>", "")

        messages.append({"role": "assistant", "content": Answer})

        with open(r"Data\ChatLog.json", "w") as f:
            dump(messages, f, indent=4)

        return AnswerModifier(Answer=Answer)

    except Exception as e:
        print(f"Error: {e}")
        return "Sorry macha, my brain is having trouble right now."


if __name__ == "__main__":
    while True:
        user_input = input("Enter your Question:")
        print(ChatBot(user_input))
