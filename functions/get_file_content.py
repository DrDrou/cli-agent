import os
from google.genai.types import FunctionDeclaration, Schema, Type

FILE_CONTENT_CHARACTER_LIMIT: int = 10000

schema_get_file_content: FunctionDeclaration = FunctionDeclaration(
    name="get_file_content",
    description="Return the content of a file in the working directory (up to 10000 characters).",
    parameters=Schema(
        type=Type.OBJECT,
        properties={
            "file_path": Schema(
                type=Type.STRING,
                description="The file path of the file to read, relative to the working directory.",
            )
        },
    ),
)


def get_file_content(working_directory: str, file_path: str) -> str:
    absolute_path_work_dir: str = os.path.abspath(working_directory)
    absolute_path_file: str = os.path.abspath(
        os.path.join(absolute_path_work_dir, file_path)
    )
    if not absolute_path_file.startswith(absolute_path_work_dir):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(path=absolute_path_file):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(file=absolute_path_file, mode="rt") as f:
            content: str = f.read()
            output: str = content[:FILE_CONTENT_CHARACTER_LIMIT]
            if len(content) > FILE_CONTENT_CHARACTER_LIMIT:
                output += f"""[...File "{file_path}" truncated at 10000 characters]"""
            return output
    except Exception:
        return f"Error: problem with {file_path}"
