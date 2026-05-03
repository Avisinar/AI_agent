import argparse
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("api_key_not_found")
    client = genai.Client(api_key=api_key)
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    
    reached_max_iterations = False
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], 
                system_instruction=system_prompt
            ),
        )
        if response.usage_metadata is None:
            raise RuntimeError("failed API request")
        
        for candidate in response.candidates:
            messages.append(candidate.content)
        
        if response.function_calls:
            function_results = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)
                if not function_call_result.parts:
                    raise RuntimeError("No parts in function call result")
                function_response = function_call_result.parts[0].function_response
                if function_response is None:
                    raise RuntimeError("function_response is None")
                response_data = function_response.response
                if response_data is None:
                    raise RuntimeError("response is None")
                function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_response.response}")
            
            messages.append(types.Content(role="user", parts=function_results))
        else:
            print(f"Final response:\n{response.text}")
            break
    else:
        reached_max_iterations = True
    
    if reached_max_iterations:
        print("Warning: Reached maximum number of iterations (20) without a final response.")
        raise SystemExit(1)
        
if __name__ == "__main__":
    main()
