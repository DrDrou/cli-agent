import os

FILE_CONTENT_CHARACTER_LIMIT: int = 10000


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
    except:
        return f"Error: problem with {file_path}"
