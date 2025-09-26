import os
import sys
import time
from dotenv import load_dotenv
from google import genai
from google.genai.types import (
    GenerateContentResponse,
    Content,
    Part,
    GenerateContentConfig,
    Tool,
    FunctionCall,
)
from google.genai.errors import ServerError
from functions.get_file_content import schema_get_file_content
from functions.get_files_info import schema_get_files_info
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from system_prompt import SYSTEM_PROMPT
from call_function import call_function

_ = load_dotenv()
api_key: str | None = os.environ.get("GEMINI_API_KEY")
client: genai.Client = genai.Client(api_key=api_key)

available_functions: Tool = Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]
)


def generate_content_and_update_messages(
    messages: list[Content], verbose_flag: bool
) -> list[Content]:
    max_retries = 3
    response: GenerateContentResponse | None = None

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT, tools=[available_functions]
                ),
            )
            break
        except ServerError as e:
            if attempt < max_retries - 1:
                print(
                    f"Model overloaded, retrying in 2 seconds... (attempt {attempt + 1}/{max_retries})"
                )
                time.sleep(2)
            else:
                print(f"API Error: {e}")
                raise RuntimeError("Failed to get response after retries")

    if response is None:
        raise RuntimeError("Failed to get response after retries")

    if verbose_flag:
        print("\n----User inputs----")
        print(f"Last message: {messages[0].parts}")
        if response.usage_metadata:
            print("Prompt tokens:", response.usage_metadata.prompt_token_count)
            print("Response tokens:", response.usage_metadata.candidates_token_count)
        else:
            print("No response metadata")

    updated_messages: list[Content] = messages + [
        candidate.content
        for candidate in response.candidates or []
        if candidate.content
    ]

    return updated_messages


def main() -> None:
    if len(sys.argv) < 2:
        _ = sys.stderr.write("Error processing arguments\n")
        sys.exit(1)

    try:
        verbose_flag: bool = True if sys.argv[2] == "--verbose" else False
    except IndexError:
        verbose_flag = False

    user_prompt: str = sys.argv[1]
    messages: list[Content] = [
        Content(role="user", parts=[Part(text=user_prompt)]),
    ]

    counter: int = 0
    while counter < 20:
        # generate content using the LLM
        messages = generate_content_and_update_messages(
            messages=messages, verbose_flag=verbose_flag
        )
        counter += 1

        # get the last message in the conversation
        last_message: Content = messages[-1]
        assert last_message.parts, "Error: last message is empty"

        # handle the function call if there is one
        if last_message.parts[0].function_call:
            function_call: FunctionCall = last_message.parts[0].function_call
            function_call_result: Content = call_function(
                function_call_part=function_call, verbose=verbose_flag
            )

            try:
                if (
                    function_call_result.parts
                    and function_call_result.parts[0].function_response
                ):
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )
                else:
                    print("Error: No function response")
            except Exception:
                raise ValueError("Error with function response")

            messages.append(function_call_result)

        # if the last message's content is text, we exit the loop
        elif last_message.parts[0].text:
            print("Final response:\n", last_message.parts[0].text)
            return

        # if it's another type of response we have a problem
        else:
            raise ValueError("Model return the wrong response type")

    print("Loop ran out of iterations:\n")
    return


if __name__ == "__main__":
    main()
