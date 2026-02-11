import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
OPENAI_TEMPERATURE = 0.2

DEMO_MODE = not OPENAI_API_KEY or OPENAI_API_KEY == "sk-your-api-key-here"
