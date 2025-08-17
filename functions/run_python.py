import os
import subprocess

def run_python_file(working_directory, file_path, args=[]):
    path=os.path.join(working_directory, file_path)
    abs_path=os.path.abspath(path)
    if not abs_path.startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if  not os.path.isfile(abs_path):
        return f'Error: File "{file_path}" not found.'
    if file_path.endswith('.py') == False:
        return f'Error: "{file_path}" is not a Python file.'
    try:

        completed = subprocess.run(
        ["python", file_path] + args,
        cwd=working_directory,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=30,
        text=True)
        if not completed.stdout and not completed.stderr:
            return "No output produced."
        result = ""
        if completed.stdout:
            result += f"STDOUT: {completed.stdout}\n"
        if completed.stderr:
            result += f"STDERR: {completed.stderr}\n"
        if completed.returncode != 0:
            result += f"Process exited with code {completed.returncode}"
        return result.strip()
    except Exception as e: 
        return f"Error: executing Python file: {e}"

        