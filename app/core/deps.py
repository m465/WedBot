import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

# Singleton instance (created once when the app starts)
_openai_client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_openai_client() -> AsyncOpenAI:
    """
    Dependency Injection provider.
    FastAPI will call this to get the client.
    """
    return _openai_client