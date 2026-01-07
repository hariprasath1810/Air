from dotenv import load_dotenv
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    google_api_key: str = ""
    class Config:
        env_file = ".env"

print("--- DIAGNOSTIC START ---")
print(f"Current CWD: {os.getcwd()}")
print(f"File exists .env: {os.path.exists('.env')}")

# Try manual load
load_dotenv()
manual_key = os.getenv("GOOGLE_API_KEY")
print(f"Manual load GOOGLE_API_KEY present: {bool(manual_key)}")
if manual_key:
    print(f"Manual key start: {manual_key[:5]}...")

# Try pydantic load
try:
    s = Settings()
    print(f"Pydantic GOOGLE_API_KEY present: {bool(s.google_api_key)}")
    if s.google_api_key:
         print(f"Pydantic key start: {s.google_api_key[:5]}...")
except Exception as e:
    print(f"Pydantic error: {e}")

print("--- DIAGNOSTIC END ---")
