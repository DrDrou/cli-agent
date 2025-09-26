from google.genai.types import Content


def generate_content(messages: list[Content]):
    response: GenerateContentResponse = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT, tools=[available_functions]
        ),
    )

    functions_calls: list[FunctionCall] | None = response.function_calls
    if functions_calls:
        for function_call in functions_calls:
            print(f"Calling function: {function_call.name}({function_call.args})")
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
    else:
        print("response", response.text, "\n")

    if verbose_flag:
        print(f"User prompt: {user_prompt}")
        if response.usage_metadata:
            print("Prompt tokens:", response.usage_metadata.prompt_token_count)
            print("Response tokens:", response.usage_metadata.candidates_token_count)
        else:
            print("No response metadata")
