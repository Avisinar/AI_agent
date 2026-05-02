import os
import subprocess

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        if not os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
            
        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file' 
        
        command = ["python", target_path]
        if args:
            command.extend(args)
        
        result = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)
        
        output = ""
        if result.returncode != 0:
            output += f"Process exited with code {result.returncode}\n"
        if result.stdout == "" and result.stderr == "":
            output += "No output produced\n"
        else:
            if result.stdout:
                output += f"STDOUT: {result.stdout}\n"
            if result.stderr:
                output += f"STDERR: {result.stderr}\n"
            
        return output.strip()
    except Exception as e:
        return f"Error: executing Python file: {e}"


