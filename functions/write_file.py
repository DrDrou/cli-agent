import os


def write_file(working_directory: str, file_path: str, content: str) -> str:
    abs_working_dir: str = os.path.abspath(working_directory)
    abs_file_path: str = os.path.abspath(os.path.join(working_directory, file_path))

    if abs_working_dir not in abs_file_path:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    try:
        # create path if it does not exist
        if not os.path.exists(abs_file_path):
            abs_dir_path: str = os.path.dirname(abs_file_path)
            os.makedirs(abs_dir_path, exist_ok=True)
            _ = open(abs_file_path, "x")

        with open(abs_file_path, "w") as f:
            _ = f.write(content)
    except:
        return f'Error: Cannot write to "{file_path}"'

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
