from subprocess import check_output
import os
from pathlib import Path

def run_command(command: str) -> str:
    return check_output(command, shell = True).decode("utf-8").strip()

def set_pwd_to_curr_file(curr_file: str) -> None:
    '''call it like this: `set_pwd_to_curr_file(__file__)`'''
    os.chdir(Path(curr_file).resolve().parent)