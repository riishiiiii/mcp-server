from langgraph.graph import StateGraph, END
from typing import TypedDict
import httpx
import os

API_KEY = "4685c86f5cf6dbbec5be2b28a12cbf3d"


class AgentState(TypedDict):
    city: str
    weather: str


async def get_weather(state: AgentState):
    city = state.get("city", "Ahmedabad")

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    async with httpx.AsyncClient() as client:
        res = await client.get(url)
        data = res.json()

    if res.status_code != 200:
        return {
            "weather": f"Could not fetch weather for {city}"
        }

    temp = data["main"]["temp"]
    humidity = data["main"]["humidity"]
    desc = data["weather"][0]["description"]

    return {
        "weather": f"{city}: {temp}°C, {desc}, humidity {humidity}%"
    }


graph = StateGraph(AgentState)

graph.add_node("weather", get_weather)
graph.set_entry_point("weather")
graph.add_edge("weather", END)

agent = graph.compile()