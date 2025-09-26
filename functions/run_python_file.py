import os
import subprocess
from google.genai.types import FunctionDeclaration, Type, Schema

schema_run_python_file: FunctionDeclaration = FunctionDeclaration(
    name="run_python_file",
    description="Execute a python file in the working directory",
    parameters=Schema(
        type=Type.OBJECT,
        properties={
            "file_path": Schema(
                type=Type.STRING,
                description="File path of the python file to be executed, relative to the working directory.",
            ),
            "args": Schema(
                type=Type.ARRAY,
                items=Schema(type=Type.STRING, description="Optional arguments"),
                description="List of optional additional terminal arguments to be passed. Input as a list of strings.",
            ),
        },
    ),
)


def run_python_file(
    working_directory: str, file_path: str, args: list[str] = []
) -> str:
    abs_working_dir: str = os.path.abspath(working_directory)
    abs_file_path: str = os.path.abspath(os.path.join(working_directory, file_path))

    if abs_working_dir not in abs_file_path:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(abs_file_path):
        return f'Error: File "{file_path}" not found.'
    if abs_file_path[-3:] != ".py":
        return f'Error: "{file_path}" is not a Python file.'

    process_arguments: list[str] = ["python", abs_file_path]
    if args:
        process_arguments.extend(args)

    try:
        result = subprocess.run(
            args=process_arguments,
            cwd=abs_working_dir,
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )

        output_string: str = (
            f"""STDOUT: {result.stdout}\nSTDERR: {result.stderr}"""
            if (result.stdout or result.stderr)
            else "No output produced."
        )
        if result.returncode != 0:
            output_string = (
                f"Process exited with code {result.returncode}\n" + output_string
            )

        return output_string
    except Exception as e:
        return f"Error: executing Python file: {e}"
