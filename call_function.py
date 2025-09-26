from typing import Callable, Any
from google.genai.types import FunctionCall, Content, Part
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.write_file import write_file
from functions.run_python_file import run_python_file

working_directory: str = "./calculator"
functions: dict[str, Callable[..., str]] = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}


def call_function(function_call_part: FunctionCall, verbose: bool = False) -> Content:
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    function_name: str | None = function_call_part.name
    function_args: dict[str, Any] | None = function_call_part.args

    if not function_name or not function_args:
        return Content(
            role="tool",
            parts=[
                Part.from_function_response(
                    name="Error",
                    response={"error": "Missing argument(s)"},
                )
            ],
        )

    if function_name not in functions:
        return Content(
            role="tool",
            parts=[
                Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    function_call_result: str = functions[function_name](
        working_directory=working_directory, **function_args
    )

    return Content(
        role="tool",
        parts=[
            Part.from_function_response(
                name=function_name,
                response={"result": function_call_result},
            )
        ],
    )
