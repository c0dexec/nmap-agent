from langchain.tools import tool
from langchain_community.tools import ShellTool
from dataclasses import dataclass

@tool
def bash_exec(command: str) -> str:
    """Executes a bash command and returns the output."""
    shell_tool = ShellTool()
    return shell_tool.invoke(command)

@dataclass
class Context:
    """Custom runtime context schema."""
    user_id: str
