
# Install dependencies

import os
import requests
from datetime import datetime
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

# Load environment variables
load_dotenv()

# -------------------- TOOL 1: WEATHER --------------------
@tool
def get_weather(city: str) -> str:
    """Get current weather for a city."""
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return "Missing OPENWEATHER_API_KEY in your .env file."

    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": "metric"}
    try:
        response = requests.get(url, params=params, timeout=15)
    except requests.RequestException as e:
        return f"Network error while calling OpenWeather: {e}"

    if response.status_code == 200:
        data = response.json()
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        hum = data["main"]["humidity"]
        return f"Weather in {city}: {temp}°C, {desc}, Humidity: {hum}%"

    if response.status_code == 404:
        return f"City not found: {city}"

    return f"Sorry, could not get weather for {city} (HTTP {response.status_code})"


# -------------------- TOOL 2: SYSTEM TIME --------------------
@tool
def get_system_time() -> str:
    """Get current system (local machine) date & time."""
    now = datetime.now()
    return f"Current system time: {now.strftime('%Y-%m-%d %H:%M:%S')}"


# Initialize Gemini with tools
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
).bind_tools([get_weather, get_system_time])


def chat(user_question: str) -> str:
    """Process user question and return answer."""

    print("Analyzing question with llm...")

    response = llm.invoke(user_question)

    print(f"LLM response to the question: {response}")

    # If tool is needed
    if getattr(response, "tool_calls", None):
        tool_call = response.tool_calls[0]
        tool_name = tool_call["name"]
        tool_args = tool_call.get("args", {}) or {}

        if tool_name == "get_weather":
            weather_result = get_weather.invoke(tool_args)
            tool_output = weather_result

        elif tool_name == "get_system_time":
            time_result = get_system_time.invoke({})
            tool_output = time_result

        else:
            tool_output = f"Unknown tool requested by model: {tool_name}"

        # Get final response with tool data
        messages = [
            HumanMessage(content=user_question),
            AIMessage(content="", tool_calls=response.tool_calls),
            ToolMessage(content=tool_output, tool_call_id=tool_call["id"])
        ]

        print (messages)
        
        final = llm.invoke(messages)
        return final.content

    return response.content


def main():
    print("Weather + System Time Chatbot")
    print("Ask about weather in any city or ask for system time!")
    print("Type 'quit' to exit\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ["quit", "exit", "bye"]:
            print("Chatbot: Goodbye! 👋")
            break

        try:
            print(f"Chatbot: {chat(user_input)}\n")
        except Exception as e:
            print(f"Chatbot: Error: {str(e)}\n")


if __name__ == "__main__":
    main()
