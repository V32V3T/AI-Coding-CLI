import os
import sys
from dotenv import load_dotenv
from calling import call_function
from google import genai
from google.genai import types
from config import system_prompt
from functions.get_files_info import schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

if len(sys.argv) == 1:
    print("Error: no input provided")
    sys.exit(1)

messages = [
    types.Content(role="user", parts=[types.Part(text=sys.argv[1])])
]

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info, schema_get_file_content,
        schema_run_python_file, schema_write_file,
    ]
)

verbose = len(sys.argv) == 3 and sys.argv[2] == "--verbose"

for i in range(20):
    try:
        response = client.models.generate_content(
            model='gemini-2.0-flash-001', 
            contents=messages, 
            config=types.GenerateContentConfig(
                tools=[available_functions], 
                system_instruction=system_prompt
            ),
        )
        
        if verbose:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
        # Add AI's response to messages
        for candidate in response.candidates:
            messages.append(candidate.content)
        
        # Check if we're done
        if not response.function_calls:
            print("Final response:")
            print(response.text)
            break
        
        # Process function calls and collect responses
        function_responses = []
        for function_call_part in response.function_calls:
            function_call_result = call_function(function_call_part, verbose=verbose)
            
            if not function_call_result.parts or not getattr(function_call_result.parts[0], "function_response", None):
                raise Exception("No function_response found in result!")
            
            result_dict = function_call_result.parts[0].function_response.response
            result = result_dict.get("result", "")
            
            if verbose:
                print(f"-> {result_dict}")
            
            print(result)
            function_responses.append(function_call_result.parts[0])
        
        # Add function responses to messages
        messages.append(types.Content(role="user", parts=function_responses))
        
    except Exception as e:
        print(f"Error: {e}")
        break