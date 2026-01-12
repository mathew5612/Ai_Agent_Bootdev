import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    absolute_path = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(absolute_path, file_path))
    valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path
    if not valid_target_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_dir):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    if not target_dir.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'
    
    command = ["python", target_dir]
    if args != None:
        command.extend(args)

    output = ''
    result = subprocess.run(command, 
                            text=True, 
                            capture_output=True, 
                            cwd=absolute_path,
                            timeout=30
                            )
    try:
        if result.returncode != 0:
            output += f"Process exited with code {result.returncode}"
        elif len(result.stdout) == False and len(result.stderr) == False:
            output += f"No output produced"
        else:
            output += f"STDOUT: {result.stdout}\nSTDERR:{result.stderr}"
    except Exception as msg:
        return f"Error: {msg}"
    return output


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs python file with provided file path and arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to find file from.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Arguments that are used to properly run python file.",
                items=types.Schema(
                    type=types.Type.STRING,
                )
            )
        },
        required=["file_path"]
    ),
)
