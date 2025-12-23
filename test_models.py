from google import genai

# REPLACE WITH YOUR NEW KEY
client = genai.Client(api_key="AIzaSyCDl53-IGV_deQiqccA1Ed4phvJmAIY1CQ") 

print("Checking available models...")
try:
    for model in client.models.list():
        print(f"FOUND: {model.name}")
except Exception as e:
    print(f"Error listing models: {e}")