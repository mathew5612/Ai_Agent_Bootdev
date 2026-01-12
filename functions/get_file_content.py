import os
from google.genai import types

def get_file_content(working_directory, file_path):
    MAX_CHARS = 10000
    absolute_path = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(absolute_path, file_path))
    valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path
    if not valid_target_dir:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if os.path.isfile(target_dir) == False:
        return f'Error: File not found or is not a regular file: "{file_path}"'
    with open(target_dir, "r") as f:
        content = ''
        try: 
            file_content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            else:
                content = file_content
        except Exception as msg:
            return f"Error: {msg}"
    return content

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Lists file's content in a specified directory relative to the working directory.",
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
            )
        },
        required=["file_path"]
    ),
    
)

