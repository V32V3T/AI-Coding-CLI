import os
from config import *
import types
from google.genai import  types
import subprocess
def get_files_info(working_directory, directory="."):
    full_path=os.path.join(working_directory,directory)
    abs_path=os.path.abspath(full_path)
    if not abs_path.startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if os.path.isdir(abs_path) == False:
        return f'Error: "{directory}" is not a directory'
    
    try:
        dir_list=os.listdir(abs_path)
        results=[]
        for i in dir_list:
        
            if os.path.isfile(os.path.join(abs_path, i)):
                is_dir=False
                file_size=os.path.getsize(os.path.join(abs_path,i))
            elif os.path.isdir(os.path.join(abs_path, i)):
                is_dir=True
                file_size=os.path.getsize(os.path.join(abs_path,i))
        
            results.append(f"- {i}: file_size={file_size} bytes, is_dir={is_dir}")
        x='\n'.join(results)
        return x
    except Exception as e:
        return f"Error: failed to get file info for '{directory}':{e}"

def get_file_content(working_directory, filepath):
    path=os.path.join(working_directory, filepath)
    abs_path=os.path.abspath(path)
    if not abs_path.startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot read "{filepath}" as it is outside the permitted working directory'
    if os.path.isfile(abs_path) == False:
        return f'Error: File not found or is not a regular file: "{filepath}"'
    if os.path.isfile(abs_path)==True:
        try:
            with open(abs_path, "r") as f:
                filesize=os.path.getsize(abs_path)
                if filesize > MAX_CHARS:
                    file_content=f.read(MAX_CHARS)
                    return f"{file_content} ... File '{filepath}' truncated at 10000"
                else:
                    file_content=f.read()
                    return file_content
        except Exception as e:
            return f"Error : {e}"

def write_file(working_directory, filepath, content):
    path=os.path.join(working_directory, filepath)
    abs_path=os.path.abspath(path)
    if not abs_path.startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot write to "{filepath}" as it is outside the permitted working directory'
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    with open(abs_path, 'w')as f:
        f.write(content)
        return f'Successfully wrote to "{filepath}" ({len(content)} characters written)'


def run_python_file(working_directory, filepath):
    import os

    # Prevent directory traversal attacks
    path = os.path.join(working_directory, filepath)
    abs_path = os.path.abspath(path)
    if not abs_path.startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot run "{filepath}" as it is outside the permitted working directory'
    if not os.path.isfile(abs_path):
        return f'Error: File not found or is not a regular file: "{filepath}"'
    try:
        result = subprocess.run(
            ["python", abs_path],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=10  # prevent infinite runs
        )
        return result.stdout
    except Exception as e:
        return f"Error running python file: {e}"
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Displays the content present in the file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath":types.Schema(
                type=types.Type.STRING,
                description="List the content of the concerned file, if file not exists, notify the user"
            )
        }
    )
)
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run the code present in the python script.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath":types.Schema(
                type=types.Type.STRING,
                description="Run the python script"
            )
        }
    )
)
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Edit/overwrite the code in the files.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath":types.Schema(
                type=types.Type.STRING,
                description="Edit/overwrite the code in the file."
            ),
            "content":types.Schema(
                type=types.Type.STRING,
                description="Edit the content"
            )
        }
    )
)



