import requests

def get_ollama_model_list():
    response = requests.get("http://localhost:11434/api/tags")
    models = response.json()

    return [model["name"] for model in models["models"]]