import argparse
import os
from dotenv import load_dotenv
from google import genai

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("api_key_not_found")

    client = genai.Client(api_key=api_key)
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()
    prompt = args.user_prompt

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    if response.usage_metadata is None:
        raise RuntimeError("failed API request")

    print(f"""User prompt: {prompt}
Prompt tokens: {response.usage_metadata.prompt_token_count}
Response tokens: {response.usage_metadata.candidates_token_count}
Response:
{response.text}""")

if __name__ == "__main__":
    main()
