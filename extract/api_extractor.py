import requests

API_URL = "https://dummyjson.com/carts"


def extract():
    response = requests.get(API_URL)
    response.raise_for_status()
    return response.json()
