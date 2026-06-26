from typing import List
from math import prod
import requests

def add(numbers: List[int]) -> int:
    return sum(numbers)

def subtract(numbers: List[int]) -> int:
    numbers = [-1* number for number in numbers]
    return sum(numbers)

def multiply(numbers: List[int]) -> int:
    return prod(numbers)

def divide(numbers: List[int], divisor: int) -> float:
    return [number / divisor for number in numbers if number != 0]

def power(numbers: List[int], base: int) -> int:
    return [number ** base for number in numbers]

def get_weather(city: str) -> str:
    WEATHER_API_KEY = "54f44dbf5f56424db78220753261501"
    weather_api_url = "http://api.weatherapi.com/v1/current.json?key=54f44dbf5f56424db78220753261501&aqi=yes"
    headers = {
        "Accept": "application/json",
        "key": WEATHER_API_KEY
    }
    response = requests.get(weather_api_url,params={"q":city,"aqi":"yes"},headers=headers)
    headers = response.headers
    if response.status_code != 200:
        return f"Error: {response.status_code}"
    data = response.json()
    return data