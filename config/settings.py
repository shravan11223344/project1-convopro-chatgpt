import os

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    MONGO_DB_URL: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "chat_data"
    OLLAMA_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3:latest"

    mongo_db_url: str ="mongodb://localhost:27017"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"