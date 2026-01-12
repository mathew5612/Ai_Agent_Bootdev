import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    absolute_path = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(absolute_path, directory))
    valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path
    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if os.path.isdir(target_dir) == False:
        return f'Error: "{directory}" is not a directory'
    files_names = os.listdir(target_dir)
    files_data = {}
    try:
        for file in files_names:
            files_data[file] = {
                "file_size": os.path.getsize(f"{target_dir}/{file}"),
                "is_dir": os.path.isdir(f"{target_dir}/{file}")
            }
    except Exception as msg:
        return f"Error: {msg}"
    
    if directory == ".":
        output =  f"Result for current directory:\n"
    else:
        output = f"Result for {directory} directory:\n"
    
    for name, parametrs in files_data.items():
        output = output + f"- {name} file_size={parametrs['file_size']} bytes, is_dir={parametrs['is_dir']}\n"
    return output

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)
