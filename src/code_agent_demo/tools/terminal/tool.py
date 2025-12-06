from langchain.tools import ToolRuntime, tool
from typing import Optional
import os

from .bash_terminal import BashTerminal


@tool("bash", parse_docstring=True)
def bash_tool(runtime: ToolRuntime, command: str, reset_cwd: Optional[bool] = False):
    """Execute a standard bash command in a keep-alive shell, and return the output if successful or error message if failed.

    Use this tool to perform:
    - Create directories
    - Install dependencies
    - Start development server
    - Run tests and linting
    - Git operations

    Never use this tool to perform any harmful or dangerous operations.

    - Use `ls`, `grep` and `tree` tools for file system operations instead of this tool.
    - Use `text_editor` tool with `create` command to create new files.

    Args:
        command: The command to execute.
        reset_cwd: Whether to reset the current working directory to the project root directory.
    """
    # Get or create BashTerminal instance from runtime
    if not hasattr(runtime, "bash_terminal"):
        # Get project root from runtime if available, otherwise use current directory
        project_root = getattr(runtime, "project_root", None) or os.getcwd()
        runtime.bash_terminal = BashTerminal(cwd=project_root)
    
    terminal = runtime.bash_terminal
    
    try:
        # Reset working directory if requested
        if reset_cwd:
            project_root = getattr(runtime, "project_root", None) or os.getcwd()
            # Change directory (ignore output)
            terminal.execute(f"cd {project_root}")
        
        # Execute the command
        output = terminal.execute(command)
        
        # Clean up the output
        # pexpect's before contains everything before the prompt match
        # We need to remove the command echo and any extra whitespace
        result = output.strip()
        
        # Remove the command itself if it appears at the start
        if result.startswith(command):
            result = result[len(command):].strip()
        
        return result if result else "Command executed successfully."
    except Exception as e:
        return f"Error executing command: {str(e)}"
