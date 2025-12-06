import os
from typing import Optional
import pexpect


class BashTerminal:
  """A keep-alive terminal for executing bash commands."""

  def __init__(self, cwd: Optional[str] = None):
    """Initialize the BashTerminal.

    Args:
      cwd: The current working directory.
    """
    self.cwd = cwd or os.getcwd()

    self.shell = pexpect.spawn("/bin/bash", encoding="utf-8", echo=False)

  def execute(self, command: str) -> str:
    """Execute a command in the BashTerminal.

    Args:
      command: The command to execute.
    """
    self.shell.sendline(command)
    self.shell.expect(self.prompt, timeout=30)
    return self.shell.before

  def getcwd(self) -> str:
    """Get the current working directory of the BashTerminal.

    Returns:
      The current working directory.
    """
    return self.execute("pwd")

  def close(self):
    """Close the BashTerminal.

    Args:
      The current working directory.
    """
    self.shell.sendline("exit")
    self.shell.close()

  def __del__(self):
    """Destructor, ensure shell is closed"""
    self.close()

  def __enter__(self):
    """Support with statement"""
    return self

  def __exit__(self, exc_type, exc_val, exc_tb):
    """Support with statement"""
    self.close()