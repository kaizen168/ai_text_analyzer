import os
import json
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
# Get API key from .env
API_KEY = os.getenv("OPENAI_API_KEY")
# Debug print
# print("API KEY:", API_KEY)

if not API_KEY:
    raise Exception("API key not found. Set OPENAI_API_KEY.")

#1 Get user input
def get_user_input():
    text = input("Enter text to analyze: ")
    return text
#2 Call OpenAI API
def call_llm(text):
    url = "https://api.openai.com/v1/chat/completions"

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }

    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a financial risk analysis engine. "
                    "Return structured JSON only."
                )
            },
            {
                "role": "user",
                "content": (
                    f"""
                    Analyze the following business text and return JSON with this exact format:

                    {{
                    "risk_level": "Low | Medium | High",
                    "key_risks": [list of main risk factors],
                    "positive_signals": [list of positive indicators],
                    "confidence_score": number between 0 and 1
                    }}

                    Text:
                    {text}
                    """
                 )
            }
        ]
    }
    response = requests.post(url, headers=headers, json=payload)
    data = response.json()
    print("\nFULL API RESPONSE:\n")
    print(json.dumps(data, indent=2))

    # Safe error handling
    if "error" in data:
        print("API Error:", data["error"]["message"])
        return None
    else:
        raw_output = data["choices"][0]["message"]["content"]

        try:
            structured_output = json.loads(raw_output)
            return structured_output
        except json.JSONDecodeError:
            print("⚠ Model did not return valid JSON.")
            print(raw_output)
            return None
               
        #print("\nRaw model output:\n")
        #print(raw_output)

#3 Save output to file
def save_output(data):
    with open("analysis.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    print("Analysis saved to analysis.json")

#4 Main controller
def main():
    user_text = get_user_input()
    result = call_llm(user_text)

    if result:
        print("\n--- STRUCTURED ANALYSIS ---\n")
        print(json.dumps(result, indent=2))
        save_output(result)

# Run program
if __name__ == "__main__":
    main()