import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.prompts import *
from functions.get_files_info import *
from functions.get_file_content import *
from  functions.write_file import *
from functions.run_python_file import *

def call_function(function_call, verbose=False):
    if verbose == True:
        print(f"Calling function: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")
    function_map = {
        "get_file_content": get_file_content,
        "get_files_info": get_files_info,
        "write_file": write_file,
        "run_python_file": run_python_file,
    }
    function_name = function_call.name or ""
    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    else:
        args = dict(function_call.args) if function_call.args else {}
        args["working_directory"] = "./calculator"
        function_result = function_map[function_name](**args)
        return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
)


def main():

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    model_name = 'gemini-2.5-flash'

    avaliable_functions = types.Tool(
    function_declarations=[schema_get_files_info, schema_get_file_content, schema_write_file, schema_run_python_file],
    )
    
    if api_key == None:
        raise RuntimeError("no api key found")

    converstion_history = []
    converstion_history.append(messages[0])
    counter = 0
    for _ in range(20):
        
        function_results = []
        counter += 1
        response = (client.models.generate_content(
            model=model_name, 
            contents=messages,
            config=types.GenerateContentConfig(system_instruction=system_prompt,
                                            temperature=0,
                                            tools=[avaliable_functions]))
            )
        if response.candidates != None:
            for response_content in response.candidates:
                converstion_history.append(response_content.content)
        if response.usage_metadata == None:
            raise Exception("failed API request")
        else:
            prompt_data = {
                "prompt_tokens": response.usage_metadata.prompt_token_count,
                "respone_tokens": response.usage_metadata.candidates_token_count,
                "text": response.text,
                "function_calls": response.function_calls}
            
        if args.verbose:
                print(f"User prompt: {messages}")
                print(f"Prompt tokens: {prompt_data['prompt_tokens']}")
                print(f"Response tokens: {prompt_data['respone_tokens']}")

        if prompt_data['function_calls'] != None:
            for call in prompt_data["function_calls"]:
                function_call_result = call_function(call)
                if len(function_call_result.parts) == 0:
                    raise Exception("parts are empty")
                if function_call_result.parts[0].function_response == None:
                    raise Exception("function response is None")
                if function_call_result.parts[0].function_response == None:
                    raise Exception("function result is empty")
                function_results.append(function_call_result.parts[0])
                print(f"Calling function: {call.name}({call.args})")
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        if function_results:
            converstion_history.append(function_call_result)
        messages = converstion_history
        print(f"Response: {prompt_data['text']}")
        if prompt_data["function_calls"] == None:
            break
    if counter >= 20:
        exit(1)

    


    

    

if __name__ == "__main__":
    main()
