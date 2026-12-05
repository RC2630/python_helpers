from typing import Any

def read_contents(file_path: str) -> str:
    with open(file_path, "r") as f:
        return f.read()

def read_lines(file_path: str) -> list[str]:
    return read_contents(file_path).splitlines()

def write_contents(file_path: str, contents: Any, append_to_file: bool = False) -> None:
    with open(file_path, "a" if append_to_file else "w") as file:
        file.write(str(contents))

def write_lines(file_path: str, lines: list[Any], append_to_file: bool = False) -> None:
    write_contents(file_path, "\n".join(map(str, lines)), append_to_file)

def clear_file(file_path: str) -> None:
    write_contents(file_path, "")