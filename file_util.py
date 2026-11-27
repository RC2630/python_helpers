def read_contents(file_path: str) -> str:
    with open(file_path, "r") as f:
        return f.read()

def read_lines(file_path: str) -> list[str]:
    return read_contents(file_path).splitlines()