import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai.chats import GenerateContentResponse
from google.genai import types

_ = load_dotenv()
api_key: str | None = os.environ.get("GEMINI_API_KEY")
client: genai.Client = genai.Client(api_key=api_key)


def main():
    if len(sys.argv) <= 1:
        _ = sys.stderr.write("Error processing arguments\n")
        sys.exit(1)

    try:
        verbose_flag: bool = True if sys.argv[2] == "--verbose" else False
    except IndexError:
        verbose_flag = False

    user_prompt: str = sys.argv[1]
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    response: GenerateContentResponse = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
    )
    print(response.text)
    if verbose_flag:
        print(f"User prompt: {user_prompt}")
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)


if __name__ == "__main__":
    main()
