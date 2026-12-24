import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)

is_stdio = os.getenv("IS_STDIO", "True")
OPEN_AI_KEY = os.getenv("OPEN_AI_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
GIGACHAT_CREDENTIALS = os.getenv("GIGACHAT_CREDENTIALS")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gigachat").strip().lower()
