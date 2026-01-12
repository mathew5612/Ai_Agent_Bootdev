import os
from google.genai import types

def write_file(working_directory, file_path, content):
    absolute_path = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(absolute_path, file_path))
    valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path
    if not valid_target_dir:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if os.path.isdir(target_dir):
        return f'Error: Cannot write to "{file_path}" as it is a directory'
    os.makedirs(absolute_path, exist_ok=True)
    try: 
        with open(target_dir, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as msg:
        return f"Error: {msg}"
    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to file we need to get content from.",
            ),
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="Working directory path."
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content that will be written to file."
            )
        },
        required=["file_path", "content"]
    ),
    
)