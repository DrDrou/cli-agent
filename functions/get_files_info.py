import os


def get_files_info(working_directory: str, directory: str = ".") -> str:
    working_dir_abs_path: str = os.path.abspath(working_directory)
    dir_path: str = os.path.join(working_dir_abs_path, directory)

    formatted_directory: str = f"'{directory}'"
    # check dir_path stays within the working_directory boundary
    if working_directory not in dir_path or ".." in dir_path:
        return f"""Result for {"current" if directory == "." else formatted_directory} directory:\nError: Cannot list "{directory}" as it is outside the permitted working directory"""

    if not os.path.isdir(dir_path):
        return f'Error: "{directory}" is not a directory'

    dir_entries: list[str] = os.listdir(dir_path)

    output: list[str] = [
        f"Result for {'current' if directory == '.' else formatted_directory} directory:"
    ]

    files: list[tuple[str, int, bool]] = []
    dirs: list[tuple[str, int, bool]] = []
    for item in dir_entries:
        if item.startswith("__pycache"):
            continue
        try:
            item_path: str = os.path.join(working_dir_abs_path, directory, item)
            size: int = os.path.getsize(item_path)
            is_dir: bool = os.path.isdir(item_path)
            if is_dir:
                dirs.append((item, size, is_dir))
            else:
                files.append((item, size, is_dir))
        except:
            return f"Error: problem with {item}"

    sorted_files: list[tuple[str, int, bool]] = sorted(files, key=lambda x: x[0])
    sorted_dirs: list[tuple[str, int, bool]] = sorted(dirs, key=lambda x: x[0])

    for item_props in sorted_files + sorted_dirs:
        output.append(
            f"- {item_props[0]}: file_size={item_props[1]} bytes, is_dir={item_props[2]}"
        )

    return "\n".join(output)
