from google import genai
import os
from dotenv import load_dotenv


load_dotenv()
# REPLACE WITH YOUR NEW KEY
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) 

print("Checking available models...")
try:
    for model in client.models.list():
        print(f"FOUND: {model.name}")
except Exception as e:
    print(f"Error listing models: {e}")